import pytest
from app import create_app
from app.extensions import db
from app.models import User, Resume


@pytest.fixture
def app_instance():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def auth_client(app_instance):
    client = app_instance.test_client()
    client.post('/register', data={
        'name': 'Resume Tester',
        'email': 'tester@example.com',
        'password': 'password123',
        'confirm_password': 'password123',
    }, follow_redirects=True)
    return client


def test_fresh_resume_crud_skills_render_and_exports(app_instance, auth_client):
    # 1. Health endpoint
    health = auth_client.get('/api/health')
    assert health.status_code == 200
    assert health.json['database'] == 'connected'

    # 2. Create fresh blank resume
    create_res = auth_client.post('/resume/new', data={
        'title': 'Backend Engineer CV',
        'target_role': 'Python Developer',
        'template_id': 'modern_clean',
    }, follow_redirects=True)
    assert create_res.status_code == 200
    assert b'Backend Engineer CV' in create_res.data
    assert b'Aarav Sharma' not in create_res.data

    with app_instance.app_context():
        user = User.query.filter_by(email='tester@example.com').first()
        resume = Resume.query.filter_by(user_id=user.id).first()
        assert resume is not None
        assert resume.summary == ''
        assert resume.sections == []
        assert 'Shobhit' not in str(resume.to_dict())
        resume_id = resume.id

    # 3. Export blank resume works without crashing
    blank_pdf = auth_client.get(f'/resume/{resume_id}/export/pdf')
    assert blank_pdf.status_code == 200
    assert blank_pdf.mimetype == 'application/pdf'

    blank_docx = auth_client.get(f'/resume/{resume_id}/export/docx')
    assert blank_docx.status_code == 200

    # 4. Update with skills (including XML-special chars & corrupted string test)
    update_res = auth_client.post(f'/resume/{resume_id}/update', json={
        'title': 'Backend Engineer CV',
        'target_role': 'Python Developer',
        'template_id': 'modern_clean',
        'accent_color': '#2563eb',
        'font_family': "'Georgia', serif",
        'full_name': 'Priya Singh',
        'email': 'tester@example.com',
        'phone': '+91 99999 00000',
        'summary': 'Built reliable REST APIs with Flask & PostgreSQL.',
        'sections': {
            'skills': [
                {'category': 'Languages & Tools', 'items': 'Python, C++, SQL & R <3'},
                {'category': 'Corrupted', 'items': '<built-in method items of dict object at 0x00000231FD0734C0>'},
            ],
            'education': [
                {'degree': 'B.Sc Computer Science', 'institution': 'State University', 'years': '2021 - 2024', 'grade': '8.5', 'details': 'Algorithms & DBMS'}
            ],
            'experience': [
                {'role': 'Intern', 'company': 'AT&T <Lab>', 'duration': '2024', 'location': 'Remote', 'bullets': ['Built APIs reducing latency by 20%.']}
            ],
            'projects': [],
            'certifications': [],
        },
    })
    assert update_res.status_code == 200
    assert update_res.json['status'] == 'success'
    assert update_res.json['resume']['accent_color'] == '#2563eb'
    assert update_res.json['resume']['sections']['skills'][0]['items'] == 'Python, C++, SQL & R <3'
    assert '<built-in method' not in str(update_res.json)

    # 5. Builder and Preview pages MUST render actual skills text, NEVER dict.items repr!
    for path in (f'/resume/{resume_id}/builder', f'/resume/{resume_id}/preview'):
        page = auth_client.get(path)
        assert page.status_code == 200
        assert b'Python, C++, SQL &amp; R &lt;3' in page.data
        assert b'<built-in method' not in page.data

    # 6. Export PDF & DOCX with XML-special chars (&, <, >) must succeed cleanly
    pdf_res = auth_client.get(f'/resume/{resume_id}/export/pdf')
    assert pdf_res.status_code == 200
    assert pdf_res.mimetype == 'application/pdf'
    assert len(pdf_res.data) > 500

    docx_res = auth_client.get(f'/resume/{resume_id}/export/docx')
    assert docx_res.status_code == 200
    assert 'application/vnd.openxmlformats' in docx_res.mimetype
    assert len(docx_res.data) > 500

    # 7. AI suggestion history + accept status tracking
    ai_res = auth_client.post(f'/api/resume/{resume_id}/ai/summary', json={
        'role': 'Python Developer',
        'skills': 'Python, Flask, SQL',
    })
    assert ai_res.status_code == 200
    assert '<built-in method' not in ai_res.json['suggestion']
    sid = ai_res.json['suggestion_id']

    status_res = auth_client.post(f'/api/resume/{resume_id}/ai/suggestion/{sid}/status', json={'status': 'accepted'})
    assert status_res.status_code == 200
    assert status_res.json['new_status'] == 'accepted'

    hist_res = auth_client.get(f'/api/resume/{resume_id}/ai/history')
    assert hist_res.status_code == 200
    assert hist_res.json['history'][0]['status'] == 'accepted'

    # 8. Analyzer JSON POST + saved JD history
    jd_res = auth_client.post(f'/resume/{resume_id}/analyze', json={
        'job_title': 'Python Engineer',
        'job_description': 'Looking for Python, Flask, SQL, and Docker.',
    })
    assert jd_res.status_code == 200
    assert 'python' in jd_res.json['ats']['matched_keywords']
    assert 'docker' in jd_res.json['ats']['missing_keywords']


def test_user_ownership_isolation(app_instance):
    client_a = app_instance.test_client()
    client_a.post('/register', data={'name': 'Alice', 'email': 'alice@example.com', 'password': 'password123', 'confirm_password': 'password123'})
    client_a.post('/resume/new', data={'title': 'Alice CV', 'target_role': 'Dev'})
    with app_instance.app_context():
        alice = User.query.filter_by(email='alice@example.com').first()
        alice_resume_id = Resume.query.filter_by(user_id=alice.id).first().id

    client_b = app_instance.test_client()
    client_b.post('/register', data={'name': 'Bob', 'email': 'bob@example.com', 'password': 'password123', 'confirm_password': 'password123'})

    assert client_b.get(f'/resume/{alice_resume_id}/builder').status_code == 404
    assert client_b.get(f'/resume/{alice_resume_id}/export/pdf').status_code == 404
    assert client_b.post(f'/resume/{alice_resume_id}/update', json={'title': 'Hacked'}).status_code == 404
    assert client_b.post(f'/resume/{alice_resume_id}/delete').status_code == 404
