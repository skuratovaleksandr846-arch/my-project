import pytest

pytestmark = [pytest.mark.integration]


def has_device():
    return False


@pytest.mark.slow
def test_long():
    assert True


@pytest.mark.skipif(not has_device(), reason="нет стенда")
def test_needs_device():
    assert False


@pytest.mark.xfail(reason="известный баг", strict=True)
def test_bug():
    assert 1 == 2


@pytest.mark.parametrize(
    "mode",
    [
        "fast",
        pytest.param("slow", marks=pytest.mark.slow),
        pytest.param("offline", marks=pytest.mark.skip(reason="нет офлайна")),
    ],
)
def test_modes(mode):
    assert mode in {"fast", "slow", "offline"}


class TestAPI:
    pytestmark = pytest.mark.network

    def test_needs_network_flag(self):
        assert True
