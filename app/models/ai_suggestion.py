from datetime import datetime, timezone
from app.extensions import db


def _utc_now():
    return datetime.now(timezone.utc)


class AISuggestion(db.Model):
    __tablename__ = 'ai_suggestions'

    id = db.Column(db.Integer, primary_key=True)
    resume_id = db.Column(db.Integer, db.ForeignKey('resumes.id', ondelete='CASCADE'), nullable=False, index=True)
    section_type = db.Column(db.String(50), nullable=False)  # summary, bullet
    original_text = db.Column(db.Text, nullable=False)
    suggestion_text = db.Column(db.Text, nullable=False)
    rationale = db.Column(db.Text, default='')
    status = db.Column(db.String(20), default='pending')  # pending, accepted, rejected
    created_at = db.Column(db.DateTime(timezone=True), default=_utc_now)

    def to_dict(self):
        return {
            'id': self.id,
            'resume_id': self.resume_id,
            'section_type': self.section_type,
            'original_text': self.original_text,
            'suggestion_text': self.suggestion_text,
            'rationale': self.rationale,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else '',
        }

    def __repr__(self):
        return f'<AISuggestion {self.section_type} Status={self.status}>'
