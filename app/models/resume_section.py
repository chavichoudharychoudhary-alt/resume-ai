import json
from app.extensions import db

class ResumeSection(db.Model):
    __tablename__ = 'resume_sections'

    id = db.Column(db.Integer, primary_key=True)
    resume_id = db.Column(db.Integer, db.ForeignKey('resumes.id', ondelete='CASCADE'), nullable=False, index=True)
    section_type = db.Column(db.String(50), nullable=False)  # education, experience, project, skill, certification
    content_json = db.Column(db.Text, nullable=False, default='{}')
    sort_order = db.Column(db.Integer, default=0)

    def set_content(self, data_dict):
        self.content_json = json.dumps(data_dict)

    def get_content(self):
        try:
            return json.loads(self.content_json)
        except Exception:
            return {}

    def __repr__(self):
        return f'<ResumeSection {self.section_type} (Order={self.sort_order})>'
