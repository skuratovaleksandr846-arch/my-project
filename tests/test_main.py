from my_project.main import greet


def test_greet_returns_hello_with_name():
    result = greet("мир")
    assert result == "Привет, мир!"
