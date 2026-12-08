import pytest


@pytest.mark.parametrize(
    "a,b,expected",
    [
        (1, 1, 2),
        (2, 5, 7),
        (-1, 1, 0),
    ],
)
def test_add(a, b, expected):
    assert a + b == expected


@pytest.mark.parametrize(
    "a,b,expected",
    [
        (1, 1, 2),
        (2, 5, 7),
        (-1, 1, 0),
    ],
    ids=["first", "second", "third"],
)
def test_add_named(a, b, expected):
    assert a + b == expected


def idfn(v):
    if isinstance(v, int):
        return f"vid={v}"
    if isinstance(v, dict):
        return f'{v["name"]}:{v["role"]}'
    return repr(v)


@pytest.mark.parametrize(
    "val",
    [
        1,
        4094,
        {"name": "alice", "role": "admin"},
    ],
    ids=idfn,
)
def test_example(val):
    assert val is not None


@pytest.mark.parametrize("num1", [1, 2, 3])
@pytest.mark.parametrize("num2", [1, 2, 3])
def test_service(num1, num2):
    assert num1 + num2 == num1 + num2
