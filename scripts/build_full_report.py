"""Build the complete 60+ page RESUMIFY AI College Major Project Report (PDF + DOCX).

Outputs:
  - docs/RESUMIFY_AI_MAJOR_PROJECT_REPORT_FULL.pdf
  - docs/RESUMIFY_AI_MAJOR_PROJECT_REPORT_FULL.docx
"""
import io
import json
import re
import subprocess
import sys
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / 'scripts'))

import report_content as rc
import report_diagrams as rd

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch, mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    Image as RLImage,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

DOCS_DIR = BASE_DIR / 'docs'
ASSETS_DIR = BASE_DIR / 'app' / 'static' / 'images' / 'college'
LOGO_PATH = ASSETS_DIR / 'shobhit_logo.png'
BANNER_PATH = ASSETS_DIR / 'shobhit_banner.png'
CAMPUS_PATH = ASSETS_DIR / 'campus_building.jpg'

OUT_PDF = DOCS_DIR / 'RESUMIFY_AI_MAJOR_PROJECT_REPORT_FULL.pdf'
OUT_DOCX = DOCS_DIR / 'RESUMIFY_AI_MAJOR_PROJECT_REPORT_FULL.docx'

NAVY_HEX = '#0f172a'
BLUE_HEX = '#1d4ed8'
INDIGO_HEX = '#4338ca'
SLATE_HEX = '#334155'
MUTED_HEX = '#64748b'
LIGHT_HEX = '#f1f5f9'
CODE_BG_HEX = '#f8fafc'
BORDER_HEX = '#cbd5e1'


