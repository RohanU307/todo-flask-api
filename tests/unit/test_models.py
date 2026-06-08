import pytest
from app import create_app, db
from app.models import Todo

@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def ctx(app):
    with app.app_context():
        yield

def test_todo_creation(app):
    with app.app_context():
        t = Todo(title="Buy groceries", done=False)
        db.session.add(t)
        db.session.commit()
        assert t.id is not None

def test_todo_default_done_false(app):
    with app.app_context():
        t = Todo(title="Task")
        db.session.add(t)
        db.session.commit()
        assert t.done == False

def test_todo_to_dict_keys(app):
    with app.app_context():
        t = Todo(title="Test item", done=True)
        db.session.add(t)
        db.session.commit()
        d = t.to_dict()
        assert set(d.keys()) == {'id', 'title', 'done'}

def test_todo_to_dict_values(app):
    with app.app_context():
        t = Todo(title="Hello", done=True)
        db.session.add(t)
        db.session.commit()
        d = t.to_dict()
        assert d['title'] == 'Hello'
        assert d['done'] == True

def test_multiple_todos(app):
    with app.app_context():
        for i in range(5):
            db.session.add(Todo(title=f"Task {i}"))
        db.session.commit()
        assert Todo.query.count() == 5
