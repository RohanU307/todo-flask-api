import pytest, requests

@pytest.mark.smoke
class TestSmoke:
    def test_health_200(self, base_url):
        r = requests.get(f"{base_url}/api/health", timeout=5)
        assert r.status_code == 200

    def test_health_status_ok(self, base_url):
        r = requests.get(f"{base_url}/api/health")
        assert r.json()['status'] == 'ok'

    def test_todos_reachable(self, base_url):
        r = requests.get(f"{base_url}/api/todos")
        assert r.status_code == 200

    def test_todos_returns_list(self, base_url):
        r = requests.get(f"{base_url}/api/todos")
        assert isinstance(r.json(), list)

    def test_can_create_todo(self, base_url):
        r = requests.post(f"{base_url}/api/todos", json={'title': 'smoke-test'})
        assert r.status_code == 201

    def test_created_todo_has_id(self, base_url):
        r = requests.post(f"{base_url}/api/todos", json={'title': 'id-check'})
        assert 'id' in r.json()

    def test_content_type_json(self, base_url):
        r = requests.get(f"{base_url}/api/todos")
        assert 'application/json' in r.headers.get('Content-Type', '')
