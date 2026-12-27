from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Resume, AISuggestion, JobDescription
from app.services.ats_service import evaluate_resume_ats

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/dashboard')
@login_required
def index():
    user_resumes = (
        Resume.query.filter_by(user_id=current_user.id)
        .order_by(Resume.updated_at.desc())
        .all()
    )

    resume_cards = []
    scores = []
    resume_ids = [r.id for r in user_resumes]

    for r in user_resumes:
        data = r.to_dict()
        ats_eval = evaluate_resume_ats(data)
        score = ats_eval['total_score']
        scores.append(score)
        resume_cards.append({
            'resume': r,
            'data': data,
            'ats_score': score,
        })

    ai_suggestions_count = (
        AISuggestion.query.filter(AISuggestion.resume_id.in_(resume_ids)).count()
        if resume_ids
        else 0
    )
    saved_jds_count = JobDescription.query.filter_by(user_id=current_user.id).count()

    stats = {
        'total_resumes': len(user_resumes),
        'avg_ats_score': round(sum(scores) / len(scores)) if scores else None,
        'best_ats_score': max(scores) if scores else None,
        'ai_suggestions_count': ai_suggestions_count,
        'saved_jds_count': saved_jds_count,
    }

    return render_template(
        'dashboard/index.html',
        resume_cards=resume_cards,
        stats=stats,
        user=current_user,
    )
