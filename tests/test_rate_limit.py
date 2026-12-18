"""The failed-login counter on its own, with a fake clock (no database)."""

from app.auth.rate_limit import FailureLimiter


class FakeClock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


def make_limiter(max_failures=3, window=60, **kwargs):
    clock = FakeClock()
    return FailureLimiter(max_failures, window, clock=clock, **kwargs), clock


def test_allowed_until_the_limit_is_reached():
    limiter, _ = make_limiter(max_failures=3)
    for _ in range(2):
        limiter.record_failure("ada")
    assert limiter.seconds_until_allowed("ada") == 0
    limiter.record_failure("ada")
    assert limiter.seconds_until_allowed("ada") > 0


def test_wait_counts_down_and_then_clears():
    limiter, clock = make_limiter(max_failures=2, window=60)
    limiter.record_failure("ada")
    limiter.record_failure("ada")
    assert limiter.seconds_until_allowed("ada") == 60
    clock.advance(45)
    assert limiter.seconds_until_allowed("ada") == 15
    clock.advance(15)
    assert limiter.seconds_until_allowed("ada") == 0


def test_the_window_slides_instead_of_resetting_all_at_once():
    limiter, clock = make_limiter(max_failures=2, window=60)
    limiter.record_failure("ada")  # at 0s
    clock.advance(40)
    limiter.record_failure("ada")  # at 40s
    assert limiter.seconds_until_allowed("ada") == 20
    clock.advance(20)  # the first failure is now 60s old and drops out
    assert limiter.seconds_until_allowed("ada") == 0
    limiter.record_failure("ada")
    assert limiter.seconds_until_allowed("ada") == 40  # waits for the 40s one


def test_keys_are_independent():
    limiter, _ = make_limiter(max_failures=1)
    limiter.record_failure("ada")
    assert limiter.seconds_until_allowed("ada") > 0
    assert limiter.seconds_until_allowed("grace") == 0


def test_clear_forgets_one_key_only():
    limiter, _ = make_limiter(max_failures=1)
    limiter.record_failure("ada")
    limiter.record_failure("grace")
    limiter.clear("ada")
    assert limiter.seconds_until_allowed("ada") == 0
    assert limiter.seconds_until_allowed("grace") > 0


def test_reset_forgets_everything():
    limiter, _ = make_limiter(max_failures=1)
    limiter.record_failure("ada")
    limiter.record_failure("grace")
    limiter.reset()
    assert limiter.seconds_until_allowed("ada") == 0
    assert limiter.seconds_until_allowed("grace") == 0


def test_expired_keys_are_swept_so_memory_stays_small():
    limiter, clock = make_limiter(max_failures=3, window=60, sweep_above=5)
    for number in range(6):
        limiter.record_failure(f"spray{number}@example.com")
    clock.advance(61)
    limiter.record_failure("fresh@example.com")
    assert list(limiter._failures) == ["fresh@example.com"]