"""The email sender on its own (no database)."""

import pytest

from app.auth.emails import send_password_reset_email


def test_console_backend_prints_the_email(capsys, monkeypatch):
    monkeypatch.delenv("EMAIL_BACKEND", raising=False)
    send_password_reset_email("ada@example.com", "Ada", "123456", 15)
    printed = capsys.readouterr().out
    assert "To: ada@example.com" in printed
    assert "123456" in printed
    assert "Hi Ada" in printed
    assert "15 minutes" in printed


def test_an_unknown_backend_is_an_error_not_silence(monkeypatch):
    monkeypatch.setenv("EMAIL_BACKEND", "carrier-pigeon")
    with pytest.raises(RuntimeError, match="carrier-pigeon"):
        send_password_reset_email("ada@example.com", "Ada", "123456", 15)