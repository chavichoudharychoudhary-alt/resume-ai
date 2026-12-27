import re
from app.models.resume import sanitize_text_value

TECH_KEYWORDS = {
    'python', 'flask', 'django', 'fastapi', 'javascript', 'typescript', 'react',
    'vue', 'angular', 'html', 'html5', 'css', 'css3', 'bootstrap', 'tailwind',
    'sql', 'sqlite', 'postgresql', 'mysql', 'mongodb', 'redis', 'git', 'github',
    'docker', 'kubernetes', 'aws', 'azure', 'gcp', 'linux', 'rest', 'api',
    'graphql', 'machine learning', 'ai', 'data structures', 'algorithms',
    'oop', 'ci/cd', 'agile', 'scrum', 'testing', 'pytest', 'selenium',
    'java', 'c++', 'c#', 'node.js', 'express', 'pandas', 'numpy',
}

COMMON_STOPWORDS = {
    'a', 'about', 'above', 'after', 'again', 'against', 'all', 'am', 'an', 'and',
    'any', 'are', 'as', 'at', 'be', 'because', 'been', 'before', 'being', 'below',
    'between', 'both', 'but', 'by', 'could', 'did', 'do', 'does', 'doing', 'down',
    'during', 'each', 'few', 'for', 'from', 'further', 'had', 'has', 'have',
    'having', 'he', 'her', 'here', 'hers', 'herself', 'him', 'himself', 'his',
    'how', 'i', 'if', 'in', 'into', 'is', 'it', 'its', 'itself', 'let', 'me',
    'more', 'most', 'my', 'myself', 'no', 'nor', 'not', 'of', 'off', 'on', 'once',
    'only', 'or', 'other', 'ought', 'our', 'ours', 'ourselves', 'out', 'over',
    'own', 'same', 'she', 'should', 'so', 'some', 'such', 'than', 'that', 'the',
    'their', 'theirs', 'them', 'themselves', 'then', 'there', 'these', 'they',
    'this', 'those', 'through', 'to', 'too', 'under', 'until', 'up', 'very', 'was',
    'we', 'were', 'what', 'when', 'where', 'which', 'while', 'who', 'whom', 'why',
    'with', 'would', 'you', 'your', 'yours', 'yourself', 'yourselves', 'role',
    'responsibilities', 'qualifications', 'requirements', 'years', 'experience',
    'looking', 'seeking', 'candidate', 'strong', 'good', 'work', 'working', 'team',
    'skills', 'ability', 'using', 'will', 'must', 'should', 'including', 'etc',
}

ACTION_VERBS_SET = {
    'accelerated', 'achieved', 'administered', 'analyzed', 'architected',
    'authored', 'automated', 'built', 'collaborated', 'conducted',
    'configured', 'constructed', 'coordinated', 'created', 'debugged',
    'delivered', 'deployed', 'designed', 'developed', 'documented',
    'eliminated', 'engineered', 'enhanced', 'established', 'executed',
    'expanded', 'facilitated', 'generated', 'implemented', 'improved',
    'increased', 'integrated', 'launched', 'led', 'maintained', 'managed',
    'mentored', 'migrated', 'modeled', 'monitored', 'optimized',
    'orchestrated', 'pioneered', 'planned', 'produced', 'published',
    'reduced', 'refactored', 'resolved', 'scaled', 'shipped', 'simplified',
    'spearheaded', 'standardized', 'streamlined', 'tested', 'trained',
    'transformed', 'upgraded', 'validated',
}


def _flatten_to_text(value):
    """Recursively collect clean string text from dicts/lists without Python repr artifacts."""
    if value is None:
        return ''
    if isinstance(value, str):
        return sanitize_text_value(value)
    if isinstance(value, (list, tuple, set)):
        return ' '.join(_flatten_to_text(v) for v in value)
    if isinstance(value, dict):
        return ' '.join(_flatten_to_text(v) for v in value.values())
    return str(value)


def extract_keywords_from_text(text):
    """Extract normalized technical and domain keywords preserving c++, c#, node.js, ci/cd."""
    lower_text = sanitize_text_value(text).lower()
    cleaned = re.sub(r'[^a-z0-9+#\./\s]', ' ', lower_text)
    tokens = [w.strip('./') for w in cleaned.split() if w.strip('./')]

    found_keywords = set()
    for token in tokens:
        if token in TECH_KEYWORDS:
            found_keywords.add(token)
        elif len(token) >= 3 and token not in COMMON_STOPWORDS and not token.isnumeric():
            found_keywords.add(token)

    for term in TECH_KEYWORDS:
        if ' ' in term and term in lower_text:
            found_keywords.add(term)

    return found_keywords