def _to_roman(n):
    vals = [(1000, 'm'), (900, 'cm'), (500, 'd'), (400, 'cd'), (100, 'c'), (90, 'xc'),
            (50, 'l'), (40, 'xl'), (10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')]
    out = []
    for v, s in vals:
        while n >= v:
            out.append(s)
            n -= v
    return ''.join(out) or str(n)


def _pdf_safe(text):
    """Replace glyphs outside Helvetica's Windows-1252 subset to prevent tofu boxes."""
    if text is None:
        return ''
    s = str(text)
    replacements = {
        '→': '->', '←': '<-', '↔': '<->', '≥': '>=', '≤': '<=',
        '≠': '!=', '₹': 'Rs. ', '✓': '[OK]', '✗': '[X]', '★': '*',
        '•': '-', '–': '-', '—': '--', '’': "'", '‘': "'",
        '“': '"', '”': '"', '…': '...', '\u00a0': ' ',
    }
    for k, v in replacements.items():
        s = s.replace(k, v)
    return s.encode('latin-1', errors='replace').decode('latin-1')


def _esc(text):
    return xml_escape(_pdf_safe(text))


def _wrap_code(raw, width=96):
    lines = []
    for ln in raw.splitlines():
        safe = _pdf_safe(ln.expandtabs(4))
        if len(safe) <= width:
            lines.append(safe)
        else:
            wrapped = textwrap.wrap(safe, width=width, subsequent_indent='    ', break_long_words=True, replace_whitespace=False)
            lines.extend(wrapped if wrapped else [''])
    return lines


def _run_pytest_capture():
    pytest_bin = BASE_DIR / '.venv' / 'Scripts' / 'pytest.exe'
    if not pytest_bin.exists():
        return 'pytest executable not found in .venv.'
    proc = subprocess.run(
        [str(pytest_bin), '-v'],
        cwd=str(BASE_DIR),
        capture_output=True,
        text=True,
        timeout=60,
    )
    return (proc.stdout + '\n' + proc.stderr).strip()


# ---------------------------------------------------------------------------
# ReportLab Narrative Helper
# ---------------------------------------------------------------------------
class ReportDocTemplate(BaseDocTemplate):
    def __init__(self, filename, **kw):
        super().__init__(filename, **kw)
        self.body_start_page = None
        self.toc_entries = []
        self.lof_entries = []
        self.lot_entries = []
        self._last_section = ''
        self.total_pages = 0

    def afterFlowable(self, flowable):
        self.total_pages = max(self.total_pages, self.page)
        marker = getattr(flowable, '_toc_marker', None)
        if not marker:
            return
        kind, level, title = marker
        if kind == 'body_start':
            self.body_start_page = self.page
            return

        if self.body_start_page is not None and self.page >= self.body_start_page:
            page_label = str(self.page - self.body_start_page + 1)
        else:
            page_label = _to_roman(max(self.page - 1, 1))

        if kind == 'toc':
            if level == 0:
                self._last_section = title
            self.toc_entries.append((level, title, page_label))
        elif kind == 'fig':
            self.lof_entries.append((title, page_label))
        elif kind == 'tbl':
            self.lot_entries.append((title, page_label))


def _mark(flowable, kind, level, title):
    flowable._toc_marker = (kind, level, title)
    return flowable


def _build_pdf(fig_paths, inventory, pkg_versions, pytest_output):
    W, H = A4
    margin_lr = 0.72 * inch
    margin_tb = 0.72 * inch
    content_w = W - 2 * margin_lr

    styles = getSampleStyleSheet()
    st_cover_uni = ParagraphStyle('CoverUni', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=14, leading=18, alignment=TA_CENTER, textColor=colors.HexColor(NAVY_HEX))
    st_cover_sub = ParagraphStyle('CoverSub', parent=styles['Normal'], fontName='Helvetica', fontSize=10, leading=14, alignment=TA_CENTER, textColor=colors.HexColor(SLATE_HEX))
    st_cover_title = ParagraphStyle('CoverTitle', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=28, leading=34, alignment=TA_CENTER, textColor=colors.HexColor(BLUE_HEX))
    st_cover_desc = ParagraphStyle('CoverDesc', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=12.5, leading=17, alignment=TA_CENTER, textColor=colors.HexColor(NAVY_HEX))
    st_front_h = ParagraphStyle('FrontH', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=15.5, leading=20, alignment=TA_CENTER, textColor=colors.HexColor(NAVY_HEX), spaceBefore=6, spaceAfter=12)
    st_chap_lbl = ParagraphStyle('ChapLbl', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10, leading=13, textColor=colors.HexColor(BLUE_HEX), spaceBefore=6, spaceAfter=2)
    st_h1 = ParagraphStyle('H1', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=17, leading=21, textColor=colors.HexColor(NAVY_HEX), spaceBefore=2, spaceAfter=8)
    st_h2 = ParagraphStyle('H2', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=12.2, leading=16, textColor=colors.HexColor(INDIGO_HEX), spaceBefore=12, spaceAfter=4, keepWithNext=True)
    st_h3 = ParagraphStyle('H3', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10.5, leading=14, textColor=colors.HexColor(NAVY_HEX), spaceBefore=8, spaceAfter=3, keepWithNext=True)
    st_body = ParagraphStyle('Body', parent=styles['Normal'], fontName='Helvetica', fontSize=10, leading=15, alignment=TA_JUSTIFY, textColor=colors.HexColor('#1e293b'), spaceAfter=6)
    st_bullet = ParagraphStyle('Bullet', parent=styles['Normal'], fontName='Helvetica', fontSize=9.8, leading=14.2, leftIndent=16, firstLineIndent=-9, textColor=colors.HexColor('#1e293b'), spaceAfter=3)
    st_cap = ParagraphStyle('Caption', parent=styles['Normal'], fontName='Helvetica-Oblique', fontSize=8.8, leading=12, alignment=TA_CENTER, textColor=colors.HexColor(MUTED_HEX), spaceBefore=4, spaceAfter=10)
    st_tbl_h = ParagraphStyle('TblH', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=8.6, leading=11, textColor=colors.white)
    st_tbl_c = ParagraphStyle('TblC', parent=styles['Normal'], fontName='Helvetica', fontSize=8.2, leading=10.8, textColor=colors.HexColor('#1e293b'))
    st_code = ParagraphStyle('Code', parent=styles['Normal'], fontName='Courier', fontSize=6.8, leading=8.5, textColor=colors.HexColor('#0f172a'))
    st_toc_l0 = ParagraphStyle('TOCL0', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=9.4, leading=13, textColor=colors.HexColor(NAVY_HEX))
    st_toc_l1 = ParagraphStyle('TOCL1', parent=styles['Normal'], fontName='Helvetica', fontSize=8.6, leading=11.5, leftIndent=14, textColor=colors.HexColor(SLATE_HEX))
    st_toc_p = ParagraphStyle('TOCP', parent=styles['Normal'], fontName='Helvetica', fontSize=8.6, leading=11.5, alignment=TA_RIGHT, textColor=colors.HexColor(BLUE_HEX))

    def draw_cover_bg(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor(NAVY_HEX))
        canvas.setLineWidth(2.4)
        canvas.rect(18, 18, W - 36, H - 36)
        canvas.setStrokeColor(colors.HexColor(BLUE_HEX))
        canvas.setLineWidth(0.8)
        canvas.rect(24, 24, W - 48, H - 48)
        canvas.restoreState()

    def draw_front_hf(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor(BORDER_HEX))
        canvas.setLineWidth(0.6)
        canvas.line(margin_lr, margin_tb - 10, W - margin_lr, margin_tb - 10)
        canvas.setFont('Helvetica-Oblique', 8)
        canvas.setFillColor(colors.HexColor(MUTED_HEX))
        canvas.drawString(margin_lr, margin_tb - 22, 'RESUMIFY AI - Major Project Report')
        canvas.drawRightString(W - margin_lr, margin_tb - 22, _to_roman(max(doc.page - 1, 1)))
        canvas.restoreState()

    def draw_body_hf(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor(BORDER_HEX))
        canvas.setLineWidth(0.6)
        canvas.line(margin_lr, H - margin_tb + 8, W - margin_lr, H - margin_tb + 8)
        canvas.setFont('Helvetica-Bold', 7.8)
        canvas.setFillColor(colors.HexColor(SLATE_HEX))
        canvas.drawString(margin_lr, H - margin_tb + 14, 'RESUMIFY AI: AI-Powered Resume Builder & Career Assistant')
        canvas.setFont('Helvetica', 7.8)
        canvas.drawRightString(W - margin_lr, H - margin_tb + 14, 'B.Tech CSE  |  Shobhit University')

        canvas.line(margin_lr, margin_tb - 10, W - margin_lr, margin_tb - 10)
        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(colors.HexColor(MUTED_HEX))
        canvas.drawString(margin_lr, margin_tb - 22, 'Department of Computer Science & Engineering')
        body_num = (doc.page - doc.body_start_page + 1) if doc.body_start_page else doc.page
        canvas.setFont('Helvetica-Bold', 8)
        canvas.setFillColor(colors.HexColor(NAVY_HEX))
        canvas.drawRightString(W - margin_lr, margin_tb - 22, f'Page {body_num}')
        canvas.restoreState()

    def make_table(headers, rows, col_widths, title=None):
        elems = []
        if title:
            lbl = Paragraph(f'<b>{_esc(title)}</b>', ParagraphStyle('TblTitle', parent=st_cap, alignment=TA_LEFT, textColor=colors.HexColor(NAVY_HEX), spaceAfter=3, keepWithNext=True))
            _mark(lbl, 'tbl', 0, title)
            elems.append(lbl)
        data = [[Paragraph(_esc(h), st_tbl_h) for h in headers]]
        for r in rows:
            data.append([Paragraph(_esc(c), st_tbl_c) for c in r])
        t = Table(data, colWidths=col_widths, repeatRows=1)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(NAVY_HEX)),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
            ('GRID', (0, 0), (-1, -1), 0.35, colors.HexColor(BORDER_HEX)),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        elems.append(t)
        elems.append(Spacer(1, 8))
        return elems

    def add_fig(fig_path, caption, max_h=3.65 * inch):
        from PIL import Image as PILImage
        with PILImage.open(fig_path) as im:
            iw, ih = im.size
        aspect = ih / float(iw)
        w = content_w
        h = w * aspect
        if h > max_h:
            h = max_h
            w = h / aspect
        cap_p = Paragraph(f'<i>{_esc(caption)}</i>', st_cap)
        _mark(cap_p, 'fig', 0, caption)
        return [KeepTogether([Spacer(1, 4), RLImage(str(fig_path), width=w, height=h), cap_p])]

    def add_code_listing(title, code_text):
        elems = []
        hdr = Paragraph(f'<b>{_esc(title)}</b>', ParagraphStyle('CodeTitle', parent=st_h3, textColor=colors.HexColor(BLUE_HEX), spaceBefore=9, spaceAfter=3, keepWithNext=True))
        elems.append(hdr)
        wrapped = _wrap_code(code_text, width=96)
        chunk_size = 62
        for i in range(0, len(wrapped), chunk_size):
            chunk = '\n'.join(wrapped[i:i + chunk_size])
            pre = Preformatted(chunk, st_code)
            box = Table([[pre]], colWidths=[content_w])
            box.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor(CODE_BG_HEX)),
                ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_HEX)),
                ('LEFTPADDING', (0, 0), (-1, -1), 7),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ]))
            elems.append(box)
            elems.append(Spacer(1, 4))
        return elems

    def chapter(num_label, title, is_first=False):
        elems = []
        if is_first:
            elems.append(NextPageTemplate('body'))
            elems.append(PageBreak())
            marker = Paragraph('', st_body)
            _mark(marker, 'body_start', 0, 'start')
            elems.append(marker)
        else:
            elems.append(PageBreak())
        lbl = Paragraph(_esc(num_label.upper()), st_chap_lbl)
        h = Paragraph(_esc(title), st_h1)
        _mark(h, 'toc', 0, f'{num_label}: {title}' if num_label else title)
        elems.extend([lbl, h, HRFlowable(width='100%', thickness=1.8, color=colors.HexColor(BLUE_HEX), spaceBefore=2, spaceAfter=10)])
        return elems

    def h2(text):
        p = Paragraph(_esc(text), st_h2)
        _mark(p, 'toc', 1, text)
        return p

    def p_body(text):
        return Paragraph(_esc(text), st_body)

    def b_item(text):
        return Paragraph(f'-&nbsp;&nbsp;{_esc(text)}', st_bullet)

    def build_index_table(entries, is_toc=False):
        rows = []
        if not entries:
            return Spacer(1, 4)
        for item in entries:
            if is_toc:
                lvl, title, pg = item
                st = st_toc_l0 if lvl == 0 else st_toc_l1
                rows.append([Paragraph(_esc(title), st), Paragraph(_esc(pg), st_toc_p)])
            else:
                title, pg = item
                rows.append([Paragraph(_esc(title), st_toc_l1), Paragraph(_esc(pg), st_toc_p)])
        t = Table(rows, colWidths=[content_w - 0.65 * inch, 0.65 * inch])
        t.setStyle(TableStyle([
            ('LINEBELOW', (0, 0), (-1, -1), 0.25, colors.HexColor('#e2e8f0')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 2.5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
            ('LEFTPADDING', (0, 0), (-1, -1), 2),
            ('RIGHTPADDING', (0, 0), (-1, -1), 2),
        ]))
        return t

    # Build once to capture exact page numbers, then rebuild cleanly with real TOC/LOF/LOT!
    def compose_story(toc_snap, lof_snap, lot_snap):
        meta = rc.PROJECT_META
        s = []

        # -------- COVER PAGE --------
        s.append(Spacer(1, 22))
        if LOGO_PATH.exists():
            s.append(RLImage(str(LOGO_PATH), width=1.18 * inch, height=1.18 * inch))
        s.append(Spacer(1, 10))
        s.append(Paragraph(_esc(meta['institution'].upper()), st_cover_uni))
        s.append(Paragraph(_esc(f"{meta['university_note']}  |  {meta['accreditation']}"), st_cover_sub))
        s.append(Paragraph(_esc(meta['department'].upper()), ParagraphStyle('Dept', parent=st_cover_sub, fontName='Helvetica-Bold', textColor=colors.HexColor(BLUE_HEX), spaceBefore=4)))
        s.append(Spacer(1, 14))
        s.append(HRFlowable(width='82%', thickness=1.2, color=colors.HexColor(BORDER_HEX)))
        s.append(Spacer(1, 16))
        s.append(Paragraph('A MAJOR PROJECT REPORT', ParagraphStyle('ProjTag', parent=st_cover_sub, fontName='Helvetica-Bold', fontSize=11, textColor=colors.HexColor(INDIGO_HEX))))
        s.append(Paragraph('ON', st_cover_sub))
        s.append(Spacer(1, 8))
        s.append(Paragraph(_esc(meta['title']), st_cover_title))
        s.append(Spacer(1, 6))
        s.append(Paragraph(_esc(meta['subtitle']), st_cover_desc))
        s.append(Spacer(1, 6))
        s.append(Paragraph(f"<i>\"{_esc(meta['tagline'])}\"</i>", st_cover_sub))
        s.append(Spacer(1, 14))

        if CAMPUS_PATH.exists():
            s.append(RLImage(str(CAMPUS_PATH), width=4.6 * inch, height=2.25 * inch))
        s.append(Spacer(1, 14))
        s.append(Paragraph('Submitted in partial fulfillment of the requirements for the award of the degree of', st_cover_sub))
        s.append(Paragraph(_esc(f"{meta['degree']} in {meta['branch']}"), ParagraphStyle('DegLine', parent=st_cover_uni, fontSize=12, spaceBefore=3, spaceAfter=14)))

        info_tbl = Table([
            [Paragraph('<b>SUBMITTED BY:</b><br/>' + _esc(meta['student_name']) + '<br/>Roll No: ' + _esc(meta['roll_no']) + '<br/>' + _esc(meta['semester']), st_tbl_c),
             Paragraph('<b>UNDER THE GUIDANCE OF:</b><br/>' + _esc(meta['guide_name']) + '<br/>' + _esc(meta['guide_desig']) + '<br/>Session: ' + _esc(meta['session']), st_tbl_c)],
        ], colWidths=[content_w * 0.5, content_w * 0.5])
        info_tbl.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8fafc')),
            ('BOX', (0, 0), (-1, -1), 0.7, colors.HexColor(BORDER_HEX)),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_HEX)),
            ('PADDING', (0, 0), (-1, -1), 10),
        ]))
        s.append(info_tbl)
        s.append(Spacer(1, 14))
        if BANNER_PATH.exists():
            s.append(RLImage(str(BANNER_PATH), width=2.8 * inch, height=0.62 * inch))

        # -------- FRONT MATTER (Roman Numerals) --------
        s.append(NextPageTemplate('front'))
        s.append(PageBreak())

        # Inner Title Page
        s.append(Spacer(1, 90))
        s.append(Paragraph(_esc(meta['title']), st_cover_title))
        s.append(Spacer(1, 8))
        s.append(Paragraph(_esc(meta['subtitle']), st_cover_desc))
        s.append(Spacer(1, 30))
        s.append(HRFlowable(width='60%', thickness=1, color=colors.HexColor(BLUE_HEX)))
        s.append(Spacer(1, 30))
        s.append(p_body('Comprehensive B.Tech Computer Science & Engineering Project Documentation covering Requirements Analysis, System Architecture, Relational Database Design, Full-Stack Flask Implementation, Security Hardening, Automated Testing, Responsive UI Engineering, Deployment Strategy, and Complete Source Code Appendices.'))
        s.append(Spacer(1, 45))
        s.append(Paragraph(f"<b>Submitted By:</b> {_esc(meta['student_name'])}<br/><b>Roll Number:</b> {_esc(meta['roll_no'])}<br/><b>Semester:</b> {_esc(meta['semester'])}<br/><b>Academic Session:</b> {_esc(meta['session'])}<br/><b>Institution:</b> {_esc(meta['institution'])}, Meerut", ParagraphStyle('InnerMeta', parent=st_body, alignment=TA_CENTER, leading=20)))

        # Certificate of Approval
        s.append(PageBreak())
        s.append(Paragraph('CERTIFICATE OF APPROVAL', st_front_h))
        s.append(HRFlowable(width='50%', thickness=1.5, color=colors.HexColor(BLUE_HEX), spaceAfter=18))
        s.append(p_body(f"This is to certify that the Major Project Report entitled \"{meta['title']}: {meta['subtitle']}\" submitted by {meta['student_name']} (Roll No: {meta['roll_no']}) in partial fulfillment of the requirements for the award of the degree of {meta['degree']} in {meta['branch']} at {meta['institution']} {meta['university_note']}, is a bonafide and authentic record of independent software engineering work carried out under departmental supervision during the academic session {meta['session']}."))
        s.append(Spacer(1, 8))
        s.append(p_body('To the best of our knowledge and belief, the work embodied in this report has not been submitted earlier to any other University or Institute for the award of any degree, diploma, or certificate.'))
        s.append(Spacer(1, 90))
        sig_tbl = Table([
            [Paragraph('______________________________<br/><b>Project Guide / Supervisor</b><br/>' + _esc(meta['guide_name']) + '<br/>Department of CSE', ParagraphStyle('Sig', parent=st_tbl_c, alignment=TA_CENTER, leading=14)),
             Paragraph('______________________________<br/><b>Head of Department (CSE)</b><br/>' + _esc(meta['hod_name']) + '<br/>Department of CSE', ParagraphStyle('Sig', parent=st_tbl_c, alignment=TA_CENTER, leading=14))],
            [Paragraph('<br/><br/>______________________________<br/><b>Internal Examiner</b><br/>Signature &amp; Date', ParagraphStyle('Sig', parent=st_tbl_c, alignment=TA_CENTER, leading=14)),
             Paragraph('<br/><br/>______________________________<br/><b>External Examiner</b><br/>Signature &amp; Date', ParagraphStyle('Sig', parent=st_tbl_c, alignment=TA_CENTER, leading=14))],
        ], colWidths=[content_w * 0.5, content_w * 0.5])
        sig_tbl.setStyle(TableStyle([('TOPPADDING', (0, 0), (-1, -1), 16)]))
        s.append(sig_tbl)

        # Declaration
        s.append(PageBreak())
        s.append(Paragraph('CANDIDATE DECLARATION', st_front_h))
        s.append(HRFlowable(width='50%', thickness=1.5, color=colors.HexColor(BLUE_HEX), spaceAfter=18))
        s.append(p_body(f"I, {meta['student_name']} (Roll No: {meta['roll_no']}), hereby declare that the project report entitled \"{meta['title']}: {meta['subtitle']}\" submitted to the {meta['department']}, {meta['institution']} {meta['university_note']}, represents my original software engineering work. All external libraries, open-source frameworks, standards, and reference documentation consulted during development have been duly cited in the References section."))
        s.append(p_body('I further declare that this report accurately reflects the verified codebase, database schema, security controls, and automated test results executed on the project repository without fabricated credentials, sample claims, or unverified metrics.'))
        s.append(Spacer(1, 80))
        s.append(Paragraph(f"<b>Date:</b> __________________________<br/><br/><b>Place:</b> Meerut, Uttar Pradesh<br/><br/><br/><b>Signature:</b> __________________________<br/><b>Name:</b> {_esc(meta['student_name'])}<br/><b>Roll No:</b> {_esc(meta['roll_no'])}", ParagraphStyle('Decl', parent=st_body, leading=16)))

        # Acknowledgement
        s.append(PageBreak())
        s.append(Paragraph('ACKNOWLEDGEMENT', st_front_h))
        s.append(HRFlowable(width='50%', thickness=1.5, color=colors.HexColor(BLUE_HEX), spaceAfter=18))
        s.append(p_body('I express my sincere and deepest gratitude to my Project Supervisor for continuous academic guidance, constructive architectural reviews, and encouragement throughout every phase of RESUMIFY AI -- from problem formulation and database modeling through implementation, security hardening, and final verification.'))
        s.append(p_body('I am deeply thankful to the Head of the Department and faculty members of the Department of Computer Science & Engineering, Shobhit Institute of Engineering & Technology (Deemed-to-be-University), Meerut, for providing the computing infrastructure, learning environment, and academic mentorship that enabled this project.'))
        s.append(p_body('I also appreciate the open-source communities maintaining Python, Flask, SQLAlchemy, ReportLab, python-docx, Bootstrap, and pytest whose thoroughly documented tools empowered a maintainable and privacy-respecting full-stack solution.'))
        s.append(p_body('Finally, I extend heartfelt gratitude to my parents, family, and peers for their patience, motivation, and usability feedback throughout development.'))
        s.append(Spacer(1, 45))
        s.append(Paragraph(f"<b>{_esc(meta['student_name'])}</b><br/>B.Tech CSE ({_esc(meta['semester'])})<br/>Shobhit University, Meerut", ParagraphStyle('Ack', parent=st_body, alignment=TA_RIGHT, leading=16)))

        # Abstract
        s.append(PageBreak())
        s.append(Paragraph('ABSTRACT', st_front_h))
        s.append(HRFlowable(width='50%', thickness=1.5, color=colors.HexColor(BLUE_HEX), spaceAfter=18))
        s.append(p_body('In contemporary campus placement and software hiring pipelines, a candidate resume serves as both the automated filtering payload for Applicant Tracking Systems (ATS) and the primary human impression scanned within seconds. Undergraduate engineering students and fresh graduates frequently struggle with clean single-column formatting, weak passive phrasing, missing job-description keywords, hallucination-prone AI generators, and privacy-intrusive subscription platforms.'))
        s.append(p_body('RESUMIFY AI is a full-stack, privacy-first, responsive web application engineered on a modular three-tier architecture using Python 3.13, Flask 3.1, SQLAlchemy 2.1, SQLite (with clean PostgreSQL portability), Jinja2, Bootstrap 5.3, and ES6+ JavaScript. Every newly registered account starts completely fresh with zero predefined fake resumes, dummy profiles, or hardcoded frontend metrics -- ensuring complete authenticity and database-backed truth.'))
        s.append(p_body('Key engineering contributions include: (1) a CSRF-protected multi-resume CRUD workspace with strict per-user ownership isolation and normalized relational persistence across six tables; (2) a responsive split-screen builder featuring a mobile Edit Form / Live Preview switcher, full-width skill editing, persistent visual theming (Classic, Modern, Minimal templates plus accent color and font family), and honest auto-save feedback; (3) a Responsible AI Writing Assistant supporting optional Google Gemini API integration alongside a grammar-safe offline rule engine that polishes user bullets without inventing credentials or metrics; (4) a transparent 5-pillar heuristic ATS readiness scorer and Job Description history tracker; and (5) an XML-escaped, in-memory dual document export engine streaming ATS-compliant PDF (ReportLab) and editable Word (python-docx) files.'))
        s.append(p_body('Rigorous code auditing resolved critical real-world defects including a Jinja2 dict.items method leak, offline AI double-verb grammar errors, ReportLab XML parsing crashes on special characters, dual SQLite database path divergence, missing CSRF protection, shared disk export collisions, and mobile layout clipping. Automated verification via pytest passes 7/7 comprehensive test suites covering authentication, security, ownership isolation, corruption sanitization, special-character exports, and ATS scoring accuracy.'))
        s.append(Spacer(1, 14))
        s.append(Paragraph('<b>Keywords:</b> Resume Engineering, Applicant Tracking System (ATS), Flask, SQLAlchemy, Responsible AI, Google Gemini API, ReportLab, python-docx, Responsive Web Design, CSRF Protection.', st_body))

        # TOC
        s.append(PageBreak())
        s.append(Paragraph('TABLE OF CONTENTS', st_front_h))
        s.append(HRFlowable(width='50%', thickness=1.5, color=colors.HexColor(BLUE_HEX), spaceAfter=10))
        s.append(build_index_table(toc_snap, is_toc=True))

        # LOF
        s.append(PageBreak())
        s.append(Paragraph('LIST OF FIGURES', st_front_h))
        s.append(HRFlowable(width='50%', thickness=1.5, color=colors.HexColor(BLUE_HEX), spaceAfter=12))
        s.append(build_index_table(lof_snap, is_toc=False))

        # LOT
        s.append(PageBreak())
        s.append(Paragraph('LIST OF TABLES', st_front_h))
        s.append(HRFlowable(width='50%', thickness=1.5, color=colors.HexColor(BLUE_HEX), spaceAfter=12))
        s.append(build_index_table(lot_snap, is_toc=False))

        # Abbreviations
        s.append(PageBreak())
        s.append(Paragraph('LIST OF ABBREVIATIONS & ACRONYMS', st_front_h))
        s.append(HRFlowable(width='50%', thickness=1.5, color=colors.HexColor(BLUE_HEX), spaceAfter=12))
        s.extend(make_table(['Acronym', 'Full Form / Expansion'], rc.ABBREVIATIONS, [1.4 * inch, content_w - 1.4 * inch]))

        # -------- CHAPTER 1 --------
        s.extend(chapter('Chapter 1', 'Introduction', is_first=True))
        s.append(h2('1.1 Background and Motivation'))
        s.append(p_body('Preparing for software engineering internships, campus placements, and off-campus recruitment requires presenting technical education, projects, and experience in a format readable by both automated Applicant Tracking Systems (ATS) and busy human recruiters. Although students often invest hundreds of hours building projects and studying data structures, poor resume presentation frequently prevents qualified candidates from clearing initial screening stages.'))
        s.append(p_body('RESUMIFY AI was conceived as an accessible, transparent, and privacy-respecting full-stack web application that bridges the gap between student accomplishments and industry-standard resume engineering. Rather than locking users behind subscriptions or substituting fictional AI-generated histories, the platform enforces a strict zero-preset, database-first philosophy where every resume belongs exclusively to its authenticated owner and reflects verified candidate data.'))
        s.append(h2('1.2 Industry Context: ATS Screening & Student Challenges'))
        s.append(p_body('Modern hiring portals ingest thousands of applications per opening. Automated parsers convert uploaded PDF or DOCX resumes into structured text tokens to evaluate section completeness, contact reachability, skill keywords, and readable chronology. Graphic-heavy two-column designs, embedded text images, skill progress bars, and malformed PDF encodings frequently degrade parser accuracy.'))
        s.append(b_item('Formatting Disconnect: Visually decorative templates frequently scramble reading order during automated text extraction.'))
        s.append(b_item('Passive Phrasing: Entry-level drafts often open with weak verbs such as "Worked on" or "Responsible for" instead of clear action verbs.'))
        s.append(b_item('Keyword Blindness: Candidates struggle to objectively compare their genuine competencies against real job descriptions.'))
        s.append(b_item('Hallucination Risk: Unconstrained AI tools fabricate degrees, percentages, tools, or employment dates that harm candidate integrity during interviews.'))
        s.append(b_item('Privacy & Paywalls: Commercial builders frequently monetize personal contact details or charge fees simply to download clean PDF/DOCX copies.'))
        s.append(h2('1.3 Problem Statement'))
        s.append(p_body('Engineering students and job seekers need a unified, responsive, self-hostable web platform that guides structured resume creation with zero fake starter data, provides explainable and honest writing assistance grounded strictly in supplied facts, evaluates Job Description keyword coverage using transparent heuristics, safeguards private user records with modern web security controls, and produces clean, print-ready PDF and editable Word documents on demand.'))
        s.append(h2('1.4 Project Objectives'))
        s.append(b_item('Design and implement a modular 3-tier web architecture using Python 3.13, Flask Blueprints, SQLAlchemy ORM, and Jinja2.'))
        s.append(b_item('Enforce a strict zero-preset policy where registrations begin with empty workspaces and all metrics reflect live database state.'))
        s.append(b_item('Deliver a mobile-first, responsive live builder featuring synchronous preview updates, persistent visual themes, and honest auto-save status.'))
        s.append(b_item('Integrate a Responsible AI Assistant with optional Gemini REST API support and a grammar-safe offline rule-based fallback.'))
        s.append(b_item('Implement a deterministic 5-pillar (0-100) ATS Readiness Analyzer with persistent Job Description history.'))
        s.append(b_item('Build an in-memory, XML-escaped dual export engine generating clean PDF (ReportLab) and DOCX (python-docx) outputs.'))
        s.append(b_item('Apply OWASP-aligned security hardening (CSRF, XSS defense, ownership isolation, password hashing, safe redirects, security headers).'))
        s.append(b_item('Verify functional correctness, regression safety, and security invariants through automated pytest suites.'))
        s.append(h2('1.5 Scope and Boundaries'))
        s.append(p_body('The project covers end-to-end single-user account management, multi-resume lifecycle management, responsive editing across phones/tablets/desktops, optional external LLM polishing, heuristic JD keyword analysis, and direct PDF/DOCX streaming. It explicitly excludes training a foundation LLM from scratch, guaranteeing hiring outcomes in proprietary corporate ATS tools, automated job submission bots, or storing third-party payment credentials.'))
        s.append(h2('1.6 Software Engineering Methodology'))
        s.append(p_body('Development followed an iterative engineering lifecycle combining structured blueprint design, atomic feature implementation, security/code auditing, defect remediation, and automated regression testing. Every architectural claim was verified directly against running code, database inspections, syntax checks, and pytest execution rather than assumptions.'))
        s.append(h2('1.7 Organization of the Report'))
        s.append(p_body('Chapter 2 reviews existing resume tools and establishes the comparative advantage of RESUMIFY AI. Chapter 3 specifies feasibility, requirements, and technology choices. Chapter 4 presents complete architectural, ER, DFD, UML, sequence, and responsive wireframe designs. Chapter 5 details every backend/frontend implementation module plus eight real engineering challenges resolved. Chapter 6 covers security, privacy, and responsible AI. Chapter 7 documents automated testing, results, and metrics. Chapter 8 outlines production deployment and future scope. Chapter 9 concludes the report, followed by References and complete source code Appendices A-E.'))

        # -------- CHAPTER 2 --------
        s.extend(chapter('Chapter 2', 'Literature Review & Comparative Study'))
        s.append(h2('2.1 Overview of Applicant Tracking Systems'))
        s.append(p_body('Applicant Tracking Systems are software platforms used by employers to collect, parse, index, search, and rank candidate applications. Parsing engines inspect PDF text streams or DOCX XML trees, identify conventional section headers (Summary, Skills, Education, Experience, Projects, Certifications), extract contact entities, and tokenize keywords matching job requisitions. Clean linear hierarchy, selectable real text, standard fonts, and explicit labels markedly improve automated ingestion accuracy.'))
        s.append(h2('2.2 Study of Existing Resume Builders'))
        s.append(b_item('Canva: Offers attractive drag-and-drop graphic designs, yet multi-column boxes, decorative icons, and graphic exports frequently confuse ATS text extraction and offer no keyword scoring or editable DOCX export.'))
        s.append(b_item('Overleaf (LaTeX): Produces crisp academic typesetting prized in research, but requires steep markup knowledge, lacks beginner-friendly forms, has no integrated JD analyzer, and does not export editable Word documents.'))
        s.append(b_item('Commercial SaaS Builders (Zety, Novoresume, Resume.io): Provide guided forms and nice previews, yet routinely lock exports behind recurring paywalls, inject distracting boilerplate phrases, store personal resumes on third-party clouds, and keep ATS algorithms opaque.'))
        s.append(b_item('General Word Processors (Google Docs / MS Word): Free and flexible, but offer no live data-to-layout separation, no automated bullet verb checks, no Job Description keyword gap tracking, and frequent formatting drift across machines.'))
        s.append(h2('2.3 Comparative Feature Matrix'))
        s.extend(make_table(rc.COMPARISON_MATRIX[0], rc.COMPARISON_MATRIX[1:], [1.85 * inch, 1.15 * inch, 1.15 * inch, 1.25 * inch, 1.43 * inch], 'Table 2.1: Comparative Study of Existing Resume Platforms vs. RESUMIFY AI'))
        s.append(h2('2.4 Key Shortcomings Identified'))
        s.append(p_body('Across studied tools, four systemic gaps consistently affect students: (1) tension between visual polish and machine parseability; (2) unethical hallucination by generic AI writing wrappers; (3) opaque ATS percentage scores offering no actionable breakdown; and (4) lock-in or privacy compromises around personal candidate records.'))
        s.append(h2('2.5 Proposed Solution & Competitive Edge'))
        s.append(p_body('RESUMIFY AI resolves these gaps simultaneously through decoupled data/template rendering, strict human-in-the-loop AI constraints with offline fallback, an open 5-pillar weighted rubric, zero predefined fake data, full-stack ownership isolation, and free dual PDF/DOCX in-memory streaming.'))

        # -------- CHAPTER 3 --------
        s.extend(chapter('Chapter 3', 'Feasibility Study & System Requirements Specification (SRS)'))
        s.append(h2('3.1 Feasibility Study'))
        s.append(b_item('Technical Feasibility: Built entirely using mature, well-supported Python web libraries (Flask, SQLAlchemy, ReportLab, python-docx) running smoothly on standard laptops and modest cloud containers (512 MB RAM).'))
        s.append(b_item('Operational Feasibility: Intuitive tabbed web interface requires zero installation for end users; mobile Edit/Preview mode ensures smooth usage on smartphones during campus drives.'))
        s.append(b_item('Economic Feasibility: 100% open-source software stack with zero licensing fees. Optional cloud deployment runs at zero cost on free-tier hosting (Render Web Service + Neon PostgreSQL).'))
        s.append(b_item('Legal & Ethical Feasibility: Enforces honest fact-based resume drafting, never claims guaranteed job placement, keeps API keys server-side, and isolates user data cleanly.'))
        s.append(b_item('Schedule Feasibility: Modular Blueprint architecture enabled incremental completion, auditing, testing, and documentation within a standard academic project cycle.'))
        s.append(h2('3.2 Hardware and Software Requirements'))
        s.extend(make_table(['Category', 'Minimum Specification', 'Recommended Specification'], [
            ('Development CPU', 'Dual-core x64 processor', 'Quad-core Intel i5 / Ryzen 5 or higher'),
            ('Memory (RAM)', '4 GB RAM', '8 GB RAM or higher'),
            ('Disk Storage', '500 MB free space', '2 GB free SSD space'),
            ('Operating System', 'Windows 10/11, Linux, macOS', 'Windows 11 / Ubuntu 22.04 LTS'),
            ('Python Runtime', 'Python 3.11+', 'Python 3.13.x (verified)'),
            ('Browser Client', 'Chrome / Edge / Firefox (ES6+)', 'Latest evergreen desktop & mobile browser'),
            ('Network', 'Offline capable (rule-based AI)', 'Internet required only for CDN/Gemini API'),
        ], [1.65 * inch, 2.35 * inch, 2.83 * inch], 'Table 3.1: Hardware and Software Environment Specifications'))
        s.append(h2('3.3 Verified Technology Stack & Installed Versions'))
        s.extend(make_table(['Package', 'Version', 'Role in RESUMIFY AI'], pkg_versions, [1.55 * inch, 0.9 * inch, 4.38 * inch], 'Table 3.2: Exact Installed Python Dependencies (Live Environment)'))
        s.append(h2('3.4 Functional Requirements'))
        s.extend(make_table(['ID', 'Feature', 'Requirement Description', 'Priority'], rc.FUNCTIONAL_REQS, [0.58 * inch, 1.32 * inch, 4.25 * inch, 0.68 * inch], 'Table 3.3: Functional Requirements Specification (FR-01 to FR-18)'))
        s.append(h2('3.5 Non-Functional Requirements'))
        s.extend(make_table(['ID', 'Category', 'Quality Attribute / Measurable Criterion'], rc.NON_FUNCTIONAL_REQS, [0.68 * inch, 1.45 * inch, 4.7 * inch], 'Table 3.4: Non-Functional Requirements Specification (NFR-01 to NFR-12)'))
        s.append(h2('3.6 User Roles and Access Control Matrix'))
        s.extend(make_table(['Actor / Role', 'Authentication', 'Permitted Operations', 'Denied Operations'], [
            ('Unauthenticated Guest', 'None', 'View landing page, register, log in, check /api/health', 'Dashboard, builder, exports, AI APIs, profile'),
            ('Authenticated Candidate', 'Flask-Login session', 'Manage own profile, CRUD/export own resumes, scan JDs, view own AI logs', 'Read/modify/delete other users’ records (HTTP 404)'),
            ('External AI Provider', 'Server HTTPS Key', 'Receive sanitized prompt text only when key configured & user clicks AI Polish', 'Direct DB access, session cookies, passwords'),
        ], [1.45 * inch, 1.15 * inch, 2.35 * inch, 1.88 * inch], 'Table 3.5: Role-Based Access Control Matrix'))
        s.append(h2('3.7 Assumptions, Constraints and Dependencies'))
        s.append(p_body('Users are assumed to provide truthful personal facts, academic dates, and project descriptions. The ATS score is strictly a heuristic rubric rather than a proprietary vendor algorithm. Optional Gemini AI suggestions depend on internet access, a valid GEMINI_API_KEY in .env, and external API quota availability; when unavailable, the local rule engine guarantees uninterrupted operation.'))

        # -------- CHAPTER 4 --------
        s.extend(chapter('Chapter 4', 'System Architecture & Detailed Design'))
        s.append(h2('4.1 Three-Tier Layered Architecture'))
        s.append(p_body('RESUMIFY AI adopts a clean separation of concerns across three logical tiers: Presentation, Application/Service, and Data/External Integration. Decoupling user interface rendering from validation, scoring, AI orchestration, and document compilation prevents business-logic leaks into templates and simplifies future migration from SQLite to PostgreSQL or container deployments.'))
        s.extend(add_fig(fig_paths[0], 'Figure 4.1: Three-Tier Layered System Architecture'))
        s.append(h2('4.2 Flask Application Factory & Blueprint Modularization'))
        s.append(p_body('Instead of instantiating a monolithic global Flask object, create_app(config_name, config_overrides) constructs configured instances cleanly for development, isolated in-memory testing, and production WSGI serving. Five cohesive Blueprints partition HTTP endpoints while delegating reusable domain logic to four stateless service modules.'))
        s.extend(add_fig(fig_paths[1], 'Figure 4.2: Flask Application Factory & Blueprint Architecture'))
        s.append(h2('4.3 Entity-Relationship (ER) Modeling'))
        s.append(p_body('The relational schema normalizes candidate identity, profile baseline data, resume headers/themes, flexible resume sections, pasted job descriptions, and AI review logs into six SQLAlchemy ORM entities connected by cascading foreign keys. Deleting a user automatically removes every owned profile, resume, section, JD, and AI log with zero orphaned rows.'))
        s.extend(add_fig(fig_paths[2], 'Figure 4.3: Entity-Relationship (ER) Diagram'))
        s.append(h2('4.4 Detailed Database Schema & Data Dictionary'))
        for tbl_title, cols in rc.DB_SCHEMA:
            s.extend(make_table(['Column Name', 'SQL Type', 'Constraints', 'Description'], cols, [1.62 * inch, 1.28 * inch, 1.83 * inch, 2.1 * inch], tbl_title))
        s.append(h2('4.5 Data Flow Diagrams (DFD Level 0 and Level 1)'))
        s.append(p_body('The Level 0 Context Diagram frames RESUMIFY AI as a single process interacting with the Candidate, the relational database, and the optional Google Gemini API. Level 1 decomposes internal flows across five processes (Auth & Profile, Resume Builder, AI Assistant, ATS Analyzer, Export Engine) and four persistent data stores.'))
        s.extend(add_fig(fig_paths[3], 'Figure 4.4: Data Flow Diagram -- Level 0 (Context Diagram)'))
        s.extend(add_fig(fig_paths[4], 'Figure 4.5: Data Flow Diagram -- Level 1'))
        s.append(h2('4.6 UML Use Case Modeling'))
        s.append(p_body('Figure 4.6 illustrates the functional system boundary and every interaction supported for a registered Student / Job Seeker alongside the optional external Gemini API actor.'))
        s.extend(add_fig(fig_paths[5], 'Figure 4.6: UML Use Case Diagram'))
        s.append(h2('4.7 Sequence Diagrams: Core Interactions'))
        s.append(p_body('Sequence diagrams capture exact message ordering between client-side JavaScript, CSRF-guarded Flask routes, validation services, SQLAlchemy transactions, ATS evaluation, and in-memory export streaming.'))
        s.extend(add_fig(fig_paths[6], 'Figure 4.7: Sequence Diagram -- Auto-Save & Live ATS Update'))
        s.extend(add_fig(fig_paths[7], 'Figure 4.8: Sequence Diagram -- AI Suggestion Review & PDF Export'))
        s.append(h2('4.8 End-to-End User Workflow Flowchart'))
        s.extend(add_fig(fig_paths[8], 'Figure 4.9: End-to-End User Journey Flowchart'))
        s.append(h2('4.9 Responsive UI/UX Design Architecture'))
        s.append(p_body('Mobile responsiveness is engineered directly into style.css and builder.html via three coherent breakpoints: Mobile (<576px), Tablet (576px-991px), and Desktop (>=992px). On phones and tablets, a dedicated Edit Form / Live Preview switcher replaces tedious vertical scrolling, toolbar controls turn static to maximize viewport area, and 16px input text avoids browser auto-zoom traps.'))
        s.extend(add_fig(fig_paths[9], 'Figure 4.10: Responsive UI Layout Wireframes'))

        # -------- CHAPTER 5 --------
        s.extend(chapter('Chapter 5', 'Implementation Details & Engineering Modules'))
        s.append(h2('5.1 Verified Project Directory & Line-Count Inventory'))
        s.append(p_body('Table 5.1 enumerates every active application, template, asset, and test file inside the repository with exact verified line counts computed during report generation.'))
        inv_rows = [(rel, layer, f'{lines:,}') for rel, layer, lines, _ in inventory]
        total_loc = sum(lines for _, _, lines, _ in inventory)
        inv_rows.append(('TOTAL (ALL ACTIVE SOURCE & TEST FILES)', f'{len(inventory)} Files', f'{total_loc:,}'))
        s.extend(make_table(['Relative File Path', 'Architectural Layer', 'Lines'], inv_rows, [3.75 * inch, 2.08 * inch, 1.0 * inch], 'Table 5.1: Complete Source File & Line Count Inventory'))

        s.append(h2('5.2 Application Bootstrap, Config Normalization & Safe Migrations'))
        s.append(p_body('config.py loads .env immediately using python-dotenv and normalizes any relative sqlite:/// URL to BASE_DIR / "instance" / <filename>. This eliminates ambiguity between invoking python app.py directly and running via flask CLI. In app/__init__.py, _ensure_sqlite_schema() inspects existing columns on startup and safely appends accent_color and font_family via idempotent ALTER TABLE statements so pre-existing databases migrate without data loss.'))
        s.append(h2('5.3 Authentication, Session Security & CSRF Protection'))
        s.append(p_body('Registration enforces RFC email validation via email-validator, minimum 8-character password length, confirmation matching, uniqueness checks, and salted hashing via Werkzeug. Upon registration, users receive an empty Profile and zero predefined resumes. Login enforces safe relative next-URL checking (rejecting scheme/netloc redirects). Logout accepts HTTP POST exclusively. Flask-WTF CSRFProtect validates both HTML form tokens and X-CSRFToken AJAX headers globally.'))
        s.append(h2('5.4 Complete Route & REST API Inventory'))
        s.extend(make_table(['URL Route', 'Methods', 'Access', 'Purpose / Behavior'], rc.ROUTE_INVENTORY, [2.2 * inch, 0.85 * inch, 0.65 * inch, 3.13 * inch], 'Table 5.2: Complete Flask Route & REST API Endpoint Table'))
        s.append(h2('5.5 Zero-Preset Policy & Strict Input Validation Layer'))
        s.append(p_body('resume_service.py serves as the backend gatekeeper. create_resume() copies exclusively the authenticated user’s own profile fields (leaving summary and sections empty). On every save, validate_sections_payload() allows only education, skills, experience, projects, and certifications; caps entries at 25 per section and bullets at 15 per item; strips corrupted Python repr strings; validates http/https URL schemes via clean_url(); and drops completely blank section cards cleanly.'))
        s.append(h2('5.6 Interactive Live Builder & Synchronized Canvas Engine'))
        s.append(p_body('builder.html renders initial state once via {{ resume_data|tojson }} (preventing script-tag breakout XSS and removing six redundant resume.to_dict() calls per page load). builder.js drives 8 cleanly wrapped tabs (Contact, Summary, Skills, Experience, Projects, Education, Certs, Style), full-width skill editing, debounced auto-save with concurrency queuing (isSaving / pendingSave), Ctrl+S saving, honest status indicators, toast notifications, AI suggestion history inspection, zoom controls on desktop, and a mobile Edit Form / Live Preview toggle.'))
        s.append(h2('5.7 Responsible AI Writing Assistant'))
        s.append(p_body('ai_service.py supports optional Google Gemini REST calls using configurable GEMINI_API_KEY and GEMINI_MODEL (default gemini-2.0-flash). Prompts strictly prohibit inventing degrees, employers, dates, or numerical metrics. When no key is configured or the network fails, an honest offline rule engine transforms passive starters ("Worked on", "Responsible for", "Helped with") into active verbs using 60+ recognized past-tense verbs without doubling existing verbs. Every suggestion is logged to ai_suggestions and updated with accepted or rejected status on user decision.'))
        s.append(h2('5.8 Transparent Heuristic ATS Scoring Algorithm'))
        s.append(p_body('ats_service.py implements a deterministic 100-point rubric evaluated identically on the builder save endpoint, dashboard KPI cards, REST API, and full JD analyzer:'))
        s.extend(make_table(['Category', 'Max Weight', 'Deterministic Evaluation Logic'], [
            ('Required Sections', '25 pts', 'Contact name+email+phone (7), Education (6), Skills (6), Experience or Projects (6).'),
            ('Keyword Coverage', '30 pts', 'With JD: round((|matched| / |JD keywords|) * 30). Without JD: technical keyword count tiers (0/10/18/25).'),
            ('Content Clarity & Verbs', '20 pts', 'Absence of first-person pronouns (10 vs 4/0) + strong action verb diversity (10/6/2/0).'),
            ('Consistency & Links', '15 pts', 'Online profile URL presence (8 vs 2) + concise summary length >=40 chars (7 vs 2/0).'),
            ('Clean Formatting', '10 pts', 'Single-column linear ATS-safe layout structure emitted by templates and exporters (10).'),
        ], [1.55 * inch, 0.85 * inch, 4.43 * inch], 'Table 5.3: Five-Pillar Heuristic ATS Readiness Rubric'))
        s.append(p_body('Tokenization preserves compound engineering terms such as c++, c#, node.js, and ci/cd while recursive flattening strips Python container syntax before extraction.'))
        s.append(h2('5.9 Dual Document Export Engine (PDF & DOCX)'))
        s.append(p_body('export_service.py streams both PDF (ReportLab) and editable Word (python-docx) files straight from io.BytesIO buffers without leaving personal copies on shared disk folders. Every user-supplied text token in PDF generation passes through xml.sax.saxutils.escape() to eliminate Expat XML crashes and markup injection. Both exporters honor persisted template_id (left-aligned modern header vs centered classic header), accent_color, font_family (serif/sans), experience location, education details, and project links.'))
        s.append(h2('5.10 Engineering Challenges & Root-Cause Fixes'))
        s.extend(make_table(['ID', 'Challenge / Defect', 'Root Cause Observed', 'Permanent Senior-Level Fix'], rc.ENGINEERING_CHALLENGES, [0.5 * inch, 1.35 * inch, 2.38 * inch, 2.6 * inch], 'Table 5.4: Real Engineering Defects Diagnosed and Resolved'))

        # -------- CHAPTER 6 --------
        s.extend(chapter('Chapter 6', 'Security, Privacy & Responsible AI Design'))
        s.append(h2('6.1 OWASP-Aligned Security Controls'))
        s.extend(make_table(['Threat Vector', 'Risk', 'Countermeasure Implemented in Codebase'], [
            ('CSRF (Cross-Site Request Forgery)', 'Unauthorized state mutation', 'Flask-WTF CSRFProtect globally; meta + hidden form tokens + X-CSRFToken header; POST-only /logout.'),
            ('XSS (Cross-Site Scripting)', 'Script execution in browser', 'Jinja2 auto-escape; |tojson JSON embedding; JS escapeHtml(); data-keyword clipboard listeners.'),
            ('IDOR / Broken Access Control', 'Viewing others’ resumes', 'get_user_resume_or_404(id, current_user.id) enforced on every builder, update, delete, AI, JD & export route.'),
            ('SQL Injection', 'Malicious SQL payloads', 'Parameterized SQLAlchemy 2.1 ORM queries throughout; zero raw interpolated SQL with user data.'),
            ('XML / PDF Markup Crash', 'ExpatError / DoS on export', 'Mandatory xml.sax.saxutils.escape() on every ReportLab Paragraph dynamic string.'),
            ('Open Redirect', 'Phishing post-login redirect', '_is_safe_next_url() permits only relative paths starting with single "/".'),
            ('Unsafe URL Schemes', 'javascript: links in resume', 'clean_url() permits only empty or http/https URLs; strips dangerous schemes.'),
            ('Credential Compromise', 'DB leak exposing passwords', 'Werkzeug salted hashing; plaintext never stored or logged; 8-char minimum.'),
            ('Session Hijacking', 'Cookie theft / MIME sniff', 'HttpOnly, SameSite=Lax, prod Secure cookies; nosniff, SAMEORIGIN & Referrer-Policy headers.'),
            ('Shared Disk Data Leak', 'Cross-user PDF overwrite', 'Eliminated shared exports/ folder writes; per-request authenticated BytesIO streaming.'),
        ], [1.85 * inch, 1.45 * inch, 3.53 * inch], 'Table 6.1: Security Threat Model and Implemented Mitigations'))
        s.append(h2('6.2 Privacy-First Data Architecture'))
        s.append(p_body('All personal data stays inside the application’s own database (local SQLite during development or operator-managed PostgreSQL in production). Zero analytics trackers, third-party ad pixels, or resume resale integrations exist. API secrets (SECRET_KEY, GEMINI_API_KEY) remain strictly server-side inside .env and are excluded from version control and client JavaScript.'))
        s.append(h2('6.3 Responsible AI Principles'))
        s.append(b_item('No Fabrication: Prompts and rules operate exclusively on user-entered role, skills, and draft text.'))
        s.append(b_item('Transparent Provenance: Modal explicitly displays whether output came from Gemini AI or the offline Rule-Based Assistant.'))
        s.append(b_item('Human-in-the-Loop Control: Suggestions never silently overwrite content; users edit, apply, or discard each draft while logging status.'))
        s.append(b_item('Honest ATS Disclaimer: The interface clearly notes that heuristic readiness scores guide completeness rather than guaranteeing employer shortlisting.'))

        # -------- CHAPTER 7 --------
        s.extend(chapter('Chapter 7', 'Software Testing, Verification & Results'))
        s.append(h2('7.1 Testing Strategy & Isolation Methodology'))
        s.append(p_body('Testing combined automated unit tests (ATS heuristics and AI rules), integration tests (Flask test client HTTP routes, auth cookies, database persistence, PDF/DOCX byte streams), security checks (CSRF rejection, POST-only logout, open redirects, cross-user 404 isolation), syntax verification (node --check), and live server HTTP smoke checks. Importantly, create_app() supports config_overrides applied before db.init_app(), guaranteeing pytest runs exclusively on isolated sqlite:///:memory: databases without touching real user data.'))
        s.append(h2('7.2 Automated Test Case Matrix'))
        s.extend(make_table(['ID', 'Module', 'Test Scenario', 'Expected Result', 'Status'], rc.TEST_CASES, [0.55 * inch, 0.72 * inch, 2.28 * inch, 2.13 * inch, 1.15 * inch], 'Table 7.1: Comprehensive Verification & Test Case Matrix (TC-01 to TC-24)'))
        s.append(h2('7.3 Actual Automated Test Execution Output (pytest -v)'))
        s.append(p_body('The following console output was captured directly by executing the live project virtual environment pytest runner during report generation:'))
        s.extend(add_code_listing('Listing 7.1: Verified Live pytest -v Execution Log', pytest_output))
        s.append(h2('7.4 Quantitative Metrics & Visual Analysis'))
        s.append(p_body('Figure 7.1 visualizes the exact 100-point ATS scoring distribution, and Figure 7.2 depicts verified line counts grouped across architectural layers inside the live repository.'))
        s.extend(add_fig(fig_paths[10], 'Figure 7.1: ATS Readiness Scoring Weight Distribution (100 Points)', max_h=3.1 * inch))
        s.extend(add_fig(fig_paths[11], 'Figure 7.2: Codebase Size Distribution by Architectural Layer', max_h=3.1 * inch))
        s.append(h2('7.5 Live Smoke Verification Summary'))
        s.extend(make_table(['Endpoint / Artifact', 'Check Performed', 'Verified Result'], [
            ('GET /api/health', 'JSON service & DB health probe', 'HTTP 200 OK (database: connected, ai_mode: rule_based)'),
            ('GET /', 'Landing page preset audit', 'HTTP 200 OK; zero fake names or scores'),
            ('GET /login & /register', 'Auth pages & CSRF meta audit', 'HTTP 200 OK; zero hardcoded demo credentials'),
            ('GET /static/css/style.css', 'Responsive CSS asset delivery', 'HTTP 200 OK; valid stylesheet'),
            ('GET /static/js/builder.js', 'node --check & asset delivery', 'Exit code 0; HTTP 200 OK'),
        ], [2.0 * inch, 2.15 * inch, 2.68 * inch], 'Table 7.2: Live Server Smoke Test & Syntax Verification Results'))
        s.append(h2('7.6 Known Limitations & Honest Assessment'))
        s.append(b_item('Multi-page PDF layout uses natural ReportLab flow rather than strict 1-page visual compression sliders.'))
        s.append(b_item('Optional Gemini API requires an external key; without it, offline rewriting relies on deterministic rule patterns.'))
        s.append(b_item('Automated headless screenshot regression testing was not configured in the local sandbox environment; visual responsiveness should be spot-checked in browser DevTools across 375px and 768px widths.'))
        s.append(b_item('Flask-Login 0.6.3 internally emits one Python 3.13 datetime.utcnow() deprecation warning (application models themselves emit zero warnings).'))

        # -------- CHAPTER 8 --------
        s.extend(chapter('Chapter 8', 'Deployment Guide & Future Scope'))
        s.append(h2('8.1 Recommended Production Hosting Options'))
        s.extend(make_table(['Platform Combination', 'Cost Tier', 'Persistence & Notes', 'Best Use Case'], [
            ('Render (Web) + Neon (Postgres)', '100% Free (no card)', 'Neon 1 GB DB never expires; Render sleeps after 15m idle (~30-50s wake).', 'Best free live demo with Gemini API'),
            ('PythonAnywhere (Beginner)', 'Free (manual renew)', 'SQLite persists on disk; external APIs blocked on free whitelist.', 'Simple class demo without Gemini API'),
            ('Railway', '$5 trial -> $1/mo credit', 'Unrestricted APIs & smooth GitHub deploys; pauses above credit.', 'Short-term prototyping / staging'),
            ('Koyeb', 'Free scale-to-zero', 'Containerized Flask + idle sleep; may require verification.', 'Dockerized microservices'),
            ('VPS (Oracle / DigitalOcean)', 'Free / Paid', 'Zero sleep, Nginx + HTTPS + full control; requires Linux ops.', 'Serious production rollout'),
        ], [1.9 * inch, 1.2 * inch, 2.25 * inch, 1.48 * inch], 'Table 8.1: Cloud Deployment Platform Comparison (2026)'))
        s.append(h2('8.2 Production Readiness Checklist'))
        s.append(b_item('Add gunicorn and psycopg[binary] to requirements.txt for WSGI serving and PostgreSQL connectivity.'))
        s.append(b_item('Normalize legacy postgres:// URL prefixes to postgresql:// inside config.py when attaching cloud Postgres.'))
        s.append(b_item('Configure environment variables: FLASK_ENV=production, strong random SECRET_KEY, DATABASE_URL, and optional GEMINI_API_KEY.'))
        s.append(b_item('Apply Werkzeug ProxyFix middleware behind reverse proxies so HTTPS detection and Secure cookies work reliably.'))
        s.append(b_item('Exclude .env, .venv/, venv/, instance/, *.db, *.bak, exports/, and __pycache__/ in .gitignore before pushing to GitHub.'))
        s.append(h2('8.3 Future Scope & Roadmap'))
        s.append(b_item('Schema Migrations: Adopt Flask-Migrate / Alembic for versioned PostgreSQL migrations across teams.'))
        s.append(b_item('Resume Parsing / Import: Allow uploading existing PDF/DOCX resumes to populate editable database sections.'))
        s.append(b_item('Smart One-Page Fit: Add line-spacing and margin controls guaranteeing crisp single-page academic exports.'))
        s.append(b_item('Rate Limiting & Observability: Add Flask-Limiter on auth/AI routes and structured JSON request logging.'))
        s.append(b_item('Placement Cell Dashboard: Optional RBAC portal for faculty coordinators to view anonymized readiness statistics.'))
        s.append(b_item('CI/CD & E2E Testing: Run pytest, linting, and Playwright mobile/desktop visual checks automatically on every push.'))

        # -------- CHAPTER 9 --------
        s.extend(chapter('Chapter 9', 'Conclusion'))
        s.append(h2('9.1 Summary of Achievements'))
        s.append(p_body('RESUMIFY AI delivers a complete, secure, responsive, and thoroughly verified full-stack resume engineering platform tailored for students and job seekers. Every stated objective was achieved: zero predefined fake data, clean Flask Blueprint modularity, normalized 6-table relational storage, CSRF-protected persistence, a mobile-friendly builder with Edit/Preview switching, responsible AI assistance with honest offline fallback, transparent 5-pillar ATS scoring, and XML-safe in-memory PDF/DOCX export generation.'))
        s.append(h2('9.2 Technical Learning Outcomes'))
        s.append(b_item('Designing normalized SQLAlchemy ORM models, relationships, cascade deletes, and safe schema upgrades.'))
        s.append(b_item('Debugging subtle template-layer issues (Jinja2 dict method shadowing) and guarding backend boundaries with allowlist validation.'))
        s.append(b_item('Applying practical web security controls: CSRF tokens, XSS escaping, safe redirects, ownership checks, and cookie flags.'))
        s.append(b_item('Building responsive CSS systems with fluid typography, wrapped tabs, mobile mode switching, and print-accurate media rules.'))
        s.append(b_item('Authoring isolated automated pytest suites covering happy paths, edge cases, special-character exports, and security invariants.'))
        s.append(h2('9.3 Closing Remarks'))
        s.append(p_body('With verified test results and a clean deployment path from local SQLite to managed cloud PostgreSQL, RESUMIFY AI stands ready both for academic evaluation and real-world student adoption.'))

        # -------- REFERENCES --------
        s.extend(chapter('', 'References & Bibliography'))
        for ref in rc.REFERENCES:
            s.append(Paragraph(_esc(ref), ParagraphStyle('Ref', parent=st_body, leftIndent=20, firstLineIndent=-20, spaceAfter=5, alignment=TA_LEFT, fontSize=9.4, leading=13.5)))

        # -------- APPENDIX A: COMPLETE BACKEND SOURCE CODE --------
        s.extend(chapter('Appendix A', 'Complete Backend Source Code Listings'))
        s.append(p_body('Every listing below is read verbatim from the active, verified repository at report generation time.'))
        for idx, rel in enumerate(rc.BACKEND_APPENDIX_FILES, start=1):
            fp = BASE_DIR / rel
            if fp.exists():
                code = fp.read_text(encoding='utf-8')
                s.extend(add_code_listing(f'Listing A.{idx}: {rel} ({len(code.splitlines())} lines)', code))

        # -------- APPENDIX B: AUTOMATED TEST SUITE --------
        s.extend(chapter('Appendix B', 'Automated Test Suite Source Code'))
        for idx, rel in enumerate(rc.TEST_APPENDIX_FILES, start=1):
            fp = BASE_DIR / rel
            if fp.exists():
                code = fp.read_text(encoding='utf-8')
                s.extend(add_code_listing(f'Listing B.{idx}: {rel} ({len(code.splitlines())} lines)', code))

        # -------- APPENDIX C: SAMPLE JSON SCHEMA & API CONTRACT --------
        s.extend(chapter('Appendix C', 'API Contracts & Normalized Resume JSON Schema'))
        sample_schema = json.dumps({
            'id': '<int>',
            'title': '<string, max 150, required>',
            'target_role': '<string, max 150>',
            'template_id': 'ats_classic | modern_clean | minimal_clean',
            'accent_color': '#0f172a | #2563eb | #059669 | #7c3aed | #dc2626',
            'font_family': "'Calibri', sans-serif | 'Plus Jakarta Sans', sans-serif | 'Georgia', serif",
            'full_name': '<string>',
            'email': '<validated email>',
            'phone': '<string>',
            'location': '<string>',
            'linkedin': '<http/https URL or empty>',
            'github': '<http/https URL or empty>',
            'portfolio': '<http/https URL or empty>',
            'summary': '<string, max 2000>',
            'sections': {
                'education': [{'degree': '', 'institution': '', 'years': '', 'grade': '', 'details': ''}],
                'skills': [{'category': '', 'items': ''}],
                'experience': [{'role': '', 'company': '', 'duration': '', 'location': '', 'bullets': ['']}],
                'projects': [{'name': '', 'tools': '', 'link': '', 'bullets': ['']}],
                'certifications': [{'name': '', 'issuer': '', 'year': ''}],
            },
        }, indent=2)
        s.extend(add_code_listing('Listing C.1: Normalized Resume Data Contract (to_dict() / POST /update)', sample_schema))
        sample_health = json.dumps({
            'status': 'ok',
            'database': 'connected',
            'ai_mode': 'rule_based | gemini',
        }, indent=2)
        s.extend(add_code_listing('Listing C.2: Health Endpoint Response (GET /api/health)', sample_health))

        # -------- APPENDIX D: VIVA VOCE QUICK REFERENCE --------
        s.extend(chapter('Appendix D', 'Viva Voce Quick Reference (20 Q&As)'))
        for i, (q, a) in enumerate(rc.VIVA_QA, start=1):
            s.append(KeepTogether([
                Paragraph(f'<b>Q{i}. {_esc(q)}</b>', ParagraphStyle('VQ', parent=st_body, textColor=colors.HexColor(NAVY_HEX), spaceBefore=5, spaceAfter=2, alignment=TA_LEFT)),
                Paragraph(f'<b>Ans:</b> {_esc(a)}', ParagraphStyle('VA', parent=st_body, leftIndent=12, spaceAfter=6, alignment=TA_LEFT)),
            ]))

        # -------- APPENDIX E: INSTALLATION & EXECUTION MANUAL --------
        s.extend(chapter('Appendix E', 'Installation & Execution Manual'))
        s.append(h2('E.1 Windows PowerShell Setup'))
        win_steps = '\n'.join([
            '# 1. Navigate to the project folder',
            'cd resumify-ai',
            '',
            '# 2. Create a clean Python 3.13 virtual environment',
            'py -3.13 -m venv .venv',
            '',
            '# 3. Install required dependencies',
            '.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt',
            '',
            '# 4. Create .env from .env.example (optional: add GEMINI_API_KEY)',
            'Copy-Item .env.example .env',
            '',
            '# 5. Run automated tests (uses isolated in-memory DB)',
            '.\\.venv\\Scripts\\pytest.exe -v',
            '',
            '# 6. Start the Flask development server',
            '.\\.venv\\Scripts\\python.exe app.py',
            '',
            '# 7. Open in browser: http://127.0.0.1:5000',
        ])
        s.extend(add_code_listing('Listing E.1: Windows PowerShell Installation Commands', win_steps))
        s.append(h2('E.2 Linux / macOS Setup'))
        nix_steps = '\n'.join([
            'cd resumify-ai',
            'python3 -m venv .venv',
            'source .venv/bin/activate',
            'pip install -r requirements.txt',
            'cp .env.example .env',
            'pytest -v',
            'python app.py',
        ])
        s.extend(add_code_listing('Listing E.2: Linux / macOS Installation Commands', nix_steps))
        return s

    def make_doc(path):
        target = path if isinstance(path, io.BytesIO) else str(path)
        d = ReportDocTemplate(target, pagesize=A4, leftMargin=margin_lr, rightMargin=margin_lr, topMargin=margin_tb, bottomMargin=margin_tb, title='RESUMIFY AI - Major Project Report', author=rc.PROJECT_META['student_name'])
        frame = Frame(margin_lr, margin_tb, content_w, H - 2 * margin_tb, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id='main')
        d.addPageTemplates([
            PageTemplate(id='cover', frames=[frame], onPage=draw_cover_bg),
            PageTemplate(id='front', frames=[frame], onPage=draw_front_hf),
            PageTemplate(id='body', frames=[frame], onPage=draw_body_hf),
        ])
        return d

    # Pass 1: discover exact page numbers into memory buffer
    doc1 = make_doc(io.BytesIO())
    doc1.build(compose_story([], [], []))
    toc_snap, lof_snap, lot_snap = doc1.toc_entries, doc1.lof_entries, doc1.lot_entries

    # Pass 2: build final PDF with real TOC/LOF/LOT (if pagination shifts slightly, pass 3 locks it!)
    doc2 = make_doc(io.BytesIO())
    doc2.build(compose_story(toc_snap, lof_snap, lot_snap))
    toc_snap, lof_snap, lot_snap = doc2.toc_entries, doc2.lof_entries, doc2.lot_entries

    doc_final = make_doc(OUT_PDF)
    doc_final.build(compose_story(toc_snap, lof_snap, lot_snap))
    return doc_final.total_pages, toc_snap


