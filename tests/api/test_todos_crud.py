import pytest

@pytest.mark.api
class TestCreate:
    def test_create_returns_201(self, api):
        r = api.post("/api/todos", json={'title': 'New task'})
        assert r.status_code == 201

    def test_create_returns_id(self, api):
        r = api.post("/api/todos", json={'title': 'Task X'})
        assert 'id' in r.json()

    def test_create_stores_title(self, api):
        r = api.post("/api/todos", json={'title': 'My specific title'})
        assert r.json()['title'] == 'My specific title'

    def test_create_default_done_false(self, api):
        r = api.post("/api/todos", json={'title': 'Default done'})
        assert r.json()['done'] == False

    def test_create_without_title_400(self, api):
        r = api.post("/api/todos", json={})
        assert r.status_code == 400

@pytest.mark.api
class TestRead:
    def test_list_todos(self, api):
        r = api.get("/api/todos")
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_get_single_todo(self, api, todo):
        r = api.get(f"/api/todos/{todo['id']}")
        assert r.status_code == 200
        assert r.json()['id'] == todo['id']

    def test_get_nonexistent_404(self, api):
        r = api.get("/api/todos/999999")
        assert r.status_code == 404

@pytest.mark.api
class TestUpdate:
    def test_update_title(self, api, todo):
        r = api.put(f"/api/todos/{todo['id']}", json={'title': 'Updated'})
        assert r.json()['title'] == 'Updated'

    def test_mark_done(self, api, todo):
        r = api.put(f"/api/todos/{todo['id']}", json={'done': True})
        assert r.json()['done'] == True

    def test_update_nonexistent_404(self, api):
        r = api.put("/api/todos/999999", json={'title': 'x'})
        assert r.status_code == 404

@pytest.mark.api
class TestDelete:
    def test_delete_returns_id(self, api):
        item = api.post("/api/todos", json={'title': 'to-delete'}).json()
        r = api.delete(f"/api/todos/{item['id']}")
        assert r.json()['deleted'] == item['id']

    def test_deleted_todo_returns_404(self, api):
        item = api.post("/api/todos", json={'title': 'delete-me'}).json()
        api.delete(f"/api/todos/{item['id']}")
        r = api.get(f"/api/todos/{item['id']}")
        assert r.status_code == 404
