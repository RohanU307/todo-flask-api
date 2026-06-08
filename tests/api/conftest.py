import pytest, requests

def pytest_addoption(parser):
    try:
        parser.addoption("--base-url", default="http://localhost:5000")
    except ValueError:
        pass

@pytest.fixture(scope="session")
def base_url(pytestconfig):
    return pytestconfig.getoption("--base-url")

@pytest.fixture(scope="session")
def api(base_url):
    class Client:
        def get(self, path, **kw):    return requests.get(f"{base_url}{path}", **kw)
        def post(self, path, **kw):   return requests.post(f"{base_url}{path}", **kw)
        def put(self, path, **kw):    return requests.put(f"{base_url}{path}", **kw)
        def delete(self, path, **kw): return requests.delete(f"{base_url}{path}", **kw)
    return Client()

@pytest.fixture
def todo(api):
    r = api.post("/api/todos", json={'title': 'fixture-todo'})
    item = r.json()
    yield item
    api.delete(f"/api/todos/{item['id']}")
