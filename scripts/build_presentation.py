"""Build a modern, 18-slide 16:9 widescreen PowerPoint presentation for RESUMIFY AI.

Output:
  - docs/RESUMIFY_AI_PRESENTATION.pptx
"""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / 'scripts'))

import report_content as rc
from PIL import Image as PILImage
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

DOCS_DIR = BASE_DIR / 'docs'
FIG_DIR = DOCS_DIR / 'report_figures'
ASSETS_DIR = BASE_DIR / 'app' / 'static' / 'images' / 'college'
LOGO_PATH = ASSETS_DIR / 'shobhit_logo.png'
BANNER_PATH = ASSETS_DIR / 'shobhit_banner.png'
CAMPUS_PATH = ASSETS_DIR / 'campus_building.jpg'
OUT_PPTX = DOCS_DIR / 'RESUMIFY_AI_PRESENTATION.pptx'

# Design System Palette
NAVY = RGBColor(15, 23, 42)
NAVY_MID = RGBColor(30, 41, 59)
SLATE = RGBColor(51, 65, 85)
MUTED = RGBColor(100, 116, 139)
LIGHT_BG = RGBColor(248, 250, 252)
WHITE = RGBColor(255, 255, 255)
BORDER = RGBColor(203, 213, 225)
BLUE = RGBColor(37, 99, 235)
BLUE_BG = RGBColor(239, 246, 255)
INDIGO = RGBColor(79, 70, 229)
INDIGO_BG = RGBColor(238, 242, 255)
CYAN = RGBColor(6, 182, 212)
TEAL = RGBColor(13, 148, 136)
TEAL_BG = RGBColor(240, 253, 250)
GREEN = RGBColor(22, 163, 74)
GREEN_BG = RGBColor(240, 253, 244)
AMBER = RGBColor(217, 119, 6)
AMBER_BG = RGBColor(255, 251, 235)
PURPLE = RGBColor(124, 58, 237)
PURPLE_BG = RGBColor(245, 243, 255)
ROSE = RGBColor(225, 29, 72)
ROSE_BG = RGBColor(255, 241, 242)
GOLD = RGBColor(245, 158, 11)

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
FONT_MAIN = 'Segoe UI'
FONT_MONO = 'Consolas'