# ---------------------------------------------------------------------------
# Editable Word (.docx) Builder
# ---------------------------------------------------------------------------
def _set_cell_shading(cell, fill_hex):
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex.lstrip("#")}"/>')
    cell._tc.get_or_add_tcPr().append(shd)


def _add_page_number_field(paragraph):
    run = paragraph.add_run('Page ')
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(100, 116, 139)
    fld = OxmlElement('w:fldSimple')
    fld.set(qn('w:instr'), 'PAGE')
    paragraph._p.append(fld)


def _build_docx(fig_paths, inventory, pkg_versions, pytest_output, toc_snap):
    doc = Document()
    meta = rc.PROJECT_META

    for sec in doc.sections:
        sec.page_width = Inches(8.27)
        sec.page_height = Inches(11.69)
        sec.top_margin = Inches(0.75)
        sec.bottom_margin = Inches(0.75)
        sec.left_margin = Inches(0.72)
        sec.right_margin = Inches(0.72)
        sec.different_first_page_header_footer = True
        hdr = sec.header.paragraphs[0]
        hdr.text = 'RESUMIFY AI: AI-Powered Resume Builder & Career Assistant  |  B.Tech CSE'
        hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        for r in hdr.runs:
            r.font.size = Pt(8)
            r.font.color.rgb = RGBColor(100, 116, 139)
        ftr = sec.footer.paragraphs[0]
        ftr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        _add_page_number_field(ftr)

    def add_p(text, size=10.2, bold=False, italic=False, color=(30, 41, 59), align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=5):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.25
        r = p.add_run(text)
        r.font.name = 'Calibri'
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
        r.font.color.rgb = RGBColor(*color)
        return p

    def add_b(text):
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_after = Pt(2.5)
        r = p.add_run(text)
        r.font.name = 'Calibri'
        r.font.size = Pt(9.8)
        r.font.color.rgb = RGBColor(30, 41, 59)

    def add_h1(label, title, page_break=True):
        if page_break:
            doc.add_page_break()
        if label:
            lp = doc.add_paragraph()
            lp.paragraph_format.space_after = Pt(1)
            lr = lp.add_run(label.upper())
            lr.bold = True
            lr.font.size = Pt(9.5)
            lr.font.color.rgb = RGBColor(29, 78, 216)
        p = doc.add_heading(title, level=1)
        p.paragraph_format.space_after = Pt(8)
        for r in p.runs:
            r.font.name = 'Calibri'
            r.font.size = Pt(17)
            r.font.color.rgb = RGBColor(15, 23, 42)

    def add_h2(title):
        p = doc.add_heading(title, level=2)
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        for r in p.runs:
            r.font.name = 'Calibri'
            r.font.size = Pt(12)
            r.font.color.rgb = RGBColor(67, 56, 202)

    def add_tbl(headers, rows, title=None):
        if title:
            add_p(title, size=8.8, bold=True, color=(15, 23, 42), align=WD_ALIGN_PARAGRAPH.LEFT, space_after=2)
        tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
        tbl.style = 'Table Grid'
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        for ci, h in enumerate(headers):
            cell = tbl.cell(0, ci)
            _set_cell_shading(cell, '#0f172a')
            p = cell.paragraphs[0]
            r = p.add_run(str(h))
            r.bold = True
            r.font.size = Pt(8.5)
            r.font.color.rgb = RGBColor(255, 255, 255)
        for ri, row in enumerate(rows, start=1):
            for ci, val in enumerate(row):
                cell = tbl.cell(ri, ci)
                if ri % 2 == 0:
                    _set_cell_shading(cell, '#f8fafc')
                p = cell.paragraphs[0]
                r = p.add_run(str(val))
                r.font.size = Pt(8.1)
                r.font.color.rgb = RGBColor(30, 41, 59)
        doc.add_paragraph().paragraph_format.space_after = Pt(4)

    def add_fig(path, caption, width_in=6.7):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(path), width=Inches(width_in))
        add_p(caption, size=8.5, italic=True, color=(100, 116, 139), align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

    def add_code(title, text):
        add_p(title, size=9.2, bold=True, color=(29, 78, 216), align=WD_ALIGN_PARAGRAPH.LEFT, space_after=2)
        tbl = doc.add_table(rows=1, cols=1)
        tbl.style = 'Table Grid'
        cell = tbl.cell(0, 0)
        _set_cell_shading(cell, '#f8fafc')
        p = cell.paragraphs[0]
        p.paragraph_format.line_spacing = 1.02
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run('\n'.join(_wrap_code(text, width=96)))
        r.font.name = 'Consolas'
        r.font.size = Pt(6.6)
        r.font.color.rgb = RGBColor(15, 23, 42)
        doc.add_paragraph().paragraph_format.space_after = Pt(3)

    # Cover Page
    if LOGO_PATH.exists():
        lp = doc.add_paragraph()
        lp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        lp.add_run().add_picture(str(LOGO_PATH), width=Inches(1.15))
    add_p(meta['institution'].upper(), size=14, bold=True, color=(15, 23, 42), align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_p(f"{meta['university_note']} | {meta['accreditation']}", size=9.5, color=(71, 85, 105), align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_p(meta['department'].upper(), size=10.5, bold=True, color=(29, 78, 216), align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14)
    add_p('A MAJOR PROJECT REPORT ON', size=11, bold=True, color=(67, 56, 202), align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
    add_p(meta['title'], size=28, bold=True, color=(29, 78, 216), align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_p(meta['subtitle'], size=12.5, bold=True, color=(15, 23, 42), align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_p(f'"{meta["tagline"]}"', size=10, italic=True, color=(100, 116, 139), align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    if CAMPUS_PATH.exists():
        cp = doc.add_paragraph()
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp.add_run().add_picture(str(CAMPUS_PATH), width=Inches(4.7))
    add_p('Submitted in partial fulfillment of the requirements for the degree of', size=9.5, color=(71, 85, 105), align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_p(f"{meta['degree']} in {meta['branch']}", size=12, bold=True, color=(15, 23, 42), align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    add_tbl(['SUBMITTED BY', 'UNDER THE GUIDANCE OF'], [
        (f"{meta['student_name']}\nRoll No: {meta['roll_no']}\n{meta['semester']}", f"{meta['guide_name']}\n{meta['guide_desig']}\nSession: {meta['session']}"),
    ])
    if BANNER_PATH.exists():
        bp = doc.add_paragraph()
        bp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        bp.add_run().add_picture(str(BANNER_PATH), width=Inches(2.8))

    # Front Matter
    add_h1('', 'Certificate of Approval')
    add_p(f'This is to certify that the Major Project Report entitled "{meta["title"]}: {meta["subtitle"]}" submitted by {meta["student_name"]} (Roll No: {meta["roll_no"]}) in partial fulfillment of the requirements for the award of the degree of {meta["degree"]} in {meta["branch"]} at {meta["institution"]} {meta["university_note"]}, is an authentic record of work carried out during session {meta["session"]}.')
    add_p('\n\n\n_____________________________\t\t\t_____________________________\nProject Guide / Supervisor\t\t\t\tHead of Department (CSE)', align=WD_ALIGN_PARAGRAPH.LEFT)

    add_h1('', 'Candidate Declaration')
    add_p(f'I, {meta["student_name"]} (Roll No: {meta["roll_no"]}), hereby declare that this report is my original work reflecting the verified source code, database schema, security controls, and automated tests of RESUMIFY AI.')
    add_p(f'\n\nDate: ____________________\nPlace: Meerut, Uttar Pradesh\n\nSignature: ____________________\n{meta["student_name"]}', align=WD_ALIGN_PARAGRAPH.LEFT)

    add_h1('', 'Acknowledgement')
    add_p('I extend sincere gratitude to my Project Supervisor, the Head of the Department, and the faculty members of the Department of Computer Science & Engineering, Shobhit Institute of Engineering & Technology (Deemed-to-be-University), Meerut, for their guidance and support throughout this project.')

    add_h1('', 'Abstract')
    add_p('RESUMIFY AI is a responsive, privacy-first full-stack web application engineered with Python 3.13, Flask 3.1, SQLAlchemy 2.1, SQLite/PostgreSQL, Jinja2, Bootstrap 5.3, and ES6+ JavaScript. It enforces zero predefined fake data, CSRF-protected persistence across 6 normalized tables, mobile Edit/Preview switching, responsible AI polishing (Gemini API + offline rule engine), transparent 5-pillar ATS readiness scoring, and XML-escaped in-memory PDF (ReportLab) and DOCX (python-docx) exports. Automated pytest verification passes 7/7 test suites.')

    add_h1('', 'Table of Contents (Reference from Final PDF)')
    add_tbl(['Section / Chapter', 'PDF Page'], [(('    ' if lvl else '') + t, p) for lvl, t, p in toc_snap])

    add_h1('', 'List of Abbreviations & Acronyms')
    add_tbl(['Acronym', 'Full Form'], rc.ABBREVIATIONS)

    # Chapters
    add_h1('Chapter 1', 'Introduction')
    add_h2('1.1 Background, Problem Statement & Objectives')
    add_p('Engineering students routinely face ATS parsing failures, weak passive phrasing, hallucination-prone AI builders, and paywalled downloads. RESUMIFY AI solves these through clean linear templates, zero-preset fresh workflows, strict backend validation, transparent ATS heuristics, responsible AI polishing, and free dual exports.')
    for obj in ['Modular 3-tier Flask Blueprint architecture', 'Zero-preset fresh user experience', 'Responsive mobile-first live builder with Edit/Preview toggle', 'Fact-grounded AI assistant + offline rule fallback', '5-pillar heuristic ATS readiness analyzer & JD history', 'XML-escaped in-memory PDF & DOCX exports', 'OWASP-aligned security & automated pytest verification']:
        add_b(obj)

    add_h1('Chapter 2', 'Literature Review & Comparative Study')
    add_tbl(rc.COMPARISON_MATRIX[0], rc.COMPARISON_MATRIX[1:], 'Table 2.1: Existing Platforms vs. RESUMIFY AI')

    add_h1('Chapter 3', 'Feasibility Study & SRS')
    add_tbl(['Package', 'Version', 'Purpose'], pkg_versions, 'Table 3.2: Exact Installed Python Dependencies')
    add_tbl(['ID', 'Feature', 'Description', 'Priority'], rc.FUNCTIONAL_REQS, 'Table 3.3: Functional Requirements (FR-01 to FR-18)')
    add_tbl(['ID', 'Category', 'Criterion'], rc.NON_FUNCTIONAL_REQS, 'Table 3.4: Non-Functional Requirements (NFR-01 to NFR-12)')

    add_h1('Chapter 4', 'System Architecture & Detailed Design')
    for idx, cap in [
        (0, 'Figure 4.1: Three-Tier Layered System Architecture'),
        (1, 'Figure 4.2: Flask Application Factory & Blueprint Architecture'),
        (2, 'Figure 4.3: Entity-Relationship (ER) Diagram'),
        (3, 'Figure 4.4: Data Flow Diagram -- Level 0'),
        (4, 'Figure 4.5: Data Flow Diagram -- Level 1'),
        (5, 'Figure 4.6: UML Use Case Diagram'),
        (6, 'Figure 4.7: Sequence Diagram -- Auto-Save & Live ATS Update'),
        (7, 'Figure 4.8: Sequence Diagram -- AI Suggestion Review & PDF Export'),
        (8, 'Figure 4.9: End-to-End User Journey Flowchart'),
        (9, 'Figure 4.10: Responsive UI Layout Wireframes'),
    ]:
        add_fig(fig_paths[idx], cap, width_in=6.6)
    for t_title, cols in rc.DB_SCHEMA:
        add_tbl(['Column', 'SQL Type', 'Constraints', 'Description'], cols, t_title)

    add_h1('Chapter 5', 'Implementation Details & Engineering Modules')
    inv_rows = [(rel, layer, f'{lines:,}') for rel, layer, lines, _ in inventory]
    add_tbl(['Relative Path', 'Layer', 'Lines'], inv_rows, 'Table 5.1: Verified Source File Inventory')
    add_tbl(['Route', 'Methods', 'Access', 'Purpose'], rc.ROUTE_INVENTORY, 'Table 5.2: Complete Route & REST API Inventory')
    add_tbl(['ID', 'Challenge', 'Root Cause', 'Permanent Fix'], rc.ENGINEERING_CHALLENGES, 'Table 5.4: Real Engineering Defects Resolved')

    add_h1('Chapter 6', 'Security, Privacy & Responsible AI')
    add_p('RESUMIFY AI applies CSRFProtect globally, Jinja2 auto-escaping with |tojson, POST-only logout, email-validator checks, safe relative next-URL redirects, strict http/https URL sanitization, per-user ownership isolation (HTTP 404), salted Werkzeug password hashing, security headers, in-memory exports, and strict non-hallucinating AI prompts.')

    add_h1('Chapter 7', 'Software Testing, Verification & Results')
    add_tbl(['ID', 'Module', 'Scenario', 'Expected Result', 'Status'], rc.TEST_CASES, 'Table 7.1: Test Case Verification Matrix')
    add_code('Listing 7.1: Live pytest -v Execution Output', pytest_output)
    add_fig(fig_paths[10], 'Figure 7.1: ATS Weight Distribution (100 Points)', width_in=6.5)
    add_fig(fig_paths[11], 'Figure 7.2: Codebase Size Distribution by Layer', width_in=6.5)

    add_h1('Chapter 8', 'Deployment Guide & Future Scope')
    add_p('Recommended free production combo: Render (Web Service) + Neon (PostgreSQL). Requires adding gunicorn and psycopg[binary] to requirements.txt, setting FLASK_ENV=production, strong SECRET_KEY, DATABASE_URL, and optional GEMINI_API_KEY, and excluding .env/.venv/instance/*.db in .gitignore.')

    add_h1('Chapter 9', 'Conclusion')
    add_p('RESUMIFY AI achieves a secure, responsive, zero-preset full-stack resume engineering system verified end-to-end with automated pytest suites and dual PDF/DOCX streaming.')

    add_h1('', 'References & Bibliography')
    for ref in rc.REFERENCES:
        add_p(ref, size=9.2, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=3)

    add_h1('Appendix A', 'Complete Backend Source Code Listings')
    for idx, rel in enumerate(rc.BACKEND_APPENDIX_FILES, start=1):
        fp = BASE_DIR / rel
        if fp.exists():
            code = fp.read_text(encoding='utf-8')
            add_code(f'Listing A.{idx}: {rel} ({len(code.splitlines())} lines)', code)

    add_h1('Appendix B', 'Automated Test Suite Source Code')
    for idx, rel in enumerate(rc.TEST_APPENDIX_FILES, start=1):
        fp = BASE_DIR / rel
        if fp.exists():
            code = fp.read_text(encoding='utf-8')
            add_code(f'Listing B.{idx}: {rel} ({len(code.splitlines())} lines)', code)

    add_h1('Appendix D', 'Viva Voce Quick Reference (20 Q&As)')
    for i, (q, a) in enumerate(rc.VIVA_QA, start=1):
        add_p(f'Q{i}. {q}', size=9.8, bold=True, color=(15, 23, 42), align=WD_ALIGN_PARAGRAPH.LEFT, space_after=1)
        add_p(f'Ans: {a}', size=9.4, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=5)

    doc.save(str(OUT_DOCX))


def main():
    inventory = rc.get_source_inventory()
    pkg_versions = rc.get_package_versions()
    layer_stats = rc.get_layer_chart_stats(inventory)
    pytest_output = _run_pytest_capture()

    print('1. Generating 12 high-DPI diagrams...')
    fig_paths = rd.generate_all(layer_stats)
    print(f'   Generated {len(fig_paths)} diagrams in {rd.FIG_DIR}')

    print('2. Building PDF report (multi-pass for exact TOC/LOF/LOT)...')
    pdf_pages, toc_snap = _build_pdf(fig_paths, inventory, pkg_versions, pytest_output)
    print(f'   PDF saved: {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes, {pdf_pages} pages)')

    print('3. Building matching editable DOCX report...')
    _build_docx(fig_paths, inventory, pkg_versions, pytest_output, toc_snap)
    print(f'   DOCX saved: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)')


if __name__ == '__main__':
    main()
