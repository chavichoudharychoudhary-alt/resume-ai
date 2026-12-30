import os
import re
import requests
from flask import current_app, has_app_context
from app.models.resume import sanitize_text_value


def _get_api_key():
    if has_app_context():
        return (current_app.config.get('GEMINI_API_KEY') or os.environ.get('GEMINI_API_KEY', '')).strip()
    return os.environ.get('GEMINI_API_KEY', '').strip()


def _get_model():
    if has_app_context():
        return (current_app.config.get('GEMINI_MODEL') or os.environ.get('GEMINI_MODEL', 'gemini-3.5-flash-lite')).strip()
    return os.environ.get('GEMINI_MODEL', 'gemini-3.5-flash-lite').strip()


def _log_warning(msg):
    if has_app_context():
        current_app.logger.warning(msg)
    else:
        print(f'Warning: {msg}')


ACTION_VERBS = {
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

WEAK_STARTER_PATTERNS = [
    (re.compile(r'^(i\s+)?was\s+responsible\s+for\s+', re.I), 'Spearheaded '),
    (re.compile(r'^(i\s+)?responsible\s+for\s+', re.I), 'Spearheaded '),
    (re.compile(r'^(i\s+)?worked\s+on\s+', re.I), 'Engineered '),
    (re.compile(r'^(i\s+)?worked\s+with\s+', re.I), 'Collaborated with '),
    (re.compile(r'^(i\s+)?helped\s+(to\s+|in\s+|with\s+)?', re.I), 'Contributed to '),
    (re.compile(r'^(i\s+)?assisted\s+(in\s+|with\s+)?', re.I), 'Supported '),
    (re.compile(r'^(i\s+)?made\s+', re.I), 'Developed '),
    (re.compile(r'^(i\s+)?did\s+', re.I), 'Executed '),
    (re.compile(r'^(i\s+)?used\s+', re.I), 'Leveraged '),
    (re.compile(r'^(i\s+)?learned\s+(how\s+to\s+|about\s+)?', re.I), 'Applied '),
    (re.compile(r'^i\s+', re.I), ''),
]


def _clean_skills_list(skills_str):
    if not skills_str:
        return []
    seen = set()
    cleaned = []
    for part in re.split(r'[,;\n]+', str(skills_str)):
        token = sanitize_text_value(part).strip()
        if not token or '<built-in method' in token.lower():
            continue
        key = token.lower()
        if key not in seen:
            seen.add(key)
            cleaned.append(token)
    return cleaned


def generate_summary_suggestion(name, role, skills_str, raw_summary=''):
    """Generate a concise 2-3 sentence summary strictly grounded in user-provided facts."""
    role_clean = sanitize_text_value(role).strip()
    skills = _clean_skills_list(skills_str)
    draft_clean = sanitize_text_value(raw_summary).strip()
    skills_joined = ', '.join(skills)

    if not role_clean and not skills and not draft_clean:
        return {
            'suggestion': '',
            'source': 'Validation',
            'rationale': 'Add your target role or skills first so the assistant only uses your real facts.',
        }

    api_key = _get_api_key()
    if api_key:
        try:
            prompt = (
                'You are an expert ATS resume editor.\n'
                f'Candidate Name: {sanitize_text_value(name).strip()}\n'
                f'Target Role: {role_clean}\n'
                f'Verified Skills: {skills_joined}\n'
                f'Existing Draft: {draft_clean}\n\n'
                'Task: Write a concise, impactful 2 to 3 sentence professional summary.\n'
                'Rules:\n'
                '1. Use ONLY the target role, verified skills, and facts from the existing draft.\n'
                '2. Do NOT invent fake years of experience, degrees, certifications, metrics, or companies.\n'
                '3. Avoid first-person pronouns (I, me, my).\n'
                '4. Return plain text only without quotes or markdown.\n'
            )
            model = _get_model()
            url = f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'
            payload = {
                'contents': [{'parts': [{'text': prompt}]}],
                'generationConfig': {'temperature': 0.35, 'maxOutputTokens': 512},
            }
            res = requests.post(url, json=payload, headers={'x-goog-api-key': api_key}, timeout=15)
            if res.status_code == 200:
                data = res.json()
                text = data['candidates'][0]['content']['parts'][0]['text'].strip()
                if text:
                    return {
                        'suggestion': text,
                        'source': f'Gemini AI ({model})',
                        'rationale': 'Role-targeted summary generated strictly from your provided role, skills, and draft.',
                    }
            else:
                _log_warning(f'Gemini API returned HTTP {res.status_code}; using offline rule-based engine.')
        except Exception as e:
            _log_warning(f'AI API call failed, falling back to rule-based engine: {e}')

    # Honest offline rule-based fallback using strictly user-provided role and skills
    role_phrase = role_clean if role_clean else 'candidate'
    if skills:
        highlighted = ', '.join(skills[:6])
        summary = (
            f'Detail-oriented {role_phrase} with hands-on experience in {highlighted}. '
            'Focused on delivering reliable, maintainable solutions grounded in clean engineering practices. '
            'Seeking to contribute technical execution and continuous learning to a collaborative team.'
        )
    else:
        summary = (
            f'Detail-oriented {role_phrase} focused on delivering reliable, user-centered outcomes '
            'through structured problem solving and collaborative execution. '
            'Add your technical skills in the Skills tab to tailor this summary further.'
        )

    return {
        'suggestion': summary,
        'source': 'Rule-Based Assistant (Offline)',
        'rationale': (
            f'Built strictly from your target role and {len(skills)} provided skill(s); '
            'no credentials or metrics were invented.'
        ),
    }


def improve_bullet_point(bullet_text, role_or_project='Project'):
    """Polish a single bullet point without doubling verbs or fabricating metrics."""
    cleaned = sanitize_text_value(bullet_text).strip()
    cleaned = re.sub(r'^[•\-\*\s]+', '', cleaned)
    if not cleaned:
        return {
            'suggestion': '',
            'source': 'N/A',
            'rationale': 'Input was empty.',
        }

    api_key = _get_api_key()
    if api_key:
        try:
            prompt = (
                'You are an ATS resume bullet point optimization assistant.\n'
                f'Context: {sanitize_text_value(role_or_project).strip()}\n'
                f'Original Bullet: "{cleaned}"\n\n'
                'Task: Rewrite this single bullet point to be clear, active, and ATS-friendly.\n'
                'Rules:\n'
                '1. Start with ONE strong past-tense action verb.\n'
                '2. Do NOT invent fake numbers, percentages, tools, or outcomes.\n'
                '3. Output exactly one plain-text line without leading bullet symbols.\n'
            )
            model = _get_model()
            url = f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'
            payload = {
                'contents': [{'parts': [{'text': prompt}]}],
                'generationConfig': {'temperature': 0.25, 'maxOutputTokens': 256},
            }
            res = requests.post(url, json=payload, headers={'x-goog-api-key': api_key}, timeout=15)
            if res.status_code == 200:
                data = res.json()
                text = data['candidates'][0]['content']['parts'][0]['text'].strip()
                text = re.sub(r'^[•\-\*\s]+', '', text)
                if text:
                    return {
                        'suggestion': text,
                        'source': f'Gemini AI ({model})',
                        'rationale': 'Polished into concise, active phrasing without inventing facts.',
                    }
            else:
                _log_warning(f'Gemini API returned HTTP {res.status_code}; using offline rule-based engine.')
        except Exception as e:
            _log_warning(f'AI API call failed, falling back to rule-based engine: {e}')

    # Offline rule-based polishing (prevents double verbs like "Engineered and maintained built...")
    improved = cleaned
    replaced_weak = False
    for pattern, replacement in WEAK_STARTER_PATTERNS:
        if pattern.search(improved):
            improved = pattern.sub(replacement, improved, count=1).strip()
            replaced_weak = True
            break

    # Remove redundant filler phrases
    improved = re.sub(r'\s{2,}', ' ', improved).strip()
    if improved:
        improved = improved[0].upper() + improved[1:]

    words = re.findall(r"[a-zA-Z]+", improved)
    first_word = words[0].lower() if words else ''
    has_metric = bool(re.search(r'\d', improved))

    if replaced_weak:
        rationale = 'Replaced passive starter phrasing with a strong action verb.'
    elif first_word in ACTION_VERBS:
        rationale = f'Already opens with a strong action verb ("{words[0]}"). Cleaned formatting and punctuation.'
    else:
        rationale = 'Cleaned phrasing. Consider opening with a past-tense verb (e.g. Built, Implemented, Optimized).'

    if not has_metric:
        rationale += ' Add a real measurable outcome (if available) for stronger impact.'

    if improved and improved[-1] not in '.!?':
        improved += '.'

    return {
        'suggestion': improved,
        'source': 'Rule-Based Assistant (Offline)',
        'rationale': rationale,
    }
