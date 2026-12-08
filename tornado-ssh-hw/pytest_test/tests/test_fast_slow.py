import time

import pytest


def test_fast_one():
    assert 1 + 1 == 2


def test_fast_two():
    assert "a".upper() == "A"


@pytest.mark.slow
def test_slow_one():
    time.sleep(0.05)
    assert sum(range(10)) == 45


@pytest.mark.slow
def test_slow_two():
    time.sleep(0.05)
    assert "slow".startswith("s")
