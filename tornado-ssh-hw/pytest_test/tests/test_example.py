import warnings

import pytest


@pytest.mark.demo_fail
def test_list_diff():
    assert [1, 2, 3] == [1, 2, 4]


@pytest.mark.demo_fail
def test_str_diff():
    assert "hello\nworld" == "hello\nWorld"


def check_num(num):
    if not isinstance(num, int):
        raise ValueError(f"invalid value {num}")


def test_raises():
    with pytest.raises(ValueError, match=r"invalid value \d+"):
        check_num("123123")


def test_warns():
    with pytest.warns(UserWarning, match="deprecated"):
        warnings.warn("deprecated API", UserWarning)


def test_custom_assert_message():
    class User:
        is_active = True

    user = User()
    assert user.is_active, "Пользователь должен быть активирован перед входом"


@pytest.fixture
def ab():
    return 2, 3


def test_add(ab):
    a, b = ab
    assert a + b == 5


def test_mul(ab):
    a, b = ab
    assert a * b == 6


def test_hostname_matches_expected(run_ssh, ssh_params):
    expected_hostname = ssh_params.get("expected") or "localhost"
    rc, out, err = run_ssh("hostname")
    assert rc == 0, f"'hostname' завершилась с rc={rc}: {err}"
    assert out, "пустой вывод hostname"
    assert out == expected_hostname, f"ожидали {expected_hostname}, получили {out}"


@pytest.mark.demo_fail
def test_float_add_fails():
    assert 0.1 + 0.2 == 0.3
