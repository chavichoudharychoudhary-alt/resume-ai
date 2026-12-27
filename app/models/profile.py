from app.extensions import db

class Profile(db.Model):
    __tablename__ = 'profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    phone = db.Column(db.String(30), default='')
    location = db.Column(db.String(120), default='')
    headline = db.Column(db.String(150), default='')
    linkedin = db.Column(db.String(255), default='')
    github = db.Column(db.String(255), default='')
    portfolio = db.Column(db.String(255), default='')

    def to_dict(self):
        return {
            'phone': self.phone or '',
            'location': self.location or '',
            'headline': self.headline or '',
            'linkedin': self.linkedin or '',
            'github': self.github or '',
            'portfolio': self.portfolio or ''
        }

    def __repr__(self):
        return f'<Profile UserID={self.user_id}>'
