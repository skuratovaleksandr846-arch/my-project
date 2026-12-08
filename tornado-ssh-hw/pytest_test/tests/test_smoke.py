from pytest_test import main


def test_project_imports(project_name):
    assert project_name == "pytest-test"
    assert callable(main)
