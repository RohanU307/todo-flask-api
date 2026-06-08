import pytest

def pytest_addoption(parser):
    parser.addoption("--base-url", default="http://localhost:5000")

@pytest.fixture(scope="session")
def base_url(pytestconfig):
    return pytestconfig.getoption("--base-url")
