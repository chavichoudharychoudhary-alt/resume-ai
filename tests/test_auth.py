import pytest
from app import create_app
from app.extensions import db
from app.models import User, Resume


@pytest.fixture
def client():
    app = create_app('testing')
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.session.remove()
            db.drop_all()


def test_register_fresh_workspace_and_login(client):
    # Weak password rejected
    bad_pw = client.post('/register', data={
        'name': 'Test User',
        'email': 'test@example.com',
        'password': 'short',
        'confirm_password': 'short',
    }, follow_redirects=True)
    assert b'at least 8 characters' in bad_pw.data

    # Invalid email rejected
    bad_email = client.post('/register', data={
        'name': 'Test User',
        'email': 'not-an-email',
        'password': 'password123',
        'confirm_password': 'password123',
    }, follow_redirects=True)
    assert b'valid email' in bad_email.data

    # Valid registration creates zero predefined resumes
    response = client.post('/register', data={
        'name': 'Test User',
        'email': 'test@example.com',
        'password': 'password123',
        'confirm_password': 'password123',
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Your workspace is completely fresh' in response.data

    user = User.query.filter_by(email='test@example.com').first()
    assert user is not None
    assert user.check_password('password123') is True
    assert Resume.query.filter_by(user_id=user.id).count() == 0

    # GET logout must be disallowed (POST only)
    assert client.get('/logout').status_code == 405
    logout_res = client.post('/logout', follow_redirects=True)
    assert logout_res.status_code == 200

    # Open redirect protection on next param
    login_res = client.post('/login?next=https://evil.example/phish', data={
        'email': 'test@example.com',
        'password': 'password123',
    }, follow_redirects=False)
    assert login_res.status_code == 302
    assert '/dashboard' in login_res.headers['Location']
    assert 'evil.example' not in login_res.headers['Location']


def test_csrf_enforced_when_enabled():
    app = create_app('testing', {'WTF_CSRF_ENABLED': True})
    with app.app_context():
        db.create_all()
        with app.test_client() as c:
            res = c.post('/login', data={'email': 'a@b.com', 'password': 'secret'})
            assert res.status_code in (302, 400)
            json_res = c.post('/api/resume/1/ai/bullet', json={'text': 'Built API'})
            assert json_res.status_code in (302, 400)
        db.session.remove()
        db.drop_all()
