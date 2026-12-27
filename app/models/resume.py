from datetime import datetime, timezone
from app.extensions import db


def _utc_now():
    return datetime.now(timezone.utc)


ALLOWED_TEMPLATES = ('ats_classic', 'modern_clean', 'minimal_clean')
ALLOWED_ACCENTS = ('#0f172a', '#2563eb', '#059669', '#7c3aed', '#dc2626')
ALLOWED_FONTS = (
    "'Calibri', sans-serif",
    "'Plus Jakarta Sans', sans-serif",
    "'Georgia', serif",
)


def sanitize_text_value(value):
    """Strip known Python dict-method corruption strings and handle non-strings safely."""
    if value is None:
        return ''
    text = str(value)
    if '<built-in method items of dict object' in text:
        return ''
    return text


class Resume(db.Model):
    __tablename__ = 'resumes'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    title = db.Column(db.String(150), nullable=False, default='Untitled Resume')
    target_role = db.Column(db.String(150), nullable=False, default='')
    template_id = db.Column(db.String(50), nullable=False, default='ats_classic')
    accent_color = db.Column(db.String(20), nullable=False, default='#0f172a')
    font_family = db.Column(db.String(80), nullable=False, default="'Calibri', sans-serif")

    # Direct candidate header fields stored in DB
    full_name = db.Column(db.String(120), default='')
    email = db.Column(db.String(120), default='')
    phone = db.Column(db.String(50), default='')
    location = db.Column(db.String(120), default='')
    linkedin = db.Column(db.String(255), default='')
    github = db.Column(db.String(255), default='')
    portfolio = db.Column(db.String(255), default='')
    summary = db.Column(db.Text, default='')

    created_at = db.Column(db.DateTime(timezone=True), default=_utc_now)
    updated_at = db.Column(db.DateTime(timezone=True), default=_utc_now, onupdate=_utc_now)

    # Relationships
    sections = db.relationship(
        'ResumeSection',
        backref='resume',
        lazy='joined',
        order_by='ResumeSection.sort_order',
        cascade='all, delete-orphan',
    )
    suggestions = db.relationship(
        'AISuggestion',
        backref='resume',
        lazy='dynamic',
        cascade='all, delete-orphan',
    )

    def to_dict(self):
        grouped_sections = {
            'education': [],
            'skills': [],
            'experience': [],
            'projects': [],
            'certifications': [],
        }
        for sec in self.sections:
            content = sec.get_content()
            if sec.section_type == 'skills' and isinstance(content, dict):
                content = {
                    'category': sanitize_text_value(content.get('category', '')),
                    'items': sanitize_text_value(content.get('items', '')),
                }
            if sec.section_type not in grouped_sections:
                grouped_sections[sec.section_type] = []
            grouped_sections[sec.section_type].append(content)

        return {
            'id': self.id,
            'title': self.title or '',
            'target_role': self.target_role or '',
            'template_id': self.template_id if self.template_id in ALLOWED_TEMPLATES else 'ats_classic',
            'accent_color': self.accent_color if self.accent_color in ALLOWED_ACCENTS else '#0f172a',
            'font_family': self.font_family if self.font_family in ALLOWED_FONTS else ALLOWED_FONTS[0],
            'full_name': self.full_name or '',
            'email': self.email or '',
            'phone': self.phone or '',
            'location': self.location or '',
            'linkedin': self.linkedin or '',
            'github': self.github or '',
            'portfolio': self.portfolio or '',
            'summary': sanitize_text_value(self.summary or ''),
            'sections': grouped_sections,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else '',
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M') if self.updated_at else '',
        }

    def __repr__(self):
        return f'<Resume {self.title} (ID={self.id})>'