def evaluate_resume_ats(resume_data, job_description=''):
    """Evaluate a resume dict against transparent ATS heuristics (0-100 scale)."""
    checks = []
    sections = resume_data.get('sections') or {}

    # 1. Required Sections (Weight: 25)
    sec_score = 0
    has_contact = bool(
        (resume_data.get('full_name') or '').strip()
        and (resume_data.get('email') or '').strip()
        and (resume_data.get('phone') or '').strip()
    )
    if has_contact:
        sec_score += 7
        checks.append({'category': 'Sections', 'label': 'Contact Information (Name, Email, Phone)', 'status': 'pass', 'points': 7})
    else:
        checks.append({'category': 'Sections', 'label': 'Contact Information incomplete (need name, email, phone)', 'status': 'fail', 'points': 0})

    has_education = bool(sections.get('education'))
    if has_education:
        sec_score += 6
        checks.append({'category': 'Sections', 'label': 'Education Section', 'status': 'pass', 'points': 6})
    else:
        checks.append({'category': 'Sections', 'label': 'Education Section Missing', 'status': 'fail', 'points': 0})

    has_skills = bool(sections.get('skills'))
    if has_skills:
        sec_score += 6
        checks.append({'category': 'Sections', 'label': 'Skills Section', 'status': 'pass', 'points': 6})
    else:
        checks.append({'category': 'Sections', 'label': 'Skills Section Missing', 'status': 'fail', 'points': 0})

    has_projects_or_exp = bool(sections.get('projects') or sections.get('experience'))
    if has_projects_or_exp:
        sec_score += 6
        checks.append({'category': 'Sections', 'label': 'Projects or Experience Section', 'status': 'pass', 'points': 6})
    else:
        checks.append({'category': 'Sections', 'label': 'Experience / Projects Section Missing', 'status': 'fail', 'points': 0})

    # Build clean full text
    text_parts = [
        _flatten_to_text(resume_data.get('full_name', '')),
        _flatten_to_text(resume_data.get('target_role', '')),
        _flatten_to_text(resume_data.get('summary', '')),
        _flatten_to_text(sections),
    ]
    resume_full_text = ' '.join(p for p in text_parts if p).strip()
    resume_keywords = extract_keywords_from_text(resume_full_text)

    # 2. Keyword Coverage (Weight: 30)
    kw_score = 0
    matched_keywords = []
    missing_keywords = []

    jd_clean = sanitize_text_value(job_description).strip()
    if jd_clean:
        jd_keywords = extract_keywords_from_text(jd_clean)
        if jd_keywords:
            matched = jd_keywords.intersection(resume_keywords)
            matched_keywords = sorted(matched)
            missing_keywords = sorted(jd_keywords - resume_keywords)[:15]
            coverage_pct = len(matched) / len(jd_keywords)
            kw_score = int(round(coverage_pct * 30))
            status = 'pass' if coverage_pct >= 0.6 else ('warning' if coverage_pct >= 0.3 else 'fail')
            checks.append({
                'category': 'Keywords',
                'label': f'Job Keyword Coverage ({len(matched)} of {len(jd_keywords)} matched)',
                'status': status,
                'points': kw_score,
            })
        else:
            checks.append({'category': 'Keywords', 'label': 'No extractable keywords found in job description', 'status': 'warning', 'points': 0})
    else:
        matched_general = resume_keywords.intersection(TECH_KEYWORDS)
        matched_keywords = sorted(matched_general)
        if len(matched_general) >= 6:
            kw_score = 25
            checks.append({'category': 'Keywords', 'label': f'Technical Competency Keywords ({len(matched_general)} found)', 'status': 'pass', 'points': 25})
        elif len(matched_general) >= 3:
            kw_score = 18
            checks.append({'category': 'Keywords', 'label': f'Moderate Technical Keywords ({len(matched_general)} found)', 'status': 'warning', 'points': 18})
        elif len(matched_general) >= 1:
            kw_score = 10
            checks.append({'category': 'Keywords', 'label': f'Few Technical Keywords ({len(matched_general)} found)', 'status': 'fail', 'points': 10})
        else:
            kw_score = 0
            checks.append({'category': 'Keywords', 'label': 'No technical keywords detected yet', 'status': 'fail', 'points': 0})

    # 3. Content Clarity & Action Verbs (Weight: 20)
    clarity_score = 0
    tokens = re.findall(r"[a-z]+", resume_full_text.lower())
    token_set = set(tokens)
    first_person = {'i', 'me', 'my', 'myself'}
    found_first_person = token_set.intersection(first_person)

    if not resume_full_text:
        checks.append({'category': 'Clarity', 'label': 'No resume content added yet', 'status': 'fail', 'points': 0})
    elif not found_first_person:
        clarity_score += 10
        checks.append({'category': 'Clarity', 'label': 'No first-person pronouns (I, me, my)', 'status': 'pass', 'points': 10})
    else:
        clarity_score += 4
        checks.append({'category': 'Clarity', 'label': 'Avoid first-person pronouns (e.g. "I", "my")', 'status': 'warning', 'points': 4})

    found_action_verbs = token_set.intersection(ACTION_VERBS_SET)
    if len(found_action_verbs) >= 4:
        clarity_score += 10
        checks.append({'category': 'Clarity', 'label': f'Strong Action Verbs ({len(found_action_verbs)} found)', 'status': 'pass', 'points': 10})
    elif len(found_action_verbs) >= 2:
        clarity_score += 6
        checks.append({'category': 'Clarity', 'label': f'Add more action verbs ({len(found_action_verbs)} found)', 'status': 'warning', 'points': 6})
    elif len(found_action_verbs) == 1:
        clarity_score += 2
        checks.append({'category': 'Clarity', 'label': 'Only 1 strong action verb found in bullets/summary', 'status': 'fail', 'points': 2})
    else:
        checks.append({'category': 'Clarity', 'label': 'Missing strong action verbs in project/experience descriptions', 'status': 'fail', 'points': 0})

    # 4. Consistency & Profile Links (Weight: 15)
    consistency_score = 0
    has_links = bool(resume_data.get('linkedin') or resume_data.get('github') or resume_data.get('portfolio'))
    if has_links:
        consistency_score += 8
        checks.append({'category': 'Consistency', 'label': 'Online Profile / Portfolio links present', 'status': 'pass', 'points': 8})
    else:
        consistency_score += 2
        checks.append({'category': 'Consistency', 'label': 'Add LinkedIn, GitHub, or Portfolio link', 'status': 'warning', 'points': 2})

    summary_text = sanitize_text_value(resume_data.get('summary', '')).strip()
    if len(summary_text) >= 40:
        consistency_score += 7
        checks.append({'category': 'Consistency', 'label': 'Concise professional summary present', 'status': 'pass', 'points': 7})
    elif summary_text:
        consistency_score += 2
        checks.append({'category': 'Consistency', 'label': 'Professional summary is too brief (aim for 40+ chars)', 'status': 'warning', 'points': 2})
    else:
        checks.append({'category': 'Consistency', 'label': 'Professional summary is missing', 'status': 'fail', 'points': 0})

    # 5. Simple Layout & Formatting (Weight: 10)
    layout_score = 10
    checks.append({'category': 'Formatting', 'label': 'ATS single-column readable structure', 'status': 'pass', 'points': 10})

    total_score = min(max(sec_score + kw_score + clarity_score + consistency_score + layout_score, 0), 100)

    recommendations = []
    if not has_contact:
        recommendations.append('Complete your full name, email, and phone number in the Contact tab.')
    if not has_education:
        recommendations.append('Add at least one entry in the Education tab.')
    if not has_skills:
        recommendations.append('List your real technical skills categorized clearly in the Skills tab.')
    if not has_projects_or_exp:
        recommendations.append('Add Work Experience or Technical Projects with action-oriented bullet points.')
    if missing_keywords:
        recommendations.append(f'Consider naturally including relevant JD keywords you actually possess: {", ".join(missing_keywords[:6])}')
    if found_first_person:
        recommendations.append('Replace personal pronouns ("I built", "My project") with active phrasing ("Built", "Engineered").')
    if not has_links:
        recommendations.append('Add your LinkedIn, GitHub, or Portfolio URL for recruiter verification.')
    if len(found_action_verbs) < 3 and resume_full_text:
        recommendations.append('Open bullet points with strong past-tense verbs such as Built, Engineered, Implemented, or Automated.')
    if not recommendations:
        recommendations.append('Strong ATS readiness! Keep all dates, skills, and project details factually accurate.')

    return {
        'total_score': total_score,
        'category_scores': {
            'required_sections': sec_score,
            'keyword_coverage': kw_score,
            'content_clarity': clarity_score,
            'consistency': consistency_score,
            'formatting': layout_score,
        },
        'checks': checks,
        'matched_keywords': matched_keywords,
        'missing_keywords': missing_keywords,
        'recommendations': recommendations,
    }
