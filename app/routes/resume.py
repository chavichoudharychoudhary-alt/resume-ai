from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_file
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Resume, ResumeSection
from app.services.resume_service import (
    get_user_resume_or_404,
    create_resume,
    duplicate_resume,
    clean_str,
    clean_url,
    validate_sections_payload,
    validate_template_id,
    validate_accent_color,
    validate_font_family,
)
from app.services.export_service import generate_pdf_export, generate_docx_export
from app.services.ats_service import evaluate_resume_ats

resume_bp = Blueprint('resume', __name__)


def _safe_filename(title, ext):
    clean_title = ''.join(c for c in (title or 'Resume') if c.isalnum() or c in (' ', '_', '-')).strip()
    if not clean_title:
        clean_title = 'Resume'
    return f"{clean_title.replace(' ', '_')}.{ext}"


@resume_bp.route('/api/resumes', methods=['GET'])
@login_required
def api_list_resumes():
    user_resumes = (
        Resume.query.filter_by(user_id=current_user.id)
        .order_by(Resume.updated_at.desc())
        .all()
    )
    items = []
    for r in user_resumes:
        data = r.to_dict()
        data['ats_score'] = evaluate_resume_ats(data)['total_score']
        items.append(data)
    return jsonify({'status': 'success', 'resumes': items})


@resume_bp.route('/api/resume/<int:id>', methods=['GET'])
@login_required
def api_get_resume(id):
    resume = get_user_resume_or_404(id, current_user.id)
    data = resume.to_dict()
    return jsonify({
        'status': 'success',
        'resume': data,
        'ats': evaluate_resume_ats(data),
    })


@resume_bp.route('/api/resume/<int:id>/ats', methods=['GET'])
@login_required
def api_get_ats(id):
    resume = get_user_resume_or_404(id, current_user.id)
    return jsonify({
        'status': 'success',
        'ats': evaluate_resume_ats(resume.to_dict()),
    })


@resume_bp.route('/resume/new', methods=['GET', 'POST'])
@login_required
def new():
    if request.method == 'POST':
        title = clean_str(request.form.get('title', ''), 150)
        target_role = clean_str(request.form.get('target_role', ''), 150)
        template_id = validate_template_id(request.form.get('template_id', 'ats_classic'))

        if not title:
            flash('Please enter a resume title.', 'danger')
            return render_template('resume/new.html', title=title, target_role=target_role, template_id=template_id)

        resume = create_resume(
            current_user,
            title=title,
            target_role=target_role,
            template_id=template_id,
        )
        flash(f'Fresh resume "{resume.title}" created! Add your own details below.', 'success')
        return redirect(url_for('resume.builder', id=resume.id))

    return render_template('resume/new.html', title='', target_role='', template_id='ats_classic')


@resume_bp.route('/resume/<int:id>/builder', methods=['GET'])
@login_required
def builder(id):
    resume = get_user_resume_or_404(id, current_user.id)
    resume_data = resume.to_dict()
    ats_result = evaluate_resume_ats(resume_data)
    return render_template(
        'resume/builder.html',
        resume=resume,
        resume_data=resume_data,
        ats=ats_result,
    )


@resume_bp.route('/resume/<int:id>/preview', methods=['GET'])
@login_required
def preview(id):
    resume = get_user_resume_or_404(id, current_user.id)
    resume_data = resume.to_dict()
    return render_template('resume/preview.html', resume=resume, resume_data=resume_data)


