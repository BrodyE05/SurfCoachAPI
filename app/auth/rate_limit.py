# app/auth/rate_limit.py
# Slows down password guessing on login.
#
# Two counters track FAILED logins over a sliding window:
#   - per email: stops someone guessing one account's password
#   - per IP address: stops someone trying many accounts from one place
# Once a counter is full, further logins get a 429 until the oldest failure
# ages out of the window, even if the password is right.
#
# "Forgot password" requests have their own two counters (they count every
# request, not failures), so nobody can use the app to flood an inbox.
#
# The counts live in memory, so they reset when the server restarts and each
# server process has its own. That is fine for one server. With several
# servers this is the piece that would move to a shared store.

import math
import threading
import time
from collections import deque
from collections.abc import Callable

WINDOW_SECONDS = 15 * 60
MAX_FAILURES_PER_EMAIL = 5
MAX_FAILURES_PER_IP = 30
MAX_RESET_REQUESTS_PER_EMAIL = 3
MAX_RESET_REQUESTS_PER_IP = 20


class FailureLimiter:
    """Remembers recent failures per key, and says when a key is blocked."""

    def __init__(
        self,
        max_failures: int,
        window_seconds: float,
        clock: Callable[[], float] = time.monotonic,
        sweep_above: int = 10_000,
    ) -> None:
        self._max = max_failures
        self._window = window_seconds
        self._clock = clock
        self._sweep_above = sweep_above
        self._failures: dict[str, deque[float]] = {}
        # Routes run in several threads at once, so changes take turns.
        self._lock = threading.Lock()

    def _recent(self, key: str, now: float) -> deque[float] | None:
        """The failures of `key` still inside the window (old ones are dropped)."""
        times = self._failures.get(key)
        if times is None:
            return None
        while times and now - times[0] >= self._window:
            times.popleft()
        if not times:
            del self._failures[key]
            return None
        return times

    def seconds_until_allowed(self, key: str) -> int:
        """0 when `key` may try again now, otherwise whole seconds to wait."""
        with self._lock:
            now = self._clock()
            times = self._recent(key, now)
            if times is None or len(times) < self._max:
                return 0
            # Blocked until enough old failures age out to drop below the max.
            frees_up = times[len(times) - self._max] + self._window
            return math.ceil(frees_up - now)

    def record_failure(self, key: str) -> None:
        with self._lock:
            now = self._clock()
            if len(self._failures) > self._sweep_above:
                # Someone is spraying made-up keys: forget the expired ones so
                # memory cannot grow without limit.
                for stale in list(self._failures):
                    self._recent(stale, now)
            self._recent(key, now)
            self._failures.setdefault(key, deque()).append(now)

    def clear(self, key: str) -> None:
        with self._lock:
            self._failures.pop(key, None)

    def reset(self) -> None:
        with self._lock:
            self._failures.clear()


_by_email = FailureLimiter(MAX_FAILURES_PER_EMAIL, WINDOW_SECONDS)
_by_ip = FailureLimiter(MAX_FAILURES_PER_IP, WINDOW_SECONDS)
_reset_by_email = FailureLimiter(MAX_RESET_REQUESTS_PER_EMAIL, WINDOW_SECONDS)
_reset_by_ip = FailureLimiter(MAX_RESET_REQUESTS_PER_IP, WINDOW_SECONDS)


def login_wait_seconds(email: str, ip: str) -> int:
    """0 when this login attempt may go ahead, otherwise seconds to wait."""
    return max(_by_email.seconds_until_allowed(email), _by_ip.seconds_until_allowed(ip))


def record_login_failure(email: str, ip: str) -> None:
    _by_email.record_failure(email)
    _by_ip.record_failure(ip)


def record_login_success(email: str) -> None:
    # A correct password wipes that account's count. The IP's count stays,
    # so one good login cannot be used to keep guessing other accounts.
    _by_email.clear(email)


def reset_request_wait_seconds(email: str, ip: str) -> int:
    """0 when a "forgot password" request may go ahead, otherwise seconds to wait."""
    return max(
        _reset_by_email.seconds_until_allowed(email),
        _reset_by_ip.seconds_until_allowed(ip),
    )


def record_reset_request(email: str, ip: str) -> None:
    # Counted whether or not the email has an account, so the limit never
    # reveals which emails do.
    _reset_by_email.record_failure(email)
    _reset_by_ip.record_failure(ip)


def reset_all_limits() -> None:
    """Forget every count. The tests call this between tests."""
    _by_email.reset()
    _by_ip.reset()
    _reset_by_email.reset()
    _reset_by_ip.reset()