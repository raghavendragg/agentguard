"""Unit tests for sliding-window gateway rate limiting."""

from concurrent.futures import ThreadPoolExecutor

import pytest

from agentguard.access.rate_limiter import (
    SlidingWindowRateLimiter,
)


class FakeClock:
    """Controllable clock for deterministic tests."""

    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def limiter(clock):
    return SlidingWindowRateLimiter(
        max_requests=5,
        window_seconds=60,
        clock=clock,
    )


def test_first_request_is_allowed(limiter):
    result = limiter.check()

    assert result.allowed is True
    assert result.remaining == 4
    assert result.retry_after == 0


def test_five_requests_are_allowed(limiter):
    results = [limiter.check() for _ in range(5)]

    assert all(result.allowed for result in results)

    assert results[-1].remaining == 0


def test_sixth_request_is_rejected(limiter):
    for _ in range(5):
        limiter.check()

    result = limiter.check()

    assert result.allowed is False
    assert result.remaining == 0
    assert result.retry_after == 60


def test_capacity_recovers_after_window(
    limiter,
    clock,
):
    for _ in range(5):
        limiter.check()

    clock.advance(60)

    result = limiter.check()

    assert result.allowed is True
    assert result.remaining == 4


def test_sliding_window_expires_oldest_request(
    limiter,
    clock,
):
    limiter.check()

    clock.advance(10)

    for _ in range(4):
        limiter.check()

    clock.advance(50)

    result = limiter.check()

    assert result.allowed is True
    assert result.remaining == 0

    blocked = limiter.check()

    assert blocked.allowed is False
    assert blocked.retry_after == 10


def test_rejected_requests_do_not_extend_window(
    limiter,
    clock,
):
    for _ in range(5):
        limiter.check()

    clock.advance(30)

    for _ in range(10):
        result = limiter.check()
        assert result.allowed is False

    clock.advance(30)

    assert limiter.check().allowed is True


def test_retry_after_rounds_up(
    limiter,
    clock,
):
    for _ in range(5):
        limiter.check()

    clock.advance(59.5)

    result = limiter.check()

    assert result.allowed is False
    assert result.retry_after == 1


def test_concurrent_requests_respect_limit(limiter):
    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(
            executor.map(
                lambda _: limiter.check(),
                range(20),
            )
        )

    allowed = sum(result.allowed for result in results)

    assert allowed == 5


@pytest.mark.parametrize(
    ("max_requests", "window_seconds"),
    [
        (0, 60),
        (5, 0),
    ],
)
def test_invalid_configuration(
    max_requests,
    window_seconds,
):
    with pytest.raises(ValueError):
        SlidingWindowRateLimiter(
            max_requests=max_requests,
            window_seconds=window_seconds,
        )
