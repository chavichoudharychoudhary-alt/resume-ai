from urllib.parse import urlparse
from flask import abort
from app.extensions import db
from app.models import Resume, ResumeSection
from app.models.resume import (
    ALLOWED_TEMPLATES,
    ALLOWED_ACCENTS,
    ALLOWED_FONTS,
    sanitize_text_value,
)

ALLOWED_SECTIONS = ('education', 'skills', 'experience', 'projects', 'certifications')
MAX_ITEMS_PER_SECTION = 25
MAX_BULLETS_PER_ITEM = 15
MAX_TEXT_LEN = 2000


def clean_str(value, max_len=MAX_TEXT_LEN):
    """Trim string, strip corrupted dict-repr artifacts, and enforce length limit."""
    return sanitize_text_value(value).strip()[:max_len]


def clean_url(value, max_len=255):
    """Accept empty string or safe http/https URL (auto-prefix https:// if bare domain)."""
    raw = clean_str(value, max_len)
    if not raw:
        return ''
    parsed = urlparse(raw)
    if parsed.scheme:
        if parsed.scheme.lower() in ('http', 'https'):
            return raw
        return ''
    # Reject protocol-relative or javascript-like strings
    if raw.startswith('//') or ':' in raw.split('/')[0]:
        return ''
    return f'https://{raw}'


def _clean_bullets(raw_bullets):
    if isinstance(raw_bullets, str):
        lines = raw_bullets.splitlines()
    elif isinstance(raw_bullets, list):
        lines = raw_bullets
    else:
        return []
    cleaned = []
    for entry in lines:
        b = clean_str(entry, 500)
        if b:
            cleaned.append(b)
        if len(cleaned) >= MAX_BULLETS_PER_ITEM:
            break
    return cleaned


def normalize_section_item(section_type, raw_item):
    """Validate and normalize a single section item dict. Returns None if empty."""
    if not isinstance(raw_item, dict):
        return None

    if section_type == 'education':
        item = {
            'degree': clean_str(raw_item.get('degree'), 180),
            'institution': clean_str(raw_item.get('institution'), 200),
            'years': clean_str(raw_item.get('years'), 60),
            'grade': clean_str(raw_item.get('grade'), 60),
            'details': clean_str(raw_item.get('details'), 600),
        }
        return item if any(item.values()) else None

    if section_type == 'skills':
        item = {
            'category': clean_str(raw_item.get('category'), 100),
            'items': clean_str(raw_item.get('items'), 600),
        }
        return item if any(item.values()) else None

    if section_type == 'experience':
        item = {
            'role': clean_str(raw_item.get('role'), 150),
            'company': clean_str(raw_item.get('company'), 150),
            'duration': clean_str(raw_item.get('duration'), 80),
            'location': clean_str(raw_item.get('location'), 120),
            'bullets': _clean_bullets(raw_item.get('bullets')),
        }
        has_content = any(item[k] for k in ('role', 'company', 'duration', 'location')) or bool(item['bullets'])
        return item if has_content else None

    if section_type == 'projects':
        item = {
            'name': clean_str(raw_item.get('name'), 180),
            'tools': clean_str(raw_item.get('tools'), 250),
            'link': clean_url(raw_item.get('link'), 255),
            'bullets': _clean_bullets(raw_item.get('bullets')),
        }
        has_content = any(item[k] for k in ('name', 'tools', 'link')) or bool(item['bullets'])
        return item if has_content else None

    if section_type == 'certifications':
        item = {
            'name': clean_str(raw_item.get('name'), 200),
            'issuer': clean_str(raw_item.get('issuer'), 180),
            'year': clean_str(raw_item.get('year'), 30),
        }
        return item if any(item.values()) else None

    return None


def validate_sections_payload(raw_sections):
    """Normalize entire sections payload dict using strict schema allowlists."""
    if not isinstance(raw_sections, dict):
        raise ValueError('Sections must be an object mapping section names to lists.')

    normalized = {}
    for section_type in ALLOWED_SECTIONS:
        raw_items = raw_sections.get(section_type, [])
        if not isinstance(raw_items, list):
            raise ValueError(f'Section "{section_type}" must be a list.')
        cleaned_items = []
        for raw_item in raw_items[:MAX_ITEMS_PER_SECTION]:
            item = normalize_section_item(section_type, raw_item)
            if item is not None:
                cleaned_items.append(item)
        normalized[section_type] = cleaned_items
    return normalized


def validate_template_id(value):
    return value if value in ALLOWED_TEMPLATES else 'ats_classic'


def validate_accent_color(value):
    return value if value in ALLOWED_ACCENTS else '#0f172a'


def validate_font_family(value):
    return value if value in ALLOWED_FONTS else ALLOWED_FONTS[0]


def get_user_resume_or_404(resume_id, user_id):
    resume = Resume.query.filter_by(id=resume_id, user_id=user_id).first()
    if not resume:
        abort(404, description='Resume not found or unauthorized access.')
    return resume


def create_resume(user, title, target_role='', template_id='ats_classic'):
    """Create a fresh resume populated solely from the authenticated user's own profile."""
    profile = user.profile
    clean_title = clean_str(title, 150)
    if not clean_title:
        raise ValueError('Resume title is required.')

    resume = Resume(
        user_id=user.id,
        title=clean_title,
        target_role=clean_str(target_role, 150),
        template_id=validate_template_id(template_id),
        accent_color='#0f172a',
        font_family=ALLOWED_FONTS[0],
        full_name=clean_str(user.name, 120),
        email=clean_str(user.email, 120),
        phone=clean_str(profile.phone if profile else '', 50),
        location=clean_str(profile.location if profile else '', 120),
        linkedin=clean_url(profile.linkedin if profile else '', 255),
        github=clean_url(profile.github if profile else '', 255),
        portfolio=clean_url(profile.portfolio if profile else '', 255),
        summary='',
    )
    db.session.add(resume)
    db.session.commit()
    return resume


def duplicate_resume(resume_id, user_id):
    original = get_user_resume_or_404(resume_id, user_id)
    copy_resume = Resume(
        user_id=user_id,
        title=f'{original.title} (Copy)'[:150],
        target_role=original.target_role,
        template_id=original.template_id,
        accent_color=original.accent_color,
        font_family=original.font_family,
        full_name=original.full_name,
        email=original.email,
        phone=original.phone,
        location=original.location,
        linkedin=original.linkedin,
        github=original.github,
        portfolio=original.portfolio,
        summary=original.summary,
    )
    db.session.add(copy_resume)
    db.session.flush()

    for sec in original.sections:
        new_sec = ResumeSection(
            resume_id=copy_resume.id,
            section_type=sec.section_type,
            sort_order=sec.sort_order,
            content_json=sec.content_json,
        )
        db.session.add(new_sec)

    db.session.commit()
    return copy_resume