def _set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _rect(slide, x, y, w, h, fill=WHITE, line=None, line_pt=1.0, radius=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    s = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius and len(s.adjustments) > 0:
        s.adjustments[0] = 0.06
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(line_pt)
    s.shadow.inherit = False
    return s


def _text(slide, x, y, w, h, text, size=14, bold=False, italic=False, color=NAVY, align=PP_ALIGN.LEFT, font=FONT_MAIN, anchor=MSO_ANCHOR.TOP, line_spacing=1.18):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def _bullets(slide, x, y, w, h, items, size=12.5, color=SLATE, space_after=6, bullet='▸ '):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.18
        if isinstance(item, tuple):
            lead, rest = item
            r0 = p.add_run()
            r0.text = bullet + lead + ' '
            r0.font.name = FONT_MAIN
            r0.font.size = Pt(size)
            r0.font.bold = True
            r0.font.color.rgb = NAVY
            r1 = p.add_run()
            r1.text = rest
            r1.font.name = FONT_MAIN
            r1.font.size = Pt(size)
            r1.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = bullet + item
            r.font.name = FONT_MAIN
            r.font.size = Pt(size)
            r.font.color.rgb = color
    return tb


def _fit_picture(slide, path, x, y, max_w, max_h, center=True):
    """Embed image preserving exact aspect ratio inside bounding box."""
    path = Path(path)
    if not path.exists():
        return None
    with PILImage.open(path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    pw, ph = iw * ratio, ih * ratio
    px = x + (max_w - pw) / 2 if center else x
    py = y + (max_h - ph) / 2 if center else y
    return slide.shapes.add_picture(str(path), Inches(px), Inches(py), width=Inches(pw), height=Inches(ph))


def _chrome(slide, section, title, slide_num, total_slides, subtitle=''):
    _set_bg(slide, LIGHT_BG)
    # Top slim gradient-look bar
    _rect(slide, 0, 0, 8.9, 0.08, fill=INDIGO)
    _rect(slide, 8.9, 0, 4.433, 0.08, fill=CYAN)

    # Section pill
    pill = _rect(slide, 0.6, 0.30, 2.45, 0.30, fill=INDIGO_BG, line=INDIGO, line_pt=0.75, radius=True)
    pill.adjustments[0] = 0.45
    _text(slide, 0.6, 0.30, 2.45, 0.30, section.upper(), size=9.5, bold=True, color=INDIGO, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Slide Title
    _text(slide, 0.6, 0.64, 12.1, 0.56, title, size=27, bold=True, color=NAVY)
    if subtitle:
        _text(slide, 0.6, 1.18, 12.1, 0.34, subtitle, size=12.5, color=MUTED)
        _rect(slide, 0.6, 1.54, 12.133, 0.02, fill=BORDER)
    else:
        _rect(slide, 0.6, 1.26, 12.133, 0.02, fill=BORDER)

    # Footer
    _rect(slide, 0.6, 7.04, 12.133, 0.015, fill=BORDER)
    _text(slide, 0.6, 7.10, 8.5, 0.28, 'RESUMIFY AI  •  B.Tech CSE Major Project  •  Shobhit University, Meerut', size=9.5, color=MUTED)
    _text(slide, 11.4, 7.10, 1.33, 0.28, f'{slide_num} / {total_slides}', size=9.5, bold=True, color=INDIGO, align=PP_ALIGN.RIGHT)


def _notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def _card(slide, x, y, w, h, badge, title, body_lines, accent=INDIGO, bg=WHITE, title_size=14, body_size=11.3):
    _rect(slide, x, y, w, h, fill=bg, line=BORDER, line_pt=0.9, radius=True)
    _rect(slide, x, y, w, 0.08, fill=accent)
    cur_y = y + 0.18
    if badge:
        _text(slide, x + 0.2, cur_y, w - 0.4, 0.26, badge.upper(), size=9, bold=True, color=accent)
        cur_y += 0.26
    _text(slide, x + 0.2, cur_y, w - 0.4, 0.38, title, size=title_size, bold=True, color=NAVY)
    cur_y += 0.40
    if isinstance(body_lines, str):
        _text(slide, x + 0.2, cur_y, w - 0.4, h - (cur_y - y) - 0.12, body_lines, size=body_size, color=SLATE, line_spacing=1.22)
    else:
        _bullets(slide, x + 0.2, cur_y, w - 0.4, h - (cur_y - y) - 0.12, body_lines, size=body_size, color=SLATE, space_after=4, bullet='• ')


def build_deck():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]
    TOTAL = 18
    meta = rc.PROJECT_META
    inventory = rc.get_source_inventory()
    total_loc = sum(lines for _, _, lines, _ in inventory)

    # ---------------- SLIDE 1: TITLE SLIDE ----------------
    s1 = prs.slides.add_slide(blank)
    _set_bg(s1, NAVY)
    _rect(s1, 0, 0, 13.333, 0.10, fill=CYAN)
    _rect(s1, 0, 0, 8.2, 0.10, fill=INDIGO)
    # Right visual panel
    _rect(s1, 8.35, 0.55, 4.45, 6.40, fill=NAVY_MID, line=RGBColor(71, 85, 105), line_pt=1.0, radius=True)
    _fit_picture(s1, CAMPUS_PATH, 8.55, 0.85, 4.05, 3.05)
    _rect(s1, 8.75, 4.18, 3.65, 1.05, fill=WHITE, radius=True)
    _fit_picture(s1, BANNER_PATH, 8.85, 4.28, 3.45, 0.85)
    _text(s1, 8.65, 5.42, 3.85, 0.40, 'B.Tech CSE  •  3rd Semester / 2nd Year', size=12, bold=True, color=GOLD, align=PP_ALIGN.CENTER)
    _text(s1, 8.65, 5.82, 3.85, 0.35, f"Session {meta['session']}  •  {meta['accreditation']}", size=10.5, color=RGBColor(203, 213, 225), align=PP_ALIGN.CENTER)
    _text(s1, 8.65, 6.22, 3.85, 0.35, 'Shobhit Institute of Engineering & Technology', size=10.5, color=RGBColor(148, 163, 184), align=PP_ALIGN.CENTER)

    # Left Hero Branding
    _fit_picture(s1, LOGO_PATH, 0.72, 0.68, 0.92, 0.92, center=False)
    _text(s1, 1.80, 0.76, 6.1, 0.40, 'SHOBHIT UNIVERSITY  •  MEERUT', size=12, bold=True, color=GOLD)
    _text(s1, 1.80, 1.12, 6.1, 0.32, 'Department of Computer Science & Engineering', size=11, color=RGBColor(203, 213, 225))

    pill = _rect(s1, 0.72, 1.95, 3.35, 0.36, fill=INDIGO, radius=True)
    pill.adjustments[0] = 0.45
    _text(s1, 0.72, 1.95, 3.35, 0.36, 'MAJOR PROJECT PRESENTATION', size=10.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    _text(s1, 0.72, 2.50, 7.2, 0.98, 'RESUMIFY AI', size=52, bold=True, color=WHITE)
    _text(s1, 0.72, 3.45, 7.2, 0.80, 'AI-Powered Resume Builder,\nATS Readiness Analyzer & Career Assistant', size=19, bold=True, color=CYAN, line_spacing=1.25)
    _text(s1, 0.72, 4.42, 7.0, 0.40, f'"{meta["tagline"]}"', size=14, italic=True, color=RGBColor(203, 213, 225))

    _rect(s1, 0.72, 5.10, 7.2, 1.48, fill=NAVY_MID, line=RGBColor(71, 85, 105), line_pt=0.8, radius=True)
    _text(s1, 0.98, 5.26, 3.2, 0.25, 'SUBMITTED BY', size=9.5, bold=True, color=CYAN)
    _text(s1, 0.98, 5.55, 3.3, 0.85, f"{meta['student_name']}\nRoll No: {meta['roll_no']}\nB.Tech CSE", size=12, color=WHITE, line_spacing=1.32)
    _rect(s1, 4.35, 5.28, 0.02, 1.12, fill=RGBColor(71, 85, 105))
    _text(s1, 4.62, 5.26, 3.1, 0.25, 'UNDER THE GUIDANCE OF', size=9.5, bold=True, color=GOLD)
    _text(s1, 4.62, 5.55, 3.1, 0.85, f"{meta['guide_name']}\n{meta['guide_desig']}", size=12, color=WHITE, line_spacing=1.32)
    _notes(s1, 'Good morning respected faculty and evaluation panel. Today I am presenting RESUMIFY AI — a privacy-first, responsive, full-stack resume engineering platform built for students and job seekers using Python 3.13, Flask, SQLAlchemy, ReportLab, and python-docx.')

    # ---------------- SLIDE 2: AGENDA ----------------
    s2 = prs.slides.add_slide(blank)
    _chrome(s2, '01 • Overview', 'Presentation Roadmap', 2, TOTAL, 'Four concise pillars covering problem discovery, system design, engineering rigor, and live demo')
    cols = [
        ('01', 'Problem & Vision', BLUE, ['Why student resumes fail ATS', 'Existing platform gaps', 'Zero-preset RESUMIFY AI concept', 'Comparative tool matrix']),
        ('02', 'Architecture & Design', INDIGO, ['Verified Python/Flask tech stack', '3-tier layered architecture', '6-table normalized ER schema', 'End-to-end user workflow']),
        ('03', 'Features & Rigor', TEAL, ['Mobile-first responsive builder', 'Responsible AI + 5-pillar ATS', '8 real bugs caught & resolved', 'OWASP-aligned security controls']),
        ('04', 'Testing & Future', PURPLE, [f'7/7 automated pytest suites', f'{total_loc:,} verified lines of code', 'Live demo walkthrough', 'Free Render + Neon deploy plan']),
    ]
    x = 0.6
    for num, heading, accent, pts in cols:
        _rect(s2, x, 2.05, 2.86, 4.45, fill=WHITE, line=BORDER, line_pt=1.0, radius=True)
        _rect(s2, x, 2.05, 2.86, 0.12, fill=accent)
        circ = s2.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.28), Inches(2.42), Inches(0.72), Inches(0.72))
        circ.fill.solid(); circ.fill.fore_color.rgb = accent; circ.line.fill.background()
        _text(s2, x + 0.28, 2.42, 0.72, 0.72, num, size=20, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        _text(s2, x + 0.28, 3.32, 2.30, 0.48, heading, size=17, bold=True, color=NAVY)
        _bullets(s2, x + 0.26, 3.92, 2.36, 2.35, pts, size=12.5, color=SLATE, space_after=10, bullet='✓ ')
        x += 3.09
    _notes(s2, 'Here is our 4-part roadmap: first the real problem students face, then the 3-tier system architecture and database design, followed by responsible AI, security hardening, and real bugs we fixed, and finally automated test results, live demo, and deployment roadmap.')

    # ---------------- SLIDE 3: PROBLEM STATEMENT ----------------
    s3 = prs.slides.add_slide(blank)
    _chrome(s3, '02 • Context', 'Problem Statement & Motivation', 3, TOTAL, 'Why qualified engineering students struggle to clear initial automated resume screening')
    # Top stat strip
    stats_strip = [
        ('75%+', 'Large employers use ATS parsers', ROSE),
        ('6–7 sec', 'Average initial recruiter scan', AMBER),
        ('4 Gaps', 'Format • Verbs • AI Truth • Privacy', INDIGO),
    ]
    sx = 0.6
    for big, sub, col in stats_strip:
        _rect(s3, sx, 1.85, 3.85, 1.25, fill=NAVY, radius=True)
        _rect(s3, sx, 1.85, 0.12, 1.25, fill=col)
        _text(s3, sx + 0.3, 1.98, 3.3, 0.56, big, size=28, bold=True, color=WHITE)
        _text(s3, sx + 0.3, 2.58, 3.3, 0.38, sub, size=12, color=RGBColor(203, 213, 225))
        sx += 4.14

    pains = [
        ('Gap 1', 'Design-Heavy vs ATS Parsing', 'Graphic builders (e.g. Canva) emit multi-column tables and icons that scramble text extraction order in automated parsers.', ROSE, ROSE_BG),
        ('Gap 2', 'Weak Passive Bullet Phrasing', 'Students write "Worked on website" instead of active engineering impact statements using strong past-tense verbs.', AMBER, AMBER_BG),
        ('Gap 3', 'Hallucinating AI Wrappers', 'Unconstrained AI tools invent fake degrees, metrics, or companies — putting student credibility at risk in interviews.', PURPLE, PURPLE_BG),
        ('Gap 4', 'Paywalls & Predefined Clutter', 'Many sites inject fake sample profiles, hide PDF/DOCX exports behind subscriptions, or monetize personal contact data.', BLUE, BLUE_BG),
    ]
    positions = [(0.6, 3.40), (6.8, 3.40), (0.6, 5.18), (6.8, 5.18)]
    for (px, py), (b, t, body, col, bg) in zip(positions, pains):
        _card(s3, px, py, 5.93, 1.56, b, t, body, accent=col, bg=bg, title_size=15, body_size=12)
    _notes(s3, 'Students often build great projects yet fail screening because of cluttered layouts, weak phrasing, missing job keywords, or untrustworthy AI builders. Worse, many commercial platforms lock downloads behind paywalls or inject dummy sample text.')

    # ---------------- SLIDE 4: PROPOSED SOLUTION ----------------
    s4 = prs.slides.add_slide(blank)
    _chrome(s4, '03 • Solution', 'Proposed Solution: RESUMIFY AI', 4, TOTAL, 'A zero-preset, database-first, privacy-respecting career platform built for real student data')
    kpis = [
        ('0', 'Predefined Presets', TEAL),
        ('6', 'Normalized DB Tables', BLUE),
        ('24', 'Routes & REST APIs', INDIGO),
        (f'{total_loc:,}', 'Verified Source LOC', PURPLE),
    ]
    kx = 0.6
    for num, lbl, col in kpis:
        _rect(s4, kx, 1.80, 2.86, 1.15, fill=WHITE, line=col, line_pt=1.8, radius=True)
        _text(s4, kx, 1.92, 2.86, 0.54, num, size=30, bold=True, color=col, align=PP_ALIGN.CENTER)
        _text(s4, kx, 2.50, 2.86, 0.30, lbl, size=11.5, bold=True, color=SLATE, align=PP_ALIGN.CENTER)
        kx += 3.09

    caps = [
        ('Core', 'Zero-Preset Fresh Flow', 'Registration starts with 0 fake resumes. Only authenticated user profile fields prefill new blank resumes.', TEAL),
        ('Builder', 'Live Split & Mobile Toggle', '8 wrapped tabs (incl. dedicated Certs tab), instant preview, persistent Classic/Modern/Minimal themes & auto-save.', BLUE),
        ('AI', 'Fact-Grounded Assistant', 'Optional Gemini REST API + grammar-safe offline rule engine. Human review modal logs accepted/rejected status.', PURPLE),
        ('ATS', 'Transparent 0–100 Rubric', 'Open 5-pillar scoring across Sections, Keywords, Clarity, Links & Layout — with saved JD history.', AMBER),
        ('Export', 'In-Memory PDF & DOCX', 'XML-escaped ReportLab PDF & python-docx Word streams served safely from BytesIO without disk clutter.', ROSE),
        ('Security', 'OWASP-Aligned Defense', 'Global CSRFProtect, POST-only logout, XSS escaping, salted hashes, safe redirects & HTTP 404 isolation.', INDIGO),
    ]
    grid = [(0.6, 3.25), (4.73, 3.25), (8.86, 3.25), (0.6, 5.15), (4.73, 5.15), (8.86, 5.15)]
    for (gx, gy), (b, t, body, col) in zip(grid, caps):
        _card(s4, gx, gy, 3.87, 1.66, b, t, body, accent=col, bg=WHITE, title_size=14, body_size=11.2)
    _notes(s4, 'RESUMIFY AI fixes all four gaps together. Every user starts completely fresh with zero predefined fake resumes, edits in a responsive live builder backed by SQLAlchemy, uses honest fact-based AI and transparent ATS scoring, and downloads clean PDF/DOCX files directly from memory.')

    # ---------------- SLIDE 5: COMPARATIVE MATRIX ----------------
    s5 = prs.slides.add_slide(blank)
    _chrome(s5, '04 • Literature Review', 'Existing Platforms vs. RESUMIFY AI', 5, TOTAL, 'Side-by-side comparison across ATS safety, honesty, privacy, and export freedom')
    tbl_data = rc.COMPARISON_MATRIX
    shape = s5.shapes.add_table(len(tbl_data), len(tbl_data[0]), Inches(0.6), Inches(1.88), Inches(12.133), Inches(4.85))
    table = shape.table
    widths = [3.133, 2.05, 2.15, 2.25, 2.55]
    for i, w in enumerate(widths):
        table.columns[i].width = Inches(w)
    for ri, row in enumerate(tbl_data):
        for ci, val in enumerate(row):
            cell = table.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.10); cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.05); cell.margin_bottom = Inches(0.05)
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = INDIGO if ci == 4 else NAVY
            elif ci == 4:
                cell.fill.fore_color.rgb = GREEN_BG
            elif ri % 2 == 0:
                cell.fill.fore_color.rgb = LIGHT_BG
            else:
                cell.fill.fore_color.rgb = WHITE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.name = FONT_MAIN
            r.font.size = Pt(12 if ri == 0 else 11.2)
            r.font.bold = (ri == 0 or ci == 0 or ci == 4)
            r.font.color.rgb = WHITE if ri == 0 else (GREEN if ci == 4 else NAVY if ci == 0 else SLATE)
    _notes(s5, 'Unlike Canva (graphic-heavy), Overleaf (steep LaTeX syntax, PDF only), or paid commercial SaaS builders (opaque ATS scores & paywalls), RESUMIFY AI combines single-column ATS safety, live preview, fact-grounded AI, free PDF+DOCX exports, and full self-hosted privacy.')

    # ---------------- SLIDE 6: TECH STACK ----------------
    s6 = prs.slides.add_slide(blank)
    _chrome(s6, '05 • Technology Stack', 'Verified Technology Stack & Versions', 6, TOTAL, 'Exact live libraries running in the Python 3.13 virtual environment')
    stacks = [
        ('Presentation Tier', BLUE, BLUE_BG, [
            ('HTML5 & Jinja2 3.1.6', 'Server-rendered views, auto-escape, safe |tojson'),
            ('CSS3 & Bootstrap 5.3.3', 'Fluid grid, custom design tokens, print A4 CSS'),
            ('ES6+ JavaScript', 'Live canvas sync, debounced save, Fetch + Toasts'),
        ]),
        ('Application & Security Tier', INDIGO, INDIGO_BG, [
            ('Python 3.13 + Flask 3.1.3', 'App factory + 5 modular Blueprints + REST APIs'),
            ('Flask-Login 0.6.3', 'Session isolation & user loader'),
            ('Flask-WTF 1.3.0 & Werkzeug 3.1.9', 'Global CSRFProtect & salted password hashing'),
            ('email-validator 2.4.0', 'RFC-compliant email format checks'),
        ]),
        ('Data, AI & Document Tier', TEAL, TEAL_BG, [
            ('SQLAlchemy 2.1.10 + SQLite', '6 relational models (PostgreSQL-ready via env)'),
            ('ReportLab 5.2.0', 'XML-escaped ATS single-column PDF streaming'),
            ('python-docx 1.2.0 + lxml 6.2.1', 'Editable Word (.docx) streaming in memory'),
            ('Gemini API + Rule Engine', 'HTTPS via requests 2.34.2 + offline fallback'),
            ('pytest 9.2.0', 'Isolated in-memory automated test suites'),
        ]),
    ]
    sx = 0.6
    for heading, accent, bg, rows in stacks:
        _rect(s6, sx, 1.88, 3.86, 4.82, fill=WHITE, line=accent, line_pt=1.5, radius=True)
        _rect(s6, sx, 1.88, 3.86, 0.56, fill=accent)
        _text(s6, sx + 0.16, 1.90, 3.54, 0.52, heading, size=14.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        ry = 2.60
        for name, desc in rows:
            _rect(s6, sx + 0.20, ry, 3.46, 0.72, fill=bg, line=BORDER, line_pt=0.6, radius=True)
            _text(s6, sx + 0.34, ry + 0.08, 3.20, 0.26, name, size=11.5, bold=True, color=NAVY)
            _text(s6, sx + 0.34, ry + 0.36, 3.20, 0.30, desc, size=9.8, color=SLATE)
            ry += 0.80
        sx += 4.13
    _notes(s6, 'Every dependency shown here matches the exact version installed inside our Python 3.13 virtual environment. The stack is 100% open-source, lightweight, and seamlessly portable from local SQLite to managed PostgreSQL.')

    # ---------------- SLIDE 7: 3-TIER ARCHITECTURE ----------------
    s7 = prs.slides.add_slide(blank)
    _chrome(s7, '06 • Architecture', 'Three-Tier Layered System Architecture', 7, TOTAL, 'Clean separation between UI presentation, Flask service logic, and relational/document persistence')
    _fit_picture(s7, FIG_DIR / 'fig_4_1_architecture.png', 0.55, 1.66, 12.23, 4.78)
    tags = [('Strict Separation', 'Zero SQL or PDF logic inside templates', BLUE), ('Stateless Services', 'AI, ATS & Export modules reusable via REST', INDIGO), ('Memory Streaming', 'PDF/DOCX built in io.BytesIO buffers', TEAL)]
    tx = 0.6
    for t_h, t_d, col in tags:
        _rect(s7, tx, 6.50, 3.88, 0.44, fill=WHITE, line=col, line_pt=1.2, radius=True)
        _text(s7, tx + 0.14, 6.50, 3.60, 0.44, f'{t_h}:  {t_d}', size=10.2, bold=True, color=col, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tx += 4.12
    _notes(s7, 'RESUMIFY AI separates Presentation, Application/Business Logic, and Data/External Integration layers. This clean decoupling keeps templates lightweight, enforces server-side security boundaries, and simplifies upgrading from SQLite to PostgreSQL.')

    # ---------------- SLIDE 8: BLUEPRINTS ----------------
    s8 = prs.slides.add_slide(blank)
    _chrome(s8, '07 • Modular Design', 'Flask Application Factory & Blueprints', 8, TOTAL, 'create_app(config_name, config_overrides) powers dev, isolated pytest runs, and production WSGI')
    _fit_picture(s8, FIG_DIR / 'fig_4_2_blueprints.png', 0.55, 1.66, 12.23, 5.20)
    _notes(s8, 'Using the application factory pattern prevents circular imports and protects the real database during testing because pytest injects sqlite:///:memory: before db.init_app() executes. Five focused Blueprints delegate core logic to four service modules.')

    # ---------------- SLIDE 9: ER DIAGRAM ----------------
    s9 = prs.slides.add_slide(blank)
    _chrome(s9, '08 • Database Design', 'Relational ER Schema (6 Normalized Tables)', 9, TOTAL, 'Foreign-key cascading deletes ensure zero orphaned sections, JDs, or AI suggestion logs')
    _fit_picture(s9, FIG_DIR / 'fig_4_3_er_diagram.png', 0.55, 1.66, 12.23, 5.22)
    _notes(s9, 'Our database uses six normalized SQLAlchemy models: users (1:1 profile, 1:N resumes, 1:N job_descriptions), resumes (1:N resume_sections, 1:N ai_suggestions). All timestamps are timezone-aware UTC, and deleting a user or resume cascades cleanly.')

    # ---------------- SLIDE 10: USER WORKFLOW ----------------
    s10 = prs.slides.add_slide(blank)
    _chrome(s10, '09 • Workflow', 'End-to-End Candidate Journey', 10, TOTAL, 'Ten guided steps from fresh account creation to ATS-checked PDF and editable Word export')
    _fit_picture(s10, FIG_DIR / 'fig_4_9_user_workflow.png', 0.55, 1.72, 12.23, 5.05)
    _notes(s10, 'A candidate registers cleanly, lands on an empty dashboard with live DB KPIs, creates a fresh blank resume, edits across 8 section tabs with live preview, optionally polishes text via AI review, runs a JD ATS scan, styles their template, and exports fresh PDF/DOCX.')

    # ---------------- SLIDE 11: RESPONSIVE UI ----------------
    s11 = prs.slides.add_slide(blank)
    _chrome(s11, '10 • Responsive UI/UX', 'Mobile • Tablet • Desktop Adaptive Design', 11, TOTAL, 'Engineered across 320px–1920px viewports with zero horizontal overflow and print-ready A4 styling')
    _fit_picture(s11, FIG_DIR / 'fig_4_10_responsive_wireframes.png', 0.55, 1.68, 12.23, 4.48)
    feats = [
        ('Mobile Mode Toggle', 'Edit Form / Live Preview switcher on <992px', INDIGO),
        ('Wrapped 8 Tabs', 'Certs separated; zero horizontal scrollbar', BLUE),
        ('No iOS Zoom Trap', '16px inputs + static mobile toolbar', TEAL),
        ('Dynamic Nav Offset', 'ResizeObserver keeps sticky bar flush', PURPLE),
    ]
    fx = 0.6
    for fh, fd, col in feats:
        _rect(s11, fx, 6.26, 2.86, 0.66, fill=WHITE, line=col, line_pt=1.0, radius=True)
        _text(s11, fx + 0.12, 6.32, 2.62, 0.24, fh, size=10.8, bold=True, color=col, align=PP_ALIGN.CENTER)
        _text(s11, fx + 0.12, 6.57, 2.62, 0.28, fd, size=9.2, color=SLATE, align=PP_ALIGN.CENTER)
        fx += 3.09
    _notes(s11, 'On desktop, the builder offers independent split-screen scrolling with zoom controls. On tablets and phones below 992px, a segmented Edit Form / Live Preview switcher replaces long scrolling, the toolbar becomes static to save screen space, and inputs stay 16px to prevent mobile auto-zoom.')

    # ---------------- SLIDE 12: RESPONSIBLE AI & ATS ----------------
    s12 = prs.slides.add_slide(blank)
    _chrome(s12, '11 • AI & ATS Engine', 'Responsible AI & 5-Pillar ATS Scoring', 12, TOTAL, 'Fact-constrained suggestions paired with a transparent, deterministic 100-point rubric')
    _card(s12, 0.6, 1.88, 5.25, 4.88, 'Responsible AI Guardrails', 'Honest Writing Assistant', [
        ('Strict Fact Constraint:', 'Prompts use only user-provided role, live form skills, and draft text — zero fake degrees or metrics.'),
        ('Optional Gemini API:', 'Configurable GEMINI_API_KEY & GEMINI_MODEL stored strictly server-side in .env.'),
        ('Offline Rule Engine:', '60+ past-tense action verbs transform weak starters ("Worked on...") without doubling verbs.'),
        ('Human-in-the-Loop:', 'Interactive modal lets users edit, apply, or discard every suggestion before saving.'),
        ('Audit Persistence:', 'Logs every suggestion in ai_suggestions with pending / accepted / rejected status.'),
        ('Honest Label:', 'UI clearly discloses Gemini AI vs. offline Rule-Based Assistant.'),
    ], accent=PURPLE, bg=WHITE, title_size=16, body_size=11.6)
    _fit_picture(s12, FIG_DIR / 'fig_7_1_ats_weights.png', 6.10, 1.98, 6.65, 3.80)
    _rect(s12, 6.15, 5.90, 6.55, 0.84, fill=AMBER_BG, line=AMBER, line_pt=1.0, radius=True)
    _text(s12, 6.35, 6.00, 6.15, 0.64, 'Important Academic Transparency:  The 0–100 ATS score is an objective heuristic guide (preserving c++, c#, node.js, ci/cd) — NOT a guarantee of shortlisting in proprietary employer ATS software.', size=10.5, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    _notes(s12, 'Our AI module never hallucinates credentials or percentages, and works seamlessly offline when no Gemini key is configured. Alongside it, our open 5-pillar ATS rubric weights Keyword Coverage 30%, Required Sections 25%, Content Clarity 20%, Consistency & Links 15%, and Clean Formatting 10%.')

    # ---------------- SLIDE 13: REAL ENGINEERING FIXES ----------------
    s13 = prs.slides.add_slide(blank)
    _chrome(s13, '12 • Senior Engineering', 'Critical Real Bugs Diagnosed & Resolved', 13, TOTAL, 'Root-cause fixes discovered during full-stack code auditing, testing, and live debugging')
    fixes = [
        ('EC-01', 'Jinja2 dict.items Leak', 'Bug: {{ s.items }} leaked <built-in method items...> into DB & AI summary.\nFix: Explicit s.get("items","") + sanitize_text_value() + DB cleanup.', ROSE),
        ('EC-02', 'AI Double-Verb Grammar', 'Bug: Output produced "Engineered and maintained built...".\nFix: 60+ past-tense verbs + regex weak-starter replacement rules.', PURPLE),
        ('EC-03', 'ReportLab XML Crash', 'Bug: Unescaped &, <, > (C++, AT&T) crashed PDF Paragraph().\nFix: xml.sax.saxutils.escape() wrapped on all dynamic PDF text.', AMBER),
        ('EC-04', 'Dual SQLite DB Split', 'Bug: python app.py vs flask CLI wrote to two separate DB files.\nFix: python-dotenv load + normalized single instance/resumify.db.', BLUE),
        ('EC-05', 'Missing CSRF & GET Logout', 'Bug: Flask-WTF unused; /logout allowed GET requests.\nFix: Global CSRFProtect, X-CSRFToken header & POST-only logout.', INDIGO),
        ('EC-06', 'Shared Disk Export Leak', 'Bug: All users wrote PDFs to shared exports/{title}.pdf.\nFix: Per-request authenticated in-memory io.BytesIO streaming.', TEAL),
    ]
    pos6 = [(0.6, 1.88), (4.73, 1.88), (8.86, 1.88), (0.6, 4.38), (4.73, 4.38), (8.86, 4.38)]
    for (fx, fy), (code, title, desc, col) in zip(pos6, fixes):
        _card(s13, fx, fy, 3.87, 2.22, code, title, desc, accent=col, bg=WHITE, title_size=14.2, body_size=11.3)
    _notes(s13, 'This slide highlights real senior-level debugging rather than theoretical bullet points. For instance, Jinja2 resolved s.items to the built-in dict method instead of the dictionary key, which auto-save persisted into SQLite — we traced it, sanitized both layers, cleaned corrupted rows after backup, and locked it with a regression test.')

    # ---------------- SLIDE 14: SECURITY & PRIVACY ----------------
    s14 = prs.slides.add_slide(blank)
    _chrome(s14, '13 • Security & Privacy', 'OWASP-Aligned Defense-in-Depth', 14, TOTAL, 'Multi-layered protection enforced server-side across every route, form, API, and export stream')
    sec = [
        ('CSRF', 'Global CSRFProtect', 'Unique tokens required on every HTML POST form & Fetch JSON request (X-CSRFToken). Logout restricted to POST.', INDIGO, INDIGO_BG),
        ('XSS', 'End-to-End Escaping', 'Jinja2 auto-escape, safe |tojson (replaced |safe), JS escapeHtml(), and data-keyword event handlers.', BLUE, BLUE_BG),
        ('IDOR', 'Strict User Isolation', 'get_user_resume_or_404(id, current_user.id) protects every edit, delete, AI, JD & export route (HTTP 404).', ROSE, ROSE_BG),
        ('Auth', 'Password & Session Hardening', 'Werkzeug salted password hashing, 8-char min, RFC email check, HttpOnly/SameSite=Lax & prod Secure cookies.', TEAL, TEAL_BG),
        ('Input', 'Validation & URL Guards', 'Allowlisted sections/themes, length caps, safe relative next redirects, and http/https-only URL sanitization.', AMBER, AMBER_BG),
        ('Privacy', 'Zero Data Monetization', 'No tracking pixels, secrets in .env only, in-memory exports, nosniff / SAMEORIGIN / Referrer-Policy headers.', GREEN, GREEN_BG),
    ]
    for (sx, sy), (b, t, body, col, bg) in zip(pos6, sec):
        _card(s14, sx, sy, 3.87, 2.22, b, t, body, accent=col, bg=bg, title_size=14.2, body_size=11.3)
    _notes(s14, 'Security is verified directly in automated tests: missing CSRF tokens are rejected, GET logout returns 405, open redirects land safely on /dashboard, and cross-user requests return 404.')

    # ---------------- SLIDE 15: TESTING & METRICS ----------------
    s15 = prs.slides.add_slide(blank)
    _chrome(s15, '14 • Testing & Quality', 'Automated Testing & Codebase Metrics', 15, TOTAL, 'Isolated in-memory pytest verification ensuring regression safety without touching user databases')
    _fit_picture(s15, FIG_DIR / 'fig_7_2_code_distribution.png', 0.55, 1.80, 7.15, 4.35)
    _rect(s15, 7.95, 1.88, 4.78, 1.32, fill=GREEN_BG, line=GREEN, line_pt=1.8, radius=True)
    _text(s15, 8.15, 2.02, 4.38, 0.58, '7 / 7 Suites PASSED', size=26, bold=True, color=GREEN, align=PP_ALIGN.CENTER)
    _text(s15, 8.15, 2.64, 4.38, 0.40, '24 Verified Test Cases (TC-01 to TC-24)', size=11.8, bold=True, color=SLATE, align=PP_ALIGN.CENTER)

    _card(s15, 7.95, 3.40, 4.78, 2.75, 'Verified Coverage', 'What Automated Tests Prove', [
        'Fresh signup creates 0 predefined resumes',
        'CSRF rejection, POST-only logout, open redirect',
        'Cross-user 404 ownership isolation',
        'dict.items regression & corruption stripping',
        'PDF & DOCX with &, <, > chars + blank CV',
        'AI no-double-verb + history/status tracking',
        'ATS matching (c++, ci/cd) & JS syntax check',
    ], accent=INDIGO, bg=WHITE, title_size=13.5, body_size=10.8)

    _rect(s15, 0.6, 6.32, 12.133, 0.52, fill=WHITE, line=BORDER, line_pt=0.9, radius=True)
    _text(s15, 0.8, 6.32, 11.73, 0.52, f'Verified Totals:  {len(inventory)} active source & test files   •   {total_loc:,} LOC   •   GET /api/health → 200 OK (database: connected)   •   node --check → Exit 0', size=11.5, bold=True, color=NAVY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _notes(s15, 'Our automated pytest suite runs strictly against isolated in-memory SQLite databases. All 7 suites (covering 24 documented scenarios) pass, alongside node --check JavaScript syntax validation and live HTTP health checks.')

    # ---------------- SLIDE 16: LIVE DEMO FLOW ----------------
    s16 = prs.slides.add_slide(blank)
    _chrome(s16, '15 • Live Demo', '6-Step Live Demonstration Script', 16, TOTAL, 'Reproducible evaluation walkthrough using 100% fresh user input (zero predefined demo accounts)')
    steps = [
        ('1', 'Fresh Register', 'Open /register → create new account → show empty workspace (0 presets).', BLUE),
        ('2', 'Create Blank CV', 'Click Create New Resume → enter title/role → pick Classic / Modern / Minimal.', INDIGO),
        ('3', 'Live Builder + Mobile', 'Fill Contact/Skills/Projects → show instant preview, auto-save & mobile toggle.', TEAL),
        ('4', 'AI Polish & History', 'Click AI Polish on Summary/Bullet → edit/apply in modal → open AI History.', PURPLE),
        ('5', 'JD ATS Audit', 'Paste real Job Description → inspect 0–100 score, matched & missing chips.', AMBER),
        ('6', 'PDF & Word Export', 'Click PDF & Word → open fresh XML-escaped documents with synced theme.', ROSE),
    ]
    sx = 0.6; sy = 2.02
    for idx, (num, st_t, st_d, col) in enumerate(steps):
        col_i = idx % 3
        row_i = idx // 3
        cx = sx + col_i * 4.13
        cy = sy + row_i * 2.15
        _rect(s16, cx, cy, 3.86, 1.85, fill=WHITE, line=col, line_pt=1.4, radius=True)
        badge = s16.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx + 0.22), Inches(cy + 0.22), Inches(0.56), Inches(0.56))
        badge.fill.solid(); badge.fill.fore_color.rgb = col; badge.line.fill.background()
        _text(s16, cx + 0.22, cy + 0.22, 0.56, 0.56, num, size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        _text(s16, cx + 0.90, cy + 0.30, 2.75, 0.40, st_t, size=15.5, bold=True, color=NAVY)
        _text(s16, cx + 0.24, cy + 0.96, 3.38, 0.72, st_d, size=11.8, color=SLATE, line_spacing=1.25)

    _rect(s16, 0.6, 6.26, 12.133, 0.56, fill=NAVY, radius=True)
    _text(s16, 0.8, 6.26, 11.73, 0.56, 'Local Run:  .\\.venv\\Scripts\\python.exe app.py    →    http://127.0.0.1:5000    •    Health Probe:  /api/health', size=12, bold=True, color=CYAN, font=FONT_MONO, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _notes(s16, 'During the live demo, I will register a fresh account right in front of the panel, create a blank resume, add real skills including special characters like C++ and &, demonstrate the responsive mobile Edit/Preview switcher, run AI Polish and a JD scan, and download both PDF and Word files live.')

    # ---------------- SLIDE 17: DEPLOYMENT & FUTURE SCOPE ----------------
    s17 = prs.slides.add_slide(blank)
    _chrome(s17, '16 • Deployment & Roadmap', 'Cloud Deployment Plan & Future Scope', 17, TOTAL, 'Zero-cost production path after college submission and long-term engineering enhancements')
    _card(s17, 0.6, 1.90, 5.85, 4.78, '₹0 Free Cloud Stack', 'Recommended: Render + Neon PostgreSQL', [
        ('App Hosting:', 'Render Free Web Service with Gunicorn WSGI & GitHub auto-deploy (no credit card).'),
        ('Persistent DB:', 'Neon Serverless Postgres (1 GB free, no expiry — replaces ephemeral SQLite).'),
        ('Prod Config:', 'Set FLASK_ENV=production, random SECRET_KEY, DATABASE_URL & optional GEMINI_API_KEY.'),
        ('Code Prep:', 'Add gunicorn, psycopg[binary], postgres:// URL fix & Werkzeug ProxyFix.'),
        ('Repo Hygiene:', 'Exclude .env, .venv/, instance/, *.db & *.bak via .gitignore.'),
    ], accent=TEAL, bg=WHITE, title_size=16, body_size=12.2)

    _card(s17, 6.88, 1.90, 5.85, 4.78, 'Future Roadmap', 'Next-Generation Enhancements', [
        ('Alembic Migrations:', 'Versioned team database migrations via Flask-Migrate.'),
        ('Resume Import Parser:', 'Upload existing PDF/DOCX to pre-populate editable sections.'),
        ('Smart One-Page Fit:', 'Margin & line-spacing controls for strict single-page CVs.'),
        ('Rate Limiting & Logs:', 'Flask-Limiter on auth/AI routes + structured JSON observability.'),
        ('Placement Cell Portal:', 'Optional RBAC faculty dashboard for anonymized readiness metrics.'),
        ('CI/CD Pipeline:', 'Automated GitHub Actions running pytest + mobile screenshot tests.'),
    ], accent=INDIGO, bg=WHITE, title_size=16, body_size=12.0)
    _notes(s17, 'After submission, we plan to deploy on Render Web Service paired with Neon Serverless PostgreSQL for a 100% free, card-free persistent deployment. Note that Render’s own free Postgres expires after 30 days, which is why Neon is preferred. Our roadmap adds Alembic migrations, PDF import, smart 1-page fitting, rate limiting, and CI/CD.')

    # ---------------- SLIDE 18: THANK YOU ----------------
    s18 = prs.slides.add_slide(blank)
    _set_bg(s18, NAVY)
    _rect(s18, 0, 0, 13.333, 0.10, fill=CYAN)
    _rect(s18, 0, 0, 8.2, 0.10, fill=INDIGO)

    _fit_picture(s18, LOGO_PATH, 6.18, 0.72, 0.97, 0.97)
    _text(s18, 1.0, 1.88, 11.333, 0.95, 'Thank You!', size=50, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    _text(s18, 1.0, 2.86, 11.333, 0.45, 'Questions & Discussion Are Welcome', size=21, bold=True, color=CYAN, align=PP_ALIGN.CENTER)

    takeaways = [
        ('Zero Fake Data', '100% fresh DB-backed resumes & real KPIs', TEAL),
        ('Responsible & Safe', 'CSRF, XSS, IDOR 404 & fact-based AI', INDIGO),
        ('Submission Ready', '90-page Report + 7/7 pytest + PDF/DOCX', GOLD),
    ]
    tx = 1.25
    for th, td, col in takeaways:
        _rect(s18, tx, 3.72, 3.35, 1.26, fill=NAVY_MID, line=col, line_pt=1.6, radius=True)
        _text(s18, tx + 0.15, 3.92, 3.05, 0.36, th, size=15.5, bold=True, color=col, align=PP_ALIGN.CENTER)
        _text(s18, tx + 0.15, 4.35, 3.05, 0.48, td, size=11.5, color=RGBColor(203, 213, 225), align=PP_ALIGN.CENTER)
        tx += 3.74

    _rect(s18, 4.65, 5.45, 4.03, 0.98, fill=WHITE, radius=True)
    _fit_picture(s18, BANNER_PATH, 4.82, 5.56, 3.69, 0.76)
    _text(s18, 1.0, 6.62, 11.333, 0.36, f"{meta['student_name']}  •  Roll No: {meta['roll_no']}  •  {meta['department']}, Shobhit University, Meerut", size=11.5, color=RGBColor(148, 163, 184), align=PP_ALIGN.CENTER)
    _notes(s18, 'Thank you for your time and attention. In summary, RESUMIFY AI delivers a clean, responsive, security-hardened, zero-preset resume platform backed by automated pytest verification and a 90-page project report. I am happy to answer any questions!')

    prs.save(str(OUT_PPTX))
    return len(prs.slides), OUT_PPTX.stat().st_size


if __name__ == '__main__':
    slides, size = build_deck()
    print(f'PPTX generated: {OUT_PPTX} ({slides} slides, {size:,} bytes)')
