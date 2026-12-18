"""Shared setup for the API tests.

The API tests use a real Postgres database called `surfcoach_test`, never your
development database. It is dropped and rebuilt from the Alembic migrations at
the start of every test run, so the migrations get tested too.

The fixtures here:
  database   builds the test database once per run (only API tests ask for it)
  client     calls the API in-process, and removes every user after each test
  make_user  signs up a user (optionally with a profile) and returns their login
"""

import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import OperationalError

ROOT = Path(__file__).resolve().parents[1]

# GitHub Actions sets TEST_DATABASE_URL. Locally this is the Docker database
# from docker-compose.yml, with a different database name.
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://surfcoach:surfcoach_dev@localhost:5433/surfcoach_test",
)

# Safety: the test database gets dropped, so its name must say it is for tests.
if not (make_url(TEST_DATABASE_URL).database or "").endswith("_test"):
    raise RuntimeError("TEST_DATABASE_URL must point at a database whose name ends in _test")

# Point the whole app at the test database BEFORE any app module is imported,
# so nothing in a test can reach the development database.
os.environ["DATABASE_URL"] = TEST_DATABASE_URL

# Sign tokens with a fixed test key, also BEFORE any app module is imported.
# Without this the tests would use whatever SECRET_KEY your own machine has set,
# and a short one makes the JWT library warn (HMAC keys should be 32+ bytes).
os.environ["SECRET_KEY"] = "test-only-secret-key-not-used-anywhere-else-0123456789"

STRONG_PASSWORD = "Sup3r-secret!"


@pytest.fixture(scope="session")
def database():
    """A fresh, migrated and seeded test database, built once per run."""
    url = make_url(TEST_DATABASE_URL)
    # Dropping and creating a database has to be done from a different one.
    admin = create_engine(url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    unreachable = False
    try:
        with admin.connect() as connection:
            connection.execute(text(f'DROP DATABASE IF EXISTS "{url.database}" WITH (FORCE)'))
            connection.execute(text(f'CREATE DATABASE "{url.database}"'))
    except OperationalError:
        unreachable = True
    finally:
        admin.dispose()
    if unreachable:
        # Raised outside the except block so only this short message is shown.
        pytest.fail("Cannot reach Postgres. Start it with: docker compose up -d", pytrace=False)

    # Build the tables exactly the way a new server would.
    migrated = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if migrated.returncode != 0:
        pytest.fail("alembic upgrade head failed:\n" + migrated.stderr, pytrace=False)

    # Spots and lessons are fixed content, so they are loaded once.
    from app.lessons.seed import seed as seed_lessons
    from app.spots.seed import seed as seed_spots

    seed_spots()
    seed_lessons()
    yield


@pytest.fixture
def client(database):
    """Calls the real app in-process. Every user is deleted after each test."""
    from fastapi.testclient import TestClient

    from app.database import engine
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client

    # Profiles and lesson progress go with their users (ON DELETE CASCADE).
    with engine.begin() as connection:
        connection.execute(text("TRUNCATE users CASCADE"))

    # Failed-login counts live in memory, and every test calls from the same
    # address, so one test's wrong passwords must not lock the next test out.
    from app.auth.rate_limit import reset_all_limits

    reset_all_limits()


@pytest.fixture
def profile_data():
    """A valid profile body for PUT /users/me/profile."""
    return {
        "height_cm": 178,
        "weight_kg": 72.5,
        "skill": "beginner",
        "region": "Southern California",
    }


@pytest.fixture
def make_user(client, profile_data):
    """Signs up a new user. Pass skill="beginner" (or another level) to also save a profile."""
    created = 0

    def make(*, skill=None, name="Test Surfer", password=STRONG_PASSWORD, email=None):
        nonlocal created
        created += 1
        email = email or f"surfer{created}@example.com"
        response = client.post(
            "/auth/signup", json={"email": email, "password": password, "name": name}
        )
        assert response.status_code == 201, response.text
        data = response.json()
        user = SimpleNamespace(
            id=data["user_id"],
            email=data["email"],
            password=password,
            token=data["access_token"],
            headers={"Authorization": f"Bearer {data['access_token']}"},
        )
        if skill is not None:
            saved = client.put(
                "/users/me/profile",
                headers=user.headers,
                json={**profile_data, "skill": skill},
            )
            assert saved.status_code == 200, saved.text
        return user

    return make


@pytest.fixture
def outbox(monkeypatch):
    """Catches the password-reset emails the API sends, instead of printing them.

    Each entry has .to, .name and .code, so a test can use the code like a user would.
    """
    sent = []

    def fake_send(to, name, code, minutes):
        sent.append(SimpleNamespace(to=to, name=name, code=code))

    monkeypatch.setattr("app.auth.router.send_password_reset_email", fake_send)
    return sent