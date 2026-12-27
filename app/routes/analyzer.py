from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from app.extensions import db
from app.models import JobDescription
from app.services.resume_service import get_user_resume_or_404, clean_str
from app.services.ats_service import evaluate_resume_ats

analyzer_bp = Blueprint('analyzer', __name__)


@analyzer_bp.route('/resume/<int:id>/analyze', methods=['GET', 'POST'])
@login_required
def analyze(id):
    resume = get_user_resume_or_404(id, current_user.id)
    resume_data = resume.to_dict()

    job_title = ''
    job_description = ''
    company = ''

    if request.method == 'POST':
        payload = request.get_json(silent=True) if request.is_json else request.form
        payload = payload or {}
        job_title = clean_str(payload.get('job_title', ''), 150)
        company = clean_str(payload.get('company', ''), 150)
        job_description = clean_str(payload.get('job_description', ''), 10000)

        if job_title and job_description:
            jd = JobDescription(
                user_id=current_user.id,
                title=job_title,
                company=company,
                description_text=job_description,
            )
            db.session.add(jd)
            db.session.commit()
        elif request.is_json:
            return jsonify({'status': 'error', 'message': 'Job title and description are required.'}), 400
    else:
        jd_id = request.args.get('jd_id', type=int)
        if jd_id:
            saved_jd = JobDescription.query.filter_by(id=jd_id, user_id=current_user.id).first()
            if saved_jd:
                job_title = saved_jd.title
                company = saved_jd.company or ''
                job_description = saved_jd.description_text

    ats_result = evaluate_resume_ats(resume_data, job_description)

    if request.is_json:
        return jsonify({
            'status': 'success',
            'ats': ats_result,
        })

    saved_jds = (
        JobDescription.query.filter_by(user_id=current_user.id)
        .order_by(JobDescription.created_at.desc())
        .limit(10)
        .all()
    )

    return render_template(
        'analyzer/index.html',
        resume=resume,
        ats=ats_result,
        job_title=job_title,
        company=company,
        job_description=job_description,
        saved_jds=saved_jds,
    )


@analyzer_bp.route('/resume/<int:id>/jd/<int:jd_id>/delete', methods=['POST'])
@login_required
def delete_jd(id, jd_id):
    resume = get_user_resume_or_404(id, current_user.id)
    jd = JobDescription.query.filter_by(id=jd_id, user_id=current_user.id).first()
    if jd:
        db.session.delete(jd)
        db.session.commit()
        flash('Saved job description removed.', 'info')
    return redirect(url_for('analyzer.analyze', id=resume.id))
