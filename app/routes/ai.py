from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models import AISuggestion
from app.models.resume import sanitize_text_value
from app.services.resume_service import get_user_resume_or_404
from app.services.ai_service import generate_summary_suggestion, improve_bullet_point

ai_bp = Blueprint('ai', __name__)


@ai_bp.route('/api/resume/<int:id>/ai/summary', methods=['POST'])
@login_required
def ai_summary(id):
    resume = get_user_resume_or_404(id, current_user.id)
    payload = request.get_json(silent=True) or {}

    role = sanitize_text_value(payload.get('role') or resume.target_role or '').strip()
    name = sanitize_text_value(payload.get('name') or resume.full_name or current_user.name).strip()
    raw_summary = sanitize_text_value(payload.get('summary') if 'summary' in payload else (resume.summary or '')).strip()

    # Prefer live skills passed from current form; fallback to saved DB skills
    live_skills = sanitize_text_value(payload.get('skills', '')).strip()
    if live_skills:
        skills_str = live_skills
    else:
        skills_list = []
        for sec in resume.sections:
            if sec.section_type == 'skills':
                content = sec.get_content()
                if isinstance(content, dict):
                    val = sanitize_text_value(content.get('items', '')).strip()
                    if val:
                        skills_list.append(val)
                elif isinstance(content, str):
                    val = sanitize_text_value(content).strip()
                    if val:
                        skills_list.append(val)
        skills_str = ', '.join(skills_list)

    result = generate_summary_suggestion(name, role, skills_str, raw_summary)

    if not result['suggestion']:
        return jsonify({
            'status': 'error',
            'message': result['rationale'],
        }), 400

    suggestion_record = AISuggestion(
        resume_id=resume.id,
        section_type='summary',
        original_text=raw_summary,
        suggestion_text=result['suggestion'],
        rationale=result['rationale'],
    )
    db.session.add(suggestion_record)
    db.session.commit()

    return jsonify({
        'status': 'success',
        'suggestion_id': suggestion_record.id,
        'suggestion': result['suggestion'],
        'source': result['source'],
        'rationale': result['rationale'],
    })


@ai_bp.route('/api/resume/<int:id>/ai/bullet', methods=['POST'])
@login_required
def ai_bullet(id):
    resume = get_user_resume_or_404(id, current_user.id)
    payload = request.get_json(silent=True) or {}

    bullet_text = sanitize_text_value(payload.get('text', '')).strip()
    context = sanitize_text_value(payload.get('context', 'Experience/Project')).strip()

    if not bullet_text:
        return jsonify({'status': 'error', 'message': 'Bullet text cannot be empty.'}), 400

    result = improve_bullet_point(bullet_text, context)

    suggestion_record = AISuggestion(
        resume_id=resume.id,
        section_type='bullet',
        original_text=bullet_text,
        suggestion_text=result['suggestion'],
        rationale=result['rationale'],
    )
    db.session.add(suggestion_record)
    db.session.commit()

    return jsonify({
        'status': 'success',
        'suggestion_id': suggestion_record.id,
        'suggestion': result['suggestion'],
        'source': result['source'],
        'rationale': result['rationale'],
    })


@ai_bp.route('/api/resume/<int:id>/ai/history', methods=['GET'])
@login_required
def ai_history(id):
    resume = get_user_resume_or_404(id, current_user.id)
    records = (
        AISuggestion.query.filter_by(resume_id=resume.id)
        .order_by(AISuggestion.created_at.desc())
        .limit(20)
        .all()
    )
    return jsonify({
        'status': 'success',
        'history': [rec.to_dict() for rec in records],
    })


@ai_bp.route('/api/resume/<int:id>/ai/suggestion/<int:suggestion_id>/status', methods=['POST'])
@login_required
def ai_suggestion_status(id, suggestion_id):
    resume = get_user_resume_or_404(id, current_user.id)
    record = AISuggestion.query.filter_by(id=suggestion_id, resume_id=resume.id).first()
    if not record:
        return jsonify({'status': 'error', 'message': 'Suggestion not found.'}), 404

    payload = request.get_json(silent=True) or {}
    new_status = payload.get('status', '')
    if new_status not in ('accepted', 'rejected'):
        return jsonify({'status': 'error', 'message': 'Invalid status.'}), 400

    record.status = new_status
    db.session.commit()
    return jsonify({'status': 'success', 'suggestion_id': record.id, 'new_status': record.status})
