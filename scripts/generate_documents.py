import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from app import create_app
from app.models import Resume
from app.services.export_service import generate_pdf_export, generate_docx_export
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

BASE_DIR = Path(__file__).resolve().parent.parent

def export_resumes_to_folder():
    """Exports all database resumes directly into exports/ folder."""
    exports_dir = BASE_DIR / 'exports'
    exports_dir.mkdir(exist_ok=True)

    app = create_app('development')
    with app.app_context():
        resumes = Resume.query.all()
        if not resumes:
            print("No resumes found in database to export.")
            return

        for r in resumes:
            clean_title = "".join(c for c in r.title if c.isalnum() or c in (' ', '_', '-')).strip()
            clean_name = clean_title.replace(' ', '_')
            
            # PDF Export
            pdf_stream = generate_pdf_export(r.to_dict())
            pdf_path = exports_dir / f"{clean_name}_Resume.pdf"
            with open(pdf_path, 'wb') as f:
                f.write(pdf_stream.getbuffer())

            # DOCX Export
            docx_stream = generate_docx_export(r.to_dict())
            docx_path = exports_dir / f"{clean_name}_Resume.docx"
            with open(docx_path, 'wb') as f:
                f.write(docx_stream.getbuffer())

            print(f"Generated PDF:  {pdf_path}")
            print(f"Generated DOCX: {docx_path}")

def convert_college_report_to_docx():
    """Converts the college report markdown file into a formatted Word (.docx) document."""
    report_md_path = BASE_DIR / 'docs' / 'COLLEGE_PROJECT_REPORT.md'
    if not report_md_path.exists():
        print("COLLEGE_PROJECT_REPORT.md not found.")
        return

    doc = Document()
    
    # 1 inch margins
    for s in doc.sections:
        s.top_margin = Inches(1)
        s.bottom_margin = Inches(1)
        s.left_margin = Inches(1)
        s.right_margin = Inches(1)

    with open(report_md_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue

        if line.startswith('# '):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(line[2:].strip())
            run.bold = True
            run.font.size = Pt(18)
            run.font.color.rgb = RGBColor(15, 23, 42)
            p.paragraph_format.space_after = Pt(8)
            p.paragraph_format.space_before = Pt(14)
        elif line.startswith('## '):
            p = doc.add_paragraph()
            run = p.add_run(line[3:].strip())
            run.bold = True
            run.font.size = Pt(14)
            run.font.color.rgb = RGBColor(37, 99, 235)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.space_before = Pt(12)
        elif line.startswith('### '):
            p = doc.add_paragraph()
            run = p.add_run(line[4:].strip())
            run.bold = True
            run.font.size = Pt(12)
            run.font.color.rgb = RGBColor(30, 41, 59)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.space_before = Pt(8)
        elif line.startswith('* ') or line.startswith('- '):
            p = doc.add_paragraph(style='List Bullet')
            text = line[2:].strip().replace('**', '')
            run = p.add_run(text)
            run.font.size = Pt(11)
            p.paragraph_format.space_after = Pt(3)
        elif line.startswith('---'):
            p = doc.add_paragraph()
            run = p.add_run('—' * 40)
            run.font.color.rgb = RGBColor(203, 213, 225)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        else:
            p = doc.add_paragraph()
            clean_text = line.replace('**', '')
            run = p.add_run(clean_text)
            run.font.size = Pt(11)
            p.paragraph_format.space_after = Pt(4)

    output_docx = BASE_DIR / 'docs' / 'RESUMIFY_AI_COLLEGE_PROJECT_REPORT.docx'
    doc.save(output_docx)
    print(f"Generated College Report DOCX: {output_docx}")

if __name__ == '__main__':
    print("--- Exporting Resumes ---")
    export_resumes_to_folder()
    print("\n--- Converting College Report to Word DOCX ---")
    convert_college_report_to_docx()

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def convert_college_report_to_pdf():
    """Converts the college report markdown file into a printable PDF document."""
    report_md_path = BASE_DIR / 'docs' / 'COLLEGE_PROJECT_REPORT.md'
    output_pdf = BASE_DIR / 'docs' / 'RESUMIFY_AI_COLLEGE_PROJECT_REPORT.pdf'

    doc = SimpleDocTemplate(
        str(output_pdf),
        pagesize=letter,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch
    )

    styles = getSampleStyleSheet()

    h1_style = ParagraphStyle('ReportH1', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=16, leading=20, alignment=1, textColor=colors.HexColor('#0f172a'), spaceBefore=12, spaceAfter=8)
    h2_style = ParagraphStyle('ReportH2', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=13, leading=16, textColor=colors.HexColor('#1d4ed8'), spaceBefore=10, spaceAfter=6)
    h3_style = ParagraphStyle('ReportH3', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=11, leading=14, textColor=colors.HexColor('#334155'), spaceBefore=8, spaceAfter=4)
    body_style = ParagraphStyle('ReportBody', parent=styles['Normal'], fontName='Helvetica', fontSize=9.5, leading=13.5, textColor=colors.HexColor('#1e293b'), spaceAfter=4)
    bullet_style = ParagraphStyle('ReportBullet', parent=styles['Normal'], fontName='Helvetica', fontSize=9, leading=13, leftIndent=15, firstLineIndent=-10, textColor=colors.HexColor('#1e293b'), spaceAfter=2)

    story = []

    with open(report_md_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            story.append(Spacer(1, 4))
            continue

        clean_line = line.replace('&', '&amp;').replace('<br>', '')
        clean_line = clean_line.replace('**', '')

        if line.startswith('# '):
            story.append(Paragraph(clean_line[2:].strip(), h1_style))
        elif line.startswith('## '):
            story.append(Paragraph(clean_line[3:].strip(), h2_style))
        elif line.startswith('### '):
            story.append(Paragraph(clean_line[4:].strip(), h3_style))
        elif line.startswith('* ') or line.startswith('- '):
            story.append(Paragraph(f"&bull;&nbsp; {clean_line[2:].strip()}", bullet_style))
        elif line.startswith('---'):
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#cbd5e1'), spaceBefore=6, spaceAfter=6))
        elif line.startswith('|'):
            # Simple markdown table row representation
            cells = [c.strip() for c in clean_line.split('|') if c.strip()]
            if cells and not all(c.startswith('-') for c in cells):
                story.append(Paragraph(" &nbsp;|&nbsp; ".join(cells), body_style))
        else:
            story.append(Paragraph(clean_line, body_style))

    doc.build(story)
    print(f"Generated College Report PDF:  {output_pdf}")

if __name__ == '__main__':
    convert_college_report_to_pdf()
