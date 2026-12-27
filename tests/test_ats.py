from app.services.ats_service import evaluate_resume_ats
from app.services.ai_service import generate_summary_suggestion, improve_bullet_point


def test_ats_scoring_heuristics():
    sample_resume = {
        'full_name': 'Priya Nair',
        'email': 'priya@example.com',
        'phone': '+91 98765 43210',
        'target_role': 'Full Stack Developer',
        'summary': 'Built scalable web applications and REST APIs with Flask and SQL.',
        'linkedin': 'https://linkedin.com/in/priyanair',
        'github': 'https://github.com/priyanair',
        'sections': {
            'education': [{'degree': 'B.Tech CSE', 'institution': 'Tech University'}],
            'skills': [{'category': 'Languages', 'items': 'Python, JavaScript, SQL, C++, CI/CD'}],
            'projects': [{'name': 'Tracker', 'bullets': ['Architected API using Flask and SQLite.', 'Automated tests with pytest.']}],
        },
    }

    result = evaluate_resume_ats(sample_resume, job_description='Seeking Python, Flask, SQL, C++, CI/CD, and Docker.')
    assert result['total_score'] >= 70
    assert 'python' in result['matched_keywords']
    assert 'c++' in result['matched_keywords']
    assert 'ci/cd' in result['matched_keywords']
    assert 'docker' in result['missing_keywords']
    assert sum(result['category_scores'].values()) == result['total_score']


def test_ats_blank_resume_scores_cleanly():
    blank = {'full_name': '', 'email': '', 'phone': '', 'summary': '', 'sections': {}}
    result = evaluate_resume_ats(blank)
    assert result['total_score'] == 12  # 10 formatting + 2 no-links warning
    assert len(result['recommendations']) >= 4


def test_ai_fallback_no_double_verbs_and_sanitizes_corruption():
    summary_res = generate_summary_suggestion(
        name='Priya',
        role='Backend Developer',
        skills_str='Python, <built-in method items of dict object at 0x1234>, Flask, SQL',
        raw_summary='',
    )
    assert '<built-in method' not in summary_res['suggestion']
    assert 'Python, Flask, SQL' in summary_res['suggestion']

    empty_res = generate_summary_suggestion(name='Priya', role='', skills_str='', raw_summary='')
    assert empty_res['suggestion'] == ''

    # Must NOT double-verb past-tense strong verbs
    b1 = improve_bullet_point('Built responsive dashboard using Flask, cutting latency by 25%.')
    assert b1['suggestion'].startswith('Built ')
    assert 'Engineered and maintained built' not in b1['suggestion']

    b2 = improve_bullet_point('Integrated REST APIs and optimized SQLAlchemy queries.')
    assert b2['suggestion'].startswith('Integrated ')

    # Weak starter should be cleanly replaced
    b3 = improve_bullet_point('Worked on website features.')
    assert b3['suggestion'].startswith('Engineered ')
    assert 'worked on' not in b3['suggestion'].lower()