@resume_bp.route('/resume/<int:id>/update', methods=['POST'])
@login_required
def update(id):
    resume = get_user_resume_or_404(id, current_user.id)
    payload = request.get_json(silent=True) if request.is_json else request.form
    if not payload:
        return jsonify({'status': 'error', 'message': 'Empty payload.'}), 400

    # Validate title first if provided
    if 'title' in payload:
        new_title = clean_str(payload.get('title'), 150)
        if not new_title:
            if request.is_json:
                return jsonify({'status': 'error', 'message': 'Resume title cannot be empty.'}), 400
            flash('Resume title cannot be empty.', 'danger')
            return redirect(url_for('resume.builder', id=resume.id))
        resume.title = new_title

    if 'target_role' in payload:
        resume.target_role = clean_str(payload.get('target_role'), 150)
    if 'full_name' in payload:
        resume.full_name = clean_str(payload.get('full_name'), 120)
    if 'email' in payload:
        resume.email = clean_str(payload.get('email'), 120)
    if 'phone' in payload:
        resume.phone = clean_str(payload.get('phone'), 50)
    if 'location' in payload:
        resume.location = clean_str(payload.get('location'), 120)
    if 'linkedin' in payload:
        resume.linkedin = clean_url(payload.get('linkedin'), 255)
    if 'github' in payload:
        resume.github = clean_url(payload.get('github'), 255)
    if 'portfolio' in payload:
        resume.portfolio = clean_url(payload.get('portfolio'), 255)
    if 'summary' in payload:
        resume.summary = clean_str(payload.get('summary'), 2000)
    if 'template_id' in payload:
        resume.template_id = validate_template_id(payload.get('template_id'))
    if 'accent_color' in payload:
        resume.accent_color = validate_accent_color(payload.get('accent_color'))
    if 'font_family' in payload:
        resume.font_family = validate_font_family(payload.get('font_family'))

    # Validate sections strictly before mutating DB
    if 'sections' in payload:
        try:
            normalized_sections = validate_sections_payload(payload['sections'])
        except ValueError as err:
            db.session.rollback()
            if request.is_json:
                return jsonify({'status': 'error', 'message': str(err)}), 400
            flash(str(err), 'danger')
            return redirect(url_for('resume.builder', id=resume.id))

        ResumeSection.query.filter_by(resume_id=resume.id).delete()
        sort_order = 0
        for section_type, items in normalized_sections.items():
            for item in items:
                sec = ResumeSection(
                    resume_id=resume.id,
                    section_type=section_type,
                    sort_order=sort_order,
                )
                sec.set_content(item)
                db.session.add(sec)
                sort_order += 1

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        if request.is_json:
            return jsonify({'status': 'error', 'message': 'Database error while saving resume.'}), 500
        flash('Could not save resume due to a database error.', 'danger')
        return redirect(url_for('resume.builder', id=resume.id))

    if request.is_json:
        # Expire & reload sections so response always reflects persisted DB state
        db.session.expire_all()
        fresh_resume = get_user_resume_or_404(id, current_user.id)
        updated_data = fresh_resume.to_dict()
        ats_eval = evaluate_resume_ats(updated_data)
        return jsonify({
            'status': 'success',
            'message': 'All changes saved to database.',
            'pdf_url': url_for('resume.export_pdf', id=fresh_resume.id),
            'docx_url': url_for('resume.export_docx', id=fresh_resume.id),
            'resume': updated_data,
            'ats': ats_eval,
        })

    flash('Resume saved successfully!', 'success')
    return redirect(url_for('resume.builder', id=resume.id))


@resume_bp.route('/resume/<int:id>/duplicate', methods=['POST'])
@login_required
def duplicate(id):
    copy_resume = duplicate_resume(id, current_user.id)
    flash(f'Duplicate created: "{copy_resume.title}"', 'success')
    return redirect(url_for('dashboard.index'))


@resume_bp.route('/resume/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    resume = get_user_resume_or_404(id, current_user.id)
    title = resume.title
    db.session.delete(resume)
    db.session.commit()
    flash(f'Resume "{title}" deleted.', 'info')
    return redirect(url_for('dashboard.index'))


@resume_bp.route('/resume/<int:id>/export/pdf', methods=['GET'])
@login_required
def export_pdf(id):
    resume = get_user_resume_or_404(id, current_user.id)
    pdf_stream = generate_pdf_export(resume.to_dict())
    return send_file(
        pdf_stream,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=_safe_filename(resume.title, 'pdf'),
    )


@resume_bp.route('/resume/<int:id>/export/docx', methods=['GET'])
@login_required
def export_docx(id):
    resume = get_user_resume_or_404(id, current_user.id)
    docx_stream = generate_docx_export(resume.to_dict())
    return send_file(
        docx_stream,
        mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        as_attachment=True,
        download_name=_safe_filename(resume.title, 'docx'),
    )
