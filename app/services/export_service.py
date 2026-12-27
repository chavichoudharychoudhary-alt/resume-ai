import io
from xml.sax.saxutils import escape as xml_escape
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from app.models.resume import sanitize_text_value


def _esc(val):
    """Safely escape user text for ReportLab Paragraph XML markup."""
    return xml_escape(sanitize_text_value(val).strip())


def _hex_to_rgb(hex_color):
    clean = (hex_color or '#0f172a').lstrip('#')
    if len(clean) != 6:
        clean = '0f172a'
    try:
        return tuple(int(clean[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return (15, 23, 42)


def _iter_bullets(raw_bullets):
    if isinstance(raw_bullets, list):
        for b in raw_bullets:
            text = sanitize_text_value(b).strip()
            if text:
                yield text
    elif isinstance(raw_bullets, str):
        for line in raw_bullets.splitlines():
            text = sanitize_text_value(line).strip()
            if text:
                yield text


def generate_pdf_export(resume_data):
    """Generate a safe, ATS-friendly single-column PDF in memory using ReportLab."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.5 * inch,
        leftMargin=0.5 * inch,
        topMargin=0.5 * inch,
        bottomMargin=0.5 * inch,
    )

    accent_hex = resume_data.get('accent_color') or '#0f172a'
    if not accent_hex.startswith('#') or len(accent_hex) != 7:
        accent_hex = '#0f172a'
    template_id = resume_data.get('template_id') or 'ats_classic'
    header_align = 0 if template_id == 'modern_clean' else 1  # Left for modern, center otherwise
    accent_color = colors.HexColor(accent_hex)

    font_pref = (resume_data.get('font_family') or '').lower()
    if 'georgia' in font_pref or 'serif' in font_pref:
        body_font = 'Times-Roman'
        bold_font = 'Times-Bold'
        italic_font = 'Times-Italic'
    else:
        body_font = 'Helvetica'
        bold_font = 'Helvetica-Bold'
        italic_font = 'Helvetica-Oblique'

    story = []
    styles = getSampleStyleSheet()

    name_style = ParagraphStyle(
        'ResumeName',
        parent=styles['Normal'],
        fontName=bold_font,
        fontSize=18,
        leading=22,
        alignment=header_align,
        textColor=colors.HexColor('#0f172a'),
    )
    role_style = ParagraphStyle(
        'ResumeRole',
        parent=styles['Normal'],
        fontName=bold_font,
        fontSize=11,
        leading=14,
        alignment=header_align,
        textColor=accent_color,
    )
    contact_style = ParagraphStyle(
        'ResumeContact',
        parent=styles['Normal'],
        fontName=body_font,
        fontSize=9,
        leading=12,
        alignment=header_align,
        textColor=colors.HexColor('#475569'),
    )
    meta_style = ParagraphStyle(
        'ResumeMeta',
        parent=styles['Normal'],
        fontName=italic_font,
        fontSize=8.8,
        leading=12,
        alignment=0,
        textColor=colors.HexColor('#475569'),
    )
    section_heading_style = ParagraphStyle(
        'ResumeHeading',
        parent=styles['Normal'],
        fontName=bold_font,
        fontSize=10.5,
        leading=13.5,
        textColor=accent_color,
        spaceBefore=8,
        spaceAfter=2,
    )
    body_style = ParagraphStyle(
        'ResumeBody',
        parent=styles['Normal'],
        fontName=body_font,
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor('#1e293b'),
    )
    bullet_style = ParagraphStyle(
        'ResumeBullet',
        parent=styles['Normal'],
        fontName=body_font,
        fontSize=9,
        leading=12.5,
        leftIndent=15,
        firstLineIndent=-10,
        textColor=colors.HexColor('#1e293b'),
    )
    item_title_style = ParagraphStyle(
        'ResumeItemTitle',
        parent=styles['Normal'],
        fontName=bold_font,
        fontSize=10,
        leading=13,
        textColor=colors.HexColor('#0f172a'),
    )

    # 1. Header
    name = sanitize_text_value(resume_data.get('full_name')).strip()
    role = sanitize_text_value(resume_data.get('target_role')).strip()
    if name:
        story.append(Paragraph(_esc(name.upper()), name_style))
    if role:
        story.append(Paragraph(_esc(role), role_style))
    story.append(Spacer(1, 4))

    contacts = [_esc(resume_data.get(k)) for k in ('email', 'phone', 'location', 'linkedin', 'github', 'portfolio') if sanitize_text_value(resume_data.get(k)).strip()]
    if contacts:
        story.append(Paragraph(' &nbsp;|&nbsp; '.join(contacts), contact_style))

    if name or role or contacts:
        story.append(Spacer(1, 6))
        if template_id != 'minimal_clean':
            story.append(HRFlowable(width='100%', thickness=1.2, color=accent_color, spaceBefore=2, spaceAfter=6))

    # 2. Summary
    summary = sanitize_text_value(resume_data.get('summary')).strip()
    if summary:
        story.append(Paragraph('PROFESSIONAL SUMMARY', section_heading_style))
        story.append(HRFlowable(width='100%', thickness=0.5, color=colors.HexColor('#cbd5e1'), spaceBefore=1, spaceAfter=4))
        story.append(Paragraph(_esc(summary), body_style))
        story.append(Spacer(1, 6))

    sections = resume_data.get('sections') or {}

    # 3. Technical Skills
    skills = sections.get('skills') or []
    if skills:
        story.append(Paragraph('TECHNICAL SKILLS', section_heading_style))
        story.append(HRFlowable(width='100%', thickness=0.5, color=colors.HexColor('#cbd5e1'), spaceBefore=1, spaceAfter=4))
        for sk in skills:
            if isinstance(sk, dict):
                cat = _esc(sk.get('category'))
                items = _esc(sk.get('items'))
                if cat and items:
                    story.append(Paragraph(f'<b>{cat}:</b> {items}', body_style))
                elif items:
                    story.append(Paragraph(items, body_style))
                elif cat:
                    story.append(Paragraph(f'<b>{cat}</b>', body_style))
            elif isinstance(sk, str) and sk.strip():
                story.append(Paragraph(_esc(sk), body_style))
        story.append(Spacer(1, 6))

    # 4. Education
    education = sections.get('education') or []
    if education:
        story.append(Paragraph('EDUCATION', section_heading_style))
        story.append(HRFlowable(width='100%', thickness=0.5, color=colors.HexColor('#cbd5e1'), spaceBefore=1, spaceAfter=4))
        for edu in education:
            if isinstance(edu, dict):
                deg = _esc(edu.get('degree'))
                inst = _esc(edu.get('institution'))
                years = _esc(edu.get('years'))
                grade = _esc(edu.get('grade'))
                details = _esc(edu.get('details'))
                title_line = f'<b>{deg}</b>' if deg else ''
                if inst:
                    title_line = f'{title_line} &mdash; {inst}' if title_line else inst
                if title_line:
                    story.append(Paragraph(title_line, item_title_style))
                sub_line = []
                if years:
                    sub_line.append(years)
                if grade:
                    sub_line.append(f'Grade: {grade}')
                if sub_line:
                    story.append(Paragraph(' &nbsp;|&nbsp; '.join(sub_line), meta_style))
                if details:
                    story.append(Paragraph(details, body_style))
                story.append(Spacer(1, 3))
        story.append(Spacer(1, 4))

    # 5. Experience
    experience = sections.get('experience') or []
    if experience:
        story.append(Paragraph('WORK EXPERIENCE &amp; INTERNSHIPS', section_heading_style))
        story.append(HRFlowable(width='100%', thickness=0.5, color=colors.HexColor('#cbd5e1'), spaceBefore=1, spaceAfter=4))
        for exp in experience:
            if isinstance(exp, dict):
                exp_role = _esc(exp.get('role'))
                company = _esc(exp.get('company'))
                duration = _esc(exp.get('duration'))
                loc = _esc(exp.get('location'))
                head = f'<b>{exp_role}</b>' if exp_role else ''
                if company:
                    head = f'{head} &mdash; <i>{company}</i>' if head else f'<i>{company}</i>'
                if head:
                    story.append(Paragraph(head, item_title_style))
                meta_parts = [p for p in (duration, loc) if p]
                if meta_parts:
                    story.append(Paragraph(' &nbsp;|&nbsp; '.join(meta_parts), meta_style))
                for b in _iter_bullets(exp.get('bullets')):
                    story.append(Paragraph(f'&bull;&nbsp; {_esc(b)}', bullet_style))
                story.append(Spacer(1, 4))
        story.append(Spacer(1, 4))

    # 6. Projects
    projects = sections.get('projects') or []
    if projects:
        story.append(Paragraph('KEY PROJECTS', section_heading_style))
        story.append(HRFlowable(width='100%', thickness=0.5, color=colors.HexColor('#cbd5e1'), spaceBefore=1, spaceAfter=4))
        for proj in projects:
            if isinstance(proj, dict):
                pname = _esc(proj.get('name'))
                tools = _esc(proj.get('tools'))
                link = _esc(proj.get('link'))
                head = f'<b>{pname}</b>' if pname else ''
                if tools:
                    head = f'{head} | <i>{tools}</i>' if head else f'<i>{tools}</i>'
                if link:
                    head = f'{head} &mdash; {link}' if head else link
                if head:
                    story.append(Paragraph(head, item_title_style))
                for b in _iter_bullets(proj.get('bullets')):
                    story.append(Paragraph(f'&bull;&nbsp; {_esc(b)}', bullet_style))
                story.append(Spacer(1, 4))
        story.append(Spacer(1, 4))

    # 7. Certifications
    certs = sections.get('certifications') or []
    if certs:
        story.append(Paragraph('CERTIFICATIONS &amp; ACHIEVEMENTS', section_heading_style))
        story.append(HRFlowable(width='100%', thickness=0.5, color=colors.HexColor('#cbd5e1'), spaceBefore=1, spaceAfter=4))
        for c in certs:
            if isinstance(c, dict):
                cname = _esc(c.get('name'))
                issuer = _esc(c.get('issuer'))
                yr = _esc(c.get('year'))
                line = f'&bull;&nbsp; <b>{cname}</b>' if cname else '&bull;&nbsp; '
                if issuer:
                    line += f' - {issuer}'
                if yr:
                    line += f' ({yr})'
                story.append(Paragraph(line, bullet_style))
            elif isinstance(c, str) and c.strip():
                story.append(Paragraph(f'&bull;&nbsp; {_esc(c)}', bullet_style))

    if not story:
        story.append(Paragraph('No content added to this resume yet.', body_style))

    doc.build(story)
    buffer.seek(0)
    return buffer


def generate_docx_export(resume_data):
    """Generate a structured, ATS-compliant Word document (.docx) in memory."""
    doc = Document()

    for s in doc.sections:
        s.top_margin = Inches(0.6)
        s.bottom_margin = Inches(0.6)
        s.left_margin = Inches(0.6)
        s.right_margin = Inches(0.6)

    r, g, b = _hex_to_rgb(resume_data.get('accent_color'))
    accent_rgb = RGBColor(r, g, b)
    template_id = resume_data.get('template_id') or 'ats_classic'
    header_align = WD_ALIGN_PARAGRAPH.LEFT if template_id == 'modern_clean' else WD_ALIGN_PARAGRAPH.CENTER

    font_pref = (resume_data.get('font_family') or '').lower()
    font_name = 'Georgia' if 'georgia' in font_pref else 'Calibri'

    # 1. Header
    name = sanitize_text_value(resume_data.get('full_name')).strip()
    if name:
        title_p = doc.add_paragraph()
        title_p.alignment = header_align
        run_name = title_p.add_run(name.upper())
        run_name.bold = True
        run_name.font.size = Pt(18)
        run_name.font.name = font_name
        run_name.font.color.rgb = RGBColor(15, 23, 42)

    role = sanitize_text_value(resume_data.get('target_role')).strip()
    if role:
        role_p = doc.add_paragraph()
        role_p.alignment = header_align
        run_role = role_p.add_run(role)
        run_role.bold = True
        run_role.font.size = Pt(11)
        run_role.font.name = font_name
        run_role.font.color.rgb = accent_rgb

    contacts = [sanitize_text_value(resume_data.get(k)).strip() for k in ('email', 'phone', 'location', 'linkedin', 'github', 'portfolio') if sanitize_text_value(resume_data.get(k)).strip()]
    if contacts:
        contact_p = doc.add_paragraph()
        contact_p.alignment = header_align
        run_contact = contact_p.add_run(' | '.join(contacts))
        run_contact.font.size = Pt(9.5)
        run_contact.font.name = font_name
        run_contact.font.color.rgb = RGBColor(71, 85, 105)

    def add_section_header(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(8)
        h.paragraph_format.space_after = Pt(2)
        run = h.add_run(text.upper())
        run.bold = True
        run.font.size = Pt(11)
        run.font.name = font_name
        run.font.color.rgb = accent_rgb

    # 2. Summary
    summary = sanitize_text_value(resume_data.get('summary')).strip()
    if summary:
        add_section_header('Professional Summary')
        sp = doc.add_paragraph()
        s_run = sp.add_run(summary)
        s_run.font.size = Pt(10)
        s_run.font.name = font_name

    sec_data = resume_data.get('sections') or {}

    # 3. Skills
    skills = sec_data.get('skills') or []
    if skills:
        add_section_header('Technical Skills')
        for sk in skills:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(2)
            if isinstance(sk, dict):
                cat = sanitize_text_value(sk.get('category')).strip()
                items = sanitize_text_value(sk.get('items')).strip()
                if cat:
                    r1 = p.add_run(f'{cat}: ' if items else cat)
                    r1.bold = True
                    r1.font.size = Pt(10)
                    r1.font.name = font_name
                if items:
                    r2 = p.add_run(items)
                    r2.font.size = Pt(10)
                    r2.font.name = font_name
            elif isinstance(sk, str) and sk.strip():
                run = p.add_run(sk.strip())
                run.font.size = Pt(10)
                run.font.name = font_name

    # 4. Education
    education = sec_data.get('education') or []
    if education:
        add_section_header('Education')
        for edu in education:
            if isinstance(edu, dict):
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(1)
                deg = sanitize_text_value(edu.get('degree')).strip()
                inst = sanitize_text_value(edu.get('institution')).strip()
                if deg:
                    r1 = p.add_run(deg)
                    r1.bold = True
                    r1.font.size = Pt(10.5)
                    r1.font.name = font_name
                if inst:
                    r2 = p.add_run(f' — {inst}' if deg else inst)
                    r2.font.size = Pt(10)
                    r2.font.name = font_name
                years = sanitize_text_value(edu.get('years')).strip()
                grade = sanitize_text_value(edu.get('grade')).strip()
                if years or grade:
                    sub = [p_txt for p_txt in (years, f'Grade: {grade}' if grade else '') if p_txt]
                    p2 = doc.add_paragraph()
                    p2.paragraph_format.space_after = Pt(2)
                    r_sub = p2.add_run(' | '.join(sub))
                    r_sub.font.size = Pt(9)
                    r_sub.font.italic = True
                    r_sub.font.name = font_name
                details = sanitize_text_value(edu.get('details')).strip()
                if details:
                    pd = doc.add_paragraph()
                    pd.paragraph_format.space_after = Pt(3)
                    rd = pd.add_run(details)
                    rd.font.size = Pt(9.5)
                    rd.font.name = font_name

    # 5. Experience
    experience = sec_data.get('experience') or []
    if experience:
        add_section_header('Work Experience & Internships')
        for exp in experience:
            if isinstance(exp, dict):
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(1)
                exp_role = sanitize_text_value(exp.get('role')).strip()
                comp = sanitize_text_value(exp.get('company')).strip()
                if exp_role:
                    r_role = p.add_run(exp_role)
                    r_role.bold = True
                    r_role.font.size = Pt(10.5)
                    r_role.font.name = font_name
                if comp:
                    r_comp = p.add_run(f' — {comp}' if exp_role else comp)
                    r_comp.font.size = Pt(10)
                    r_comp.font.name = font_name
                meta = [m for m in (sanitize_text_value(exp.get('duration')).strip(), sanitize_text_value(exp.get('location')).strip()) if m]
                if meta:
                    pm = doc.add_paragraph()
                    pm.paragraph_format.space_after = Pt(2)
                    rm = pm.add_run(' | '.join(meta))
                    rm.font.size = Pt(9)
                    rm.font.italic = True
                    rm.font.name = font_name
                for bullet in _iter_bullets(exp.get('bullets')):
                    bp = doc.add_paragraph(style='List Bullet')
                    bp.paragraph_format.space_after = Pt(2)
                    br = bp.add_run(bullet)
                    br.font.size = Pt(9.5)
                    br.font.name = font_name

    # 6. Projects
    projects = sec_data.get('projects') or []
    if projects:
        add_section_header('Key Projects')
        for proj in projects:
            if isinstance(proj, dict):
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(2)
                pname = sanitize_text_value(proj.get('name')).strip()
                tools = sanitize_text_value(proj.get('tools')).strip()
                link = sanitize_text_value(proj.get('link')).strip()
                if pname:
                    r_pname = p.add_run(pname)
                    r_pname.bold = True
                    r_pname.font.size = Pt(10.5)
                    r_pname.font.name = font_name
                if tools:
                    r_tools = p.add_run(f' | {tools}' if pname else tools)
                    r_tools.font.italic = True
                    r_tools.font.size = Pt(9.5)
                    r_tools.font.name = font_name
                if link:
                    r_link = p.add_run(f' — {link}')
                    r_link.font.size = Pt(9)
                    r_link.font.name = font_name
                for bullet in _iter_bullets(proj.get('bullets')):
                    bp = doc.add_paragraph(style='List Bullet')
                    bp.paragraph_format.space_after = Pt(2)
                    br = bp.add_run(bullet)
                    br.font.size = Pt(9.5)
                    br.font.name = font_name

    # 7. Certifications
    certs = sec_data.get('certifications') or []
    if certs:
        add_section_header('Certifications & Achievements')
        for c in certs:
            bp = doc.add_paragraph(style='List Bullet')
            bp.paragraph_format.space_after = Pt(2)
            if isinstance(c, dict):
                cname = sanitize_text_value(c.get('name')).strip()
                issuer = sanitize_text_value(c.get('issuer')).strip()
                yr = sanitize_text_value(c.get('year')).strip()
                text = cname
                if issuer:
                    text = f'{text} - {issuer}' if text else issuer
                if yr:
                    text = f'{text} ({yr})' if text else yr
                run = bp.add_run(text)
            else:
                run = bp.add_run(sanitize_text_value(c).strip())
            run.font.size = Pt(9.5)
            run.font.name = font_name

    if not any((name, role, contacts, summary, skills, education, experience, projects, certs)):
        doc.add_paragraph('No content added to this resume yet.')

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer
