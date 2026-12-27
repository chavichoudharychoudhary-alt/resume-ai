"""Generate 12 crisp, publication-grade diagrams for the RESUMIFY AI College Project Report."""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent.parent
FIG_DIR = BASE_DIR / 'docs' / 'report_figures'
FIG_DIR.mkdir(parents=True, exist_ok=True)

NAVY = (15, 23, 42)
SLATE = (51, 65, 85)
MUTED = (100, 116, 139)
BORDER = (203, 213, 225)
LIGHT_BG = (248, 250, 252)
BLUE = (37, 99, 235)
BLUE_BG = (239, 246, 255)
INDIGO = (79, 70, 229)
INDIGO_BG = (238, 242, 255)
TEAL = (13, 148, 136)
TEAL_BG = (240, 253, 250)
GREEN = (22, 163, 74)
GREEN_BG = (240, 253, 244)
AMBER = (217, 119, 6)
AMBER_BG = (255, 251, 235)
PURPLE = (124, 58, 237)
PURPLE_BG = (245, 243, 255)
ROSE = (225, 29, 72)
ROSE_BG = (255, 241, 242)
WHITE = (255, 255, 255)


def _load_font(size, bold=False, mono=False):
    candidates = []
    if mono:
        candidates = [
            r'C:\Windows\Fonts\consolab.ttf' if bold else r'C:\Windows\Fonts\consola.ttf',
            r'C:\Windows\Fonts\courbd.ttf' if bold else r'C:\Windows\Fonts\cour.ttf',
        ]
    elif bold:
        candidates = [
            r'C:\Windows\Fonts\segoeuib.ttf',
            r'C:\Windows\Fonts\arialbd.ttf',
            r'C:\Windows\Fonts\calibrib.ttf',
        ]
    else:
        candidates = [
            r'C:\Windows\Fonts\segoeui.ttf',
            r'C:\Windows\Fonts\arial.ttf',
            r'C:\Windows\Fonts\calibri.ttf',
        ]
    for fp in candidates:
        if Path(fp).exists():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def _canvas(w=1800, h=1000, bg=WHITE):
    img = Image.new('RGB', (w, h), bg)
    draw = ImageDraw.Draw(img)
    draw.rectangle([2, 2, w - 3, h - 3], outline=BORDER, width=3)
    return img, draw


def _header(draw, w, title, subtitle=''):
    draw.rectangle([2, 2, w - 3, 96], fill=NAVY)
    draw.text((48, 22), title, font=_load_font(34, bold=True), fill=WHITE)
    if subtitle:
        draw.text((48, 63), subtitle, font=_load_font(19), fill=(203, 213, 225))


def _box(draw, xy, title, lines=None, fill=BLUE_BG, outline=BLUE, title_color=NAVY, width=3, radius=14, header_h=0):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)
    if header_h > 0:
        draw.rounded_rectangle([x1, y1, x2, y1 + header_h], radius=radius, fill=outline)
        draw.rectangle([x1, y1 + header_h - radius, x2, y1 + header_h], fill=outline)
        _center_text(draw, (x1, y1, x2, y1 + header_h), title, _load_font(22, bold=True), WHITE)
        y_cur = y1 + header_h + 14
    else:
        _center_text(draw, (x1 + 10, y1 + 10, x2 - 10, y1 + 42), title, _load_font(22, bold=True), title_color)
        y_cur = y1 + 50
    if lines:
        f = _load_font(18)
        for line in lines:
            if y_cur + 24 > y2 - 6:
                break
            draw.text((x1 + 18, y_cur), line, font=f, fill=SLATE)
            y_cur += 26


def _center_text(draw, xy, text, font, fill):
    x1, y1, x2, y2 = xy
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((x1 + (x2 - x1 - tw) / 2, y1 + (y2 - y1 - th) / 2 - 2), text, font=font, fill=fill)


def _arrow(draw, p1, p2, color=SLATE, width=4, label='', label_offset=(0, -24), head=14, dashed=False):
    x1, y1 = p1
    x2, y2 = p2
    if dashed:
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(int(dist / 16), 1)
        for i in range(0, steps, 2):
            t1 = i / steps
            t2 = min((i + 1) / steps, 1.0)
            draw.line([x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1, x1 + (x2 - x1) * t2, y1 + (y2 - y1) * t2], fill=color, width=width)
    else:
        draw.line([x1, y1, x2, y2], fill=color, width=width)
    ang = math.atan2(y2 - y1, x2 - x1)
    a1 = (x2 - head * math.cos(ang - math.pi / 6), y2 - head * math.sin(ang - math.pi / 6))
    a2 = (x2 - head * math.cos(ang + math.pi / 6), y2 - head * math.sin(ang + math.pi / 6))
    draw.polygon([p2, a1, a2], fill=color)
    if label:
        mx, my = (x1 + x2) / 2 + label_offset[0], (y1 + y2) / 2 + label_offset[1]
        f = _load_font(16, bold=True)
        bb = draw.textbbox((0, 0), label, font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        draw.rectangle([mx - tw / 2 - 6, my - 3, mx + tw / 2 + 6, my + th + 5], fill=WHITE)
        draw.text((mx - tw / 2, my), label, font=f, fill=color)


def _save(img, name):
    out = FIG_DIR / name
    img.save(out, 'PNG', dpi=(300, 300), optimize=True)
    return out


def fig_architecture():
    img, d = _canvas(1800, 1020, LIGHT_BG)
    _header(d, 1800, 'Figure 4.1: Three-Tier Layered System Architecture', 'RESUMIFY AI — Presentation, Application/Business Logic, and Data/Document Layers')

    tiers = [
        (135, 340, 'TIER 1: PRESENTATION LAYER', BLUE, BLUE_BG, [
            ('HTML5 & Jinja2', ['Server-rendered views', 'Safe |tojson embedding', 'CSRF meta & form tokens']),
            ('CSS3 & Bootstrap 5', ['Mobile-first grid system', 'Edit/Preview mode toggle', 'Print-ready A4 styling']),
            ('JavaScript (ES6+)', ['Live canvas renderer', 'Debounced auto-save', 'Fetch API + Toast UI']),
            ('Client Devices', ['Desktop >= 992px', 'Tablet 576-991px', 'Mobile 320-575px']),
        ]),
        (410, 680, 'TIER 2: APPLICATION & SERVICE LAYER (PYTHON 3.13 + FLASK)', INDIGO, INDIGO_BG, [
            ('Auth & Security', ['Flask-Login sessions', 'Werkzeug password hash', 'CSRFProtect + Headers']),
            ('Resume Service', ['Zero-preset creation', 'Schema allowlist check', 'URL & length sanitizer']),
            ('AI & ATS Engines', ['Gemini API (optional)', 'Offline rule fallback', '5-pillar ATS rubric']),
            ('Export Engine', ['ReportLab PDF stream', 'python-docx Word stream', 'XML-escaped in-memory']),
        ]),
        (750, 965, 'TIER 3: DATA & EXTERNAL INTEGRATION LAYER', TEAL, TEAL_BG, [
            ('SQLite (Dev) / Postgres', ['Canonical instance DB', 'Auto schema migration', 'ACID transactions']),
            ('SQLAlchemy 2.1 ORM', ['6 relational models', 'Cascade deletes', 'Timezone-aware UTC']),
            ('In-Memory Buffers', ['io.BytesIO PDF/DOCX', 'Zero shared disk leaks', 'Per-request ownership']),
            ('Google Gemini API', ['HTTPS server-side call', 'Key stored in .env only', 'Graceful offline fallback']),
        ]),
    ]

    for y1, y2, label, color, bg, cards in tiers:
        d.rounded_rectangle([48, y1, 1752, y2], radius=16, fill=WHITE, outline=color, width=3)
        d.rounded_rectangle([48, y1, 1752, y1 + 42], radius=16, fill=color)
        d.rectangle([48, y1 + 26, 1752, y1 + 42], fill=color)
        d.text((70, y1 + 8), label, font=_load_font(21, bold=True), fill=WHITE)
        cw = (1752 - 48 - 100 - 3 * 24) // 4
        x = 98
        for title, bullets in cards:
            _box(d, [x, y1 + 58, x + cw, y2 - 18], title, [f'• {b}' for b in bullets], fill=bg, outline=color, width=2, radius=10)
            x += cw + 24

    _arrow(d, (900, 340), (900, 410), INDIGO, 5, 'HTTPS / JSON + CSRF')
    _arrow(d, (900, 680), (900, 750), TEAL, 5, 'ORM Queries / API Calls')
    return _save(img, 'fig_4_1_architecture.png')


def fig_blueprints():
    img, d = _canvas(1800, 960, LIGHT_BG)
    _header(d, 1800, 'Figure 4.2: Flask Application Factory & Blueprint Architecture', 'Modular Separation of Entry Point, Extensions, Routes, Services, and Models')

    _box(d, [700, 130, 1100, 235], 'app.py / WSGI', ['Calls create_app(env)', 'Runs dev or Gunicorn server'], fill=AMBER_BG, outline=AMBER, width=3)
    _box(d, [590, 290, 1210, 410], 'create_app()  [app/__init__.py]', ['Loads config.py + .env', 'Inits SQLAlchemy, CSRF, LoginManager', 'Registers 5 Blueprints & error handlers'], fill=NAVY, outline=NAVY, header_h=44)
    # Fix text contrast inside dark box
    d.rounded_rectangle([590, 290, 1210, 410], radius=14, fill=INDIGO_BG, outline=INDIGO, width=3)
    d.rounded_rectangle([590, 290, 1210, 334], radius=14, fill=INDIGO)
    d.rectangle([590, 318, 1210, 334], fill=INDIGO)
    _center_text(d, (590, 290, 1210, 334), 'create_app()  [app/__init__.py]', _load_font(22, bold=True), WHITE)
    d.text((620, 346), '• Loads config.py (.env) & security headers', font=_load_font(18), fill=SLATE)
    d.text((620, 374), '• Inits db, csrf, login_manager + auto schema check', font=_load_font(18), fill=SLATE)

    _arrow(d, (900, 235), (900, 290), SLATE, 4)

    bps = [
        (60, 'auth_bp', ['/register', '/login', '/logout (POST)', '/profile']),
        (405, 'dashboard_bp', ['/dashboard', 'Live KPI stats', 'Per-card ATS', 'Empty state']),
        (750, 'resume_bp', ['/resume/new', '/<id>/builder', '/<id>/update', '/export/pdf|docx']),
        (1095, 'ai_bp', ['/ai/summary', '/ai/bullet', '/ai/history', '/suggestion/status']),
        (1440, 'analyzer_bp', ['/resume/<id>/analyze', 'JD persistence', 'Keyword gap UI', '/jd/<id>/delete']),
    ]
    for x, name, lines in bps:
        _box(d, [x, 475, x + 300, 650], name, [f'• {l}' for l in lines], fill=BLUE_BG, outline=BLUE, header_h=40)
        _arrow(d, (900, 410), (x + 150, 475), INDIGO, 3)

    services = [
        (100, 'resume_service.py', ['Validation allowlists', 'URL sanitization', 'Fresh creation']),
        (510, 'ai_service.py', ['Gemini REST client', 'Offline rule engine', 'Corruption filter']),
        (920, 'ats_service.py', ['5-pillar rubric', 'Keyword extractor', 'Action verb audit']),
        (1330, 'export_service.py', ['XML-escaped PDF', 'Structured DOCX', 'BytesIO streaming']),
    ]
    for x, name, lines in services:
        _box(d, [x, 715, x + 360, 860], name, [f'• {l}' for l in lines], fill=TEAL_BG, outline=TEAL, header_h=38)

    _arrow(d, (900, 650), (280, 715), TEAL, 2, dashed=True)
    _arrow(d, (1245, 650), (690, 715), TEAL, 2, dashed=True)
    _arrow(d, (1590, 650), (1100, 715), TEAL, 2, dashed=True)
    _arrow(d, (900, 650), (1510, 715), TEAL, 2, dashed=True)

    d.rounded_rectangle([100, 885, 1700, 935], radius=10, fill=GREEN_BG, outline=GREEN, width=2)
    _center_text(d, (100, 885, 1700, 935), 'SQLAlchemy Models (app/models/):  User  •  Profile  •  Resume  •  ResumeSection  •  JobDescription  •  AISuggestion', _load_font(20, bold=True), GREEN)
    return _save(img, 'fig_4_2_blueprints.png')


def _er_table(d, xy, name, fields, color=BLUE):
    x1, y1, x2, y2 = xy
    d.rounded_rectangle(xy, radius=10, fill=WHITE, outline=color, width=3)
    d.rounded_rectangle([x1, y1, x2, y1 + 40], radius=10, fill=color)
    d.rectangle([x1, y1 + 26, x2, y1 + 40], fill=color)
    _center_text(d, (x1, y1, x2, y1 + 40), name, _load_font(20, bold=True), WHITE)
    y = y1 + 48
    fm = _load_font(15, mono=True)
    for tag, fname, ftype in fields:
        tag_color = ROSE if 'PK' in tag else (INDIGO if 'FK' in tag else MUTED)
        if tag:
            d.text((x1 + 10, y), tag, font=_load_font(13, bold=True, mono=True), fill=tag_color)
        d.text((x1 + 52, y), fname, font=fm, fill=NAVY)
        d.text((x2 - 140, y), ftype, font=_load_font(14, mono=True), fill=SLATE)
        y += 23
        if y < y2 - 16:
            d.line([x1 + 8, y - 3, x2 - 8, y - 3], fill=(241, 245, 249), width=1)


def fig_er_diagram():
    img, d = _canvas(1800, 1080, LIGHT_BG)
    _header(d, 1800, 'Figure 4.3: Entity-Relationship (ER) Diagram', 'Six Normalized Relational Tables with Primary Keys, Foreign Keys & Cascading Constraints')

    _er_table(d, [60, 150, 500, 360], 'users', [
        ('PK', 'id', 'INT'),
        ('', 'name', 'VARCHAR(100)'),
        ('UQ', 'email', 'VARCHAR(120)'),
        ('', 'password_hash', 'VARCHAR(255)'),
        ('', 'created_at', 'TIMESTAMPTZ'),
    ], BLUE)

    _er_table(d, [60, 480, 500, 745], 'profiles', [
        ('PK', 'id', 'INT'),
        ('FK', 'user_id (UQ)', 'INT'),
        ('', 'phone', 'VARCHAR(30)'),
        ('', 'location', 'VARCHAR(120)'),
        ('', 'headline', 'VARCHAR(150)'),
        ('', 'linkedin', 'VARCHAR(255)'),
        ('', 'github', 'VARCHAR(255)'),
        ('', 'portfolio', 'VARCHAR(255)'),
    ], TEAL)

    _er_table(d, [650, 150, 1140, 560], 'resumes', [
        ('PK', 'id', 'INT'),
        ('FK', 'user_id', 'INT'),
        ('', 'title', 'VARCHAR(150)'),
        ('', 'target_role', 'VARCHAR(150)'),
        ('', 'template_id', 'VARCHAR(50)'),
        ('', 'accent_color', 'VARCHAR(20)'),
        ('', 'font_family', 'VARCHAR(80)'),
        ('', 'full_name', 'VARCHAR(120)'),
        ('', 'email / phone', 'VARCHAR'),
        ('', 'location', 'VARCHAR(120)'),
        ('', 'linkedin/github', 'VARCHAR(255)'),
        ('', 'portfolio', 'VARCHAR(255)'),
        ('', 'summary', 'TEXT'),
        ('', 'created_at', 'TIMESTAMPTZ'),
        ('', 'updated_at', 'TIMESTAMPTZ'),
    ], INDIGO)

    _er_table(d, [650, 680, 1140, 880], 'job_descriptions', [
        ('PK', 'id', 'INT'),
        ('FK', 'user_id', 'INT'),
        ('', 'title', 'VARCHAR(150)'),
        ('', 'company', 'VARCHAR(150)'),
        ('', 'description_text', 'TEXT'),
        ('', 'created_at', 'TIMESTAMPTZ'),
    ], AMBER)

    _er_table(d, [1290, 150, 1740, 360], 'resume_sections', [
        ('PK', 'id', 'INT'),
        ('FK', 'resume_id', 'INT'),
        ('', 'section_type', 'VARCHAR(50)'),
        ('', 'content_json', 'TEXT (JSON)'),
        ('', 'sort_order', 'INT'),
    ], PURPLE)

    _er_table(d, [1290, 470, 1740, 725], 'ai_suggestions', [
        ('PK', 'id', 'INT'),
        ('FK', 'resume_id', 'INT'),
        ('', 'section_type', 'VARCHAR(50)'),
        ('', 'original_text', 'TEXT'),
        ('', 'suggestion_text', 'TEXT'),
        ('', 'rationale', 'TEXT'),
        ('', 'status', 'VARCHAR(20)'),
        ('', 'created_at', 'TIMESTAMPTZ'),
    ], ROSE)

    # Relationships
    _arrow(d, (280, 360), (280, 480), TEAL, 4, '1 : 1', (42, -10))
    _arrow(d, (500, 245), (650, 245), INDIGO, 4, '1 : N', (0, -28))
    _arrow(d, (410, 360), (650, 745), AMBER, 4, '1 : N', (-20, 10))
    _arrow(d, (1140, 245), (1290, 245), PURPLE, 4, '1 : N', (0, -28))
    _arrow(d, (1140, 430), (1290, 560), ROSE, 4, '1 : N', (10, -26))

    d.rounded_rectangle([60, 955, 1740, 1025], radius=12, fill=WHITE, outline=BORDER, width=2)
    _center_text(d, (60, 955, 1740, 1025), 'Legend:  PK = Primary Key   |   FK = Foreign Key (ON DELETE CASCADE)   |   UQ = Unique Index   |   1:1 = One-to-One   |   1:N = One-to-Many', _load_font(18, bold=True), SLATE)
    return _save(img, 'fig_4_3_er_diagram.png')


def fig_dfd_level0():
    img, d = _canvas(1800, 820, LIGHT_BG)
    _header(d, 1800, 'Figure 4.4: Data Flow Diagram — Level 0 (Context Diagram)', 'External Entities Interacting with the RESUMIFY AI Platform')

    _box(d, [80, 280, 420, 520], 'Student / Job Seeker', ['• Registers & logs in', '• Enters real profile', '• Edits resumes & JDs', '• Downloads PDF/DOCX'], fill=BLUE_BG, outline=BLUE, header_h=44)

    d.ellipse([660, 210, 1140, 610], fill=INDIGO_BG, outline=INDIGO, width=5)
    _center_text(d, (690, 330, 1110, 390), '0.0', _load_font(34, bold=True), INDIGO)
    _center_text(d, (690, 395, 1110, 455), 'RESUMIFY AI', _load_font(32, bold=True), NAVY)
    _center_text(d, (690, 455, 1110, 510), 'Resume Builder & ATS System', _load_font(20), SLATE)

    _box(d, [1380, 170, 1720, 370], 'SQLite / PostgreSQL DB', ['• User accounts & hashes', '• Profiles & resumes', '• Sections, JDs, AI logs'], fill=TEAL_BG, outline=TEAL, header_h=42)
    _box(d, [1380, 450, 1720, 650], 'Google Gemini API', ['(Optional External LLM)', '• Role-grounded prompts', '• Plain-text rewrites'], fill=PURPLE_BG, outline=PURPLE, header_h=42)

    _arrow(d, (420, 345), (670, 345), BLUE, 4, 'Form Input / JD / Actions', (0, -28))
    _arrow(d, (670, 465), (420, 465), GREEN, 4, 'Preview / ATS Score / Files', (0, 14))
    _arrow(d, (1120, 300), (1380, 240), TEAL, 4, 'SQL Writes', (0, -32))
    _arrow(d, (1380, 305), (1130, 365), TEAL, 4, 'Records', (0, 16))
    _arrow(d, (1130, 470), (1380, 515), PURPLE, 4, 'Prompt (HTTPS)', (0, -30), dashed=True)
    _arrow(d, (1380, 585), (1115, 535), PURPLE, 4, 'Suggestion Text', (0, 18), dashed=True)

    return _save(img, 'fig_4_4_dfd_level0.png')


def fig_dfd_level1():
    img, d = _canvas(1800, 1020, LIGHT_BG)
    _header(d, 1800, 'Figure 4.5: Data Flow Diagram — Level 1', 'Internal Process Decomposition and Data Store Interactions')

    _box(d, [50, 400, 270, 600], 'Candidate', ['(External Entity)', 'Browser / Mobile'], fill=BLUE_BG, outline=BLUE, header_h=40)

    procs = [
        (430, 140, '1.0  Auth & Profile', ['Register / Login / CSRF', 'Session & profile update'], INDIGO, INDIGO_BG),
        (430, 340, '2.0  Resume Builder', ['CRUD, validation, theme', 'Auto-save JSON sections'], BLUE, BLUE_BG),
        (430, 540, '3.0  AI Assistant', ['Summary & bullet polish', 'History & accept/reject'], PURPLE, PURPLE_BG),
        (430, 740, '4.0  ATS Analyzer', ['Extract JD keywords', '5-pillar score & gap list'], AMBER, AMBER_BG),
        (980, 740, '5.0  Export Engine', ['ReportLab PDF stream', 'python-docx Word stream'], ROSE, ROSE_BG),
    ]
    for x, y, title, lines, col, bg in procs:
        _box(d, [x, y, x + 360, y + 135], title, lines, fill=bg, outline=col, header_h=40)

    stores = [
        (1340, 145, 'D1: users / profiles', TEAL),
        (1340, 315, 'D2: resumes / sections', BLUE),
        (1340, 485, 'D3: ai_suggestions', PURPLE),
        (1340, 655, 'D4: job_descriptions', AMBER),
    ]
    for x, y, label, col in stores:
        d.rectangle([x, y, x + 380, y + 70], fill=WHITE, outline=col, width=3)
        d.line([x + 14, y, x + 14, y + 70], fill=col, width=3)
        _center_text(d, (x + 16, y, x + 380, y + 70), label, _load_font(20, bold=True), col)

    _arrow(d, (270, 445), (430, 210), INDIGO, 3)
    _arrow(d, (270, 475), (430, 405), BLUE, 3)
    _arrow(d, (270, 515), (430, 605), PURPLE, 3)
    _arrow(d, (270, 550), (430, 800), AMBER, 3)

    _arrow(d, (790, 200), (1340, 180), TEAL, 3, 'Read/Write')
    _arrow(d, (790, 400), (1340, 350), BLUE, 3, 'Persist JSON')
    _arrow(d, (790, 600), (1340, 520), PURPLE, 3, 'Log Suggestion', (30, -24))
    _arrow(d, (790, 780), (1340, 690), AMBER, 3, 'Save JD', (80, -22))
    # Route Read Resume cleanly along the right side to avoid Gemini API box
    d.line([1720, 355, 1765, 355, 1765, 808, 1348, 808], fill=ROSE, width=3)
    d.polygon([(1340, 808), (1356, 800), (1356, 816)], fill=ROSE)
    d.rectangle([1620, 780, 1752, 803], fill=WHITE)
    d.text((1628, 782), 'Read Resume', font=_load_font(16, bold=True), fill=ROSE)
    # Route PDF/DOCX cleanly below 4.0 ATS Analyzer box
    d.line([1160, 875, 1160, 945, 160, 945], fill=ROSE, width=4)
    _arrow(d, (160, 945), (160, 600), ROSE, 4, 'PDF / DOCX Stream', (92, 10), dashed=True)

    _box(d, [865, 485, 1200, 585], 'Gemini API (Optional)', ['Fallback: Rule Engine'], fill=PURPLE_BG, outline=PURPLE, header_h=34)
    _arrow(d, (790, 560), (865, 540), PURPLE, 2, dashed=True)

    return _save(img, 'fig_4_5_dfd_level1.png')


def fig_use_case():
    img, d = _canvas(1800, 960, LIGHT_BG)
    _header(d, 1800, 'Figure 4.6: UML Use Case Diagram', 'Actor Interactions and System Boundary for RESUMIFY AI')

    d.rounded_rectangle([390, 130, 1410, 900], radius=24, fill=WHITE, outline=NAVY, width=4)
    _center_text(d, (390, 140, 1410, 185), '<<system>>  RESUMIFY AI Web Platform', _load_font(23, bold=True), NAVY)

    def actor(cx, cy, label):
        d.ellipse([cx - 28, cy - 90, cx + 28, cy - 34], outline=NAVY, width=4, fill=BLUE_BG)
        d.line([cx, cy - 34, cx, cy + 38], fill=NAVY, width=4)
        d.line([cx - 42, cy - 8, cx + 42, cy - 8], fill=NAVY, width=4)
        d.line([cx, cy + 38, cx - 34, cy + 92], fill=NAVY, width=4)
        d.line([cx, cy + 38, cx + 34, cy + 92], fill=NAVY, width=4)
        _center_text(d, (cx - 120, cy + 102, cx + 120, cy + 140), label, _load_font(20, bold=True), NAVY)

    actor(190, 480, 'Student / Job Seeker')
    actor(1610, 520, 'Google Gemini API')

    cases = [
        (560, 230, 860, 300, 'Register / Log In / Log Out', BLUE_BG, BLUE),
        (560, 325, 860, 395, 'Manage Candidate Profile', BLUE_BG, BLUE),
        (560, 420, 860, 490, 'Create / Duplicate / Delete Resume', INDIGO_BG, INDIGO),
        (560, 515, 860, 585, 'Edit Sections & Theme (Live Preview)', INDIGO_BG, INDIGO),
        (560, 610, 860, 680, 'Request AI Summary / Bullet Polish', PURPLE_BG, PURPLE),
        (560, 705, 860, 775, 'Analyze Job Description (ATS Score)', AMBER_BG, AMBER),
        (560, 800, 860, 870, 'Export PDF & Word (DOCX)', ROSE_BG, ROSE),
        (960, 370, 1320, 445, 'View Dashboard Live KPIs', TEAL_BG, TEAL),
        (960, 515, 1320, 590, 'Accept / Edit / Reject Suggestion', PURPLE_BG, PURPLE),
        (960, 660, 1320, 735, 'Manage Saved JD History', AMBER_BG, AMBER),
    ]
    f = _load_font(17, bold=True)
    for x1, y1, x2, y2, label, bg, col in cases:
        d.ellipse([x1, y1, x2, y2], fill=bg, outline=col, width=3)
        _center_text(d, (x1 + 12, y1, x2 - 12, y2), label, f, NAVY)
        if x1 == 560:
            d.line([232, 470, x1, (y1 + y2) // 2], fill=SLATE, width=2)
    d.line([232, 470, 960, 408], fill=SLATE, width=2)
    d.line([860, 645, 960, 555], fill=PURPLE, width=2)
    d.line([860, 740, 960, 698], fill=AMBER, width=2)
    d.line([860, 645, 1565, 520], fill=PURPLE, width=3)
    return _save(img, 'fig_4_6_use_case.png')


def _sequence_diagram(name, title, subtitle, actors, messages):
    img, d = _canvas(1800, 980, LIGHT_BG)
    _header(d, 1800, title, subtitle)
    xs = [160 + i * (1480 // (len(actors) - 1)) for i in range(len(actors))]
    for x, (label, col, bg) in zip(xs, actors):
        _box(d, [x - 120, 130, x + 120, 200], label, [], fill=bg, outline=col, width=3)
        d.text((x - 10, 205), '', fill=col)
        for y in range(205, 910, 22):
            d.line([x, y, x, min(y + 12, 910)], fill=BORDER, width=3)
    y = 255
    step = 630 // max(len(messages), 1)
    for src, dst, text, col, dashed in messages:
        _arrow(d, (xs[src], y), (xs[dst], y), col, 3, text, (0, -24), dashed=dashed)
        y += step
    return _save(img, name)


def fig_sequence_save():
    actors = [
        ('Browser / JS', BLUE, BLUE_BG),
        ('Flask Route', INDIGO, INDIGO_BG),
        ('resume_service', TEAL, TEAL_BG),
        ('SQLAlchemy DB', GREEN, GREEN_BG),
        ('ats_service', AMBER, AMBER_BG),
    ]
    msgs = [
        (0, 0, 'User types -> live canvas updates', BLUE, False),
        (0, 1, 'POST /resume/<id>/update (JSON + X-CSRFToken)', INDIGO, False),
        (1, 2, 'validate_sections_payload() & clean_url()', TEAL, False),
        (2, 1, 'Normalized dict (no corruption)', TEAL, True),
        (1, 3, 'UPDATE resumes + replace resume_sections', GREEN, False),
        (3, 1, 'COMMIT transaction & reload record', GREEN, True),
        (1, 4, 'evaluate_resume_ats(fresh_data)', AMBER, False),
        (4, 1, 'Score (0-100) + category breakdown', AMBER, True),
        (1, 0, '200 OK {status, resume, ats}', GREEN, True),
    ]
    return _sequence_diagram(
        'fig_4_7_sequence_save.png',
        'Figure 4.7: Sequence Diagram — Auto-Save & Live ATS Update',
        'End-to-End Flow from Keystroke to Database Persistence and Score Refresh',
        actors,
        msgs,
    )


def fig_sequence_ai_pdf():
    actors = [
        ('Candidate', BLUE, BLUE_BG),
        ('builder.js', INDIGO, INDIGO_BG),
        ('ai_bp / resume_bp', TEAL, TEAL_BG),
        ('Gemini / Export', PURPLE, PURPLE_BG),
        ('Database', GREEN, GREEN_BG),
    ]
    msgs = [
        (0, 1, 'Click "AI Polish" on Summary / Bullet', BLUE, False),
        (1, 2, 'POST /api/resume/<id>/ai/summary (+ live skills)', INDIGO, False),
        (2, 3, 'Call Gemini API or offline rule engine', PURPLE, False),
        (3, 2, 'Fact-grounded plain-text suggestion', PURPLE, True),
        (2, 4, 'INSERT ai_suggestions (status=pending)', GREEN, False),
        (2, 1, 'Return suggestion_id, source, rationale', TEAL, True),
        (0, 1, 'Review & click "Apply to Resume"', BLUE, False),
        (1, 2, 'POST .../suggestion/<sid>/status (accepted)', INDIGO, False),
        (1, 2, 'GET /resume/<id>/export/pdf -> BytesIO stream', ROSE, False),
    ]
    return _sequence_diagram(
        'fig_4_8_sequence_ai_pdf.png',
        'Figure 4.8: Sequence Diagram — AI Suggestion Review & PDF Export',
        'Human-in-the-Loop Suggestion Approval and In-Memory Document Streaming',
        actors,
        msgs,
    )


def fig_workflow():
    img, d = _canvas(1800, 900, LIGHT_BG)
    _header(d, 1800, 'Figure 4.9: End-to-End User Journey Flowchart', 'Complete Lifecycle from Fresh Registration to Verified PDF / Word Export')

    nodes_top = [
        (60, 210, '1. Register / Login', ['Validated email & pw', 'CSRF protected'], BLUE, BLUE_BG),
        (405, 210, '2. Fresh Dashboard', ['0 predefined resumes', 'Live DB KPIs'], TEAL, TEAL_BG),
        (750, 210, '3. Create Resume', ['Title, role, layout', 'User profile only'], INDIGO, INDIGO_BG),
        (1095, 210, '4. Live Builder', ['8 section tabs', 'Auto-save + preview'], BLUE, BLUE_BG),
        (1440, 210, '5. AI Assist', ['Optional polish', 'Accept / discard'], PURPLE, PURPLE_BG),
    ]
    for x, y, t, ls, col, bg in nodes_top:
        _box(d, [x, y, x + 290, y + 145], t, ls, fill=bg, outline=col, header_h=40)
    for i in range(4):
        _arrow(d, (nodes_top[i][0] + 290, 282), (nodes_top[i + 1][0], 282), SLATE, 4)

    nodes_bot = [
        (1440, 520, '6. ATS & JD Scan', ['Paste real JD', '0-100 rubric score'], AMBER, AMBER_BG),
        (1095, 520, '7. Fix Gaps', ['Add real skills', 'Strong action verbs'], TEAL, TEAL_BG),
        (750, 520, '8. Style & Theme', ['Classic/Modern/Min', 'Color & typography'], INDIGO, INDIGO_BG),
        (405, 520, '9. Final Preview', ['HTML print preview', 'Responsive paper'], BLUE, BLUE_BG),
        (60, 520, '10. Export Files', ['PDF (ReportLab)', 'DOCX (python-docx)'], ROSE, ROSE_BG),
    ]
    for x, y, t, ls, col, bg in nodes_bot:
        _box(d, [x, y, x + 290, y + 145], t, ls, fill=bg, outline=col, header_h=40)
    _arrow(d, (1585, 355), (1585, 520), PURPLE, 4)
    for i in range(4):
        _arrow(d, (nodes_bot[i][0], 592), (nodes_bot[i + 1][0] + 290, 592), SLATE, 4)

    d.rounded_rectangle([60, 740, 1730, 825], radius=14, fill=GREEN_BG, outline=GREEN, width=3)
    _center_text(d, (60, 740, 1730, 825), 'Zero-Preset Guarantee: No fake names, colleges, skills, or sample metrics are ever inserted into a user account.', _load_font(22, bold=True), GREEN)
    return _save(img, 'fig_4_9_user_workflow.png')


def fig_responsive_wireframes():
    img, d = _canvas(1800, 960, LIGHT_BG)
    _header(d, 1800, 'Figure 4.10: Responsive UI Layout Wireframes', 'Adaptive Breakpoints Across Mobile (375px), Tablet (768px), and Desktop (1280px)')

    # Mobile
    d.rounded_rectangle([70, 145, 390, 880], radius=28, fill=WHITE, outline=NAVY, width=5)
    d.rectangle([90, 175, 370, 225], fill=NAVY)
    _center_text(d, (90, 175, 370, 225), 'Navbar + Menu', _load_font(17, bold=True), WHITE)
    d.rounded_rectangle([95, 240, 365, 305], radius=8, fill=LIGHT_BG, outline=BORDER, width=2)
    _center_text(d, (95, 240, 365, 305), 'Static Toolbar (PDF/Save)', _load_font(14, bold=True), SLATE)
    d.rounded_rectangle([95, 320, 225, 370], radius=8, fill=INDIGO)
    _center_text(d, (95, 320, 225, 370), 'Edit Form', _load_font(15, bold=True), WHITE)
    d.rounded_rectangle([235, 320, 365, 370], radius=8, fill=LIGHT_BG, outline=BORDER, width=2)
    _center_text(d, (235, 320, 365, 370), 'Preview', _load_font(15, bold=True), SLATE)
    d.rounded_rectangle([95, 385, 365, 470], radius=8, fill=BLUE_BG, outline=BLUE, width=2)
    _center_text(d, (95, 385, 365, 470), 'Wrapped Section Pills', _load_font(15), BLUE)
    d.rounded_rectangle([95, 488, 365, 810], radius=10, fill=LIGHT_BG, outline=BORDER, width=2)
    _center_text(d, (95, 488, 365, 810), 'Full-Width Form Cards\n(16px inputs, no iOS zoom)', _load_font(16), SLATE)
    _center_text(d, (70, 895, 390, 935), 'Mobile  (< 576px)', _load_font(22, bold=True), NAVY)

    # Tablet
    d.rounded_rectangle([460, 145, 920, 880], radius=22, fill=WHITE, outline=NAVY, width=5)
    d.rectangle([480, 170, 900, 222], fill=NAVY)
    _center_text(d, (480, 170, 900, 222), 'Responsive Navbar + Collapse', _load_font(18, bold=True), WHITE)
    d.rounded_rectangle([485, 240, 895, 305], radius=8, fill=LIGHT_BG, outline=BORDER, width=2)
    _center_text(d, (485, 240, 895, 305), 'Toolbar: Title, ATS Pill, PDF, Save, Word', _load_font(15, bold=True), SLATE)
    d.rounded_rectangle([485, 322, 685, 372], radius=8, fill=LIGHT_BG, outline=BORDER, width=2)
    _center_text(d, (485, 322, 685, 372), 'Edit Form', _load_font(16, bold=True), SLATE)
    d.rounded_rectangle([695, 322, 895, 372], radius=8, fill=INDIGO)
    _center_text(d, (695, 322, 895, 372), 'Live Preview', _load_font(16, bold=True), WHITE)
    d.rounded_rectangle([485, 390, 895, 845], radius=12, fill=WHITE, outline=BLUE, width=2)
    _center_text(d, (485, 390, 895, 845), 'Scaled Resume Paper\n(26px / 24px padding, wrapping rows)', _load_font(18), SLATE)
    _center_text(d, (460, 895, 920, 935), 'Tablet  (576px – 991px)', _load_font(22, bold=True), NAVY)

    # Desktop
    d.rounded_rectangle([990, 145, 1730, 880], radius=16, fill=WHITE, outline=NAVY, width=5)
    d.rectangle([1008, 165, 1712, 215], fill=NAVY)
    _center_text(d, (1008, 165, 1712, 215), 'Glassmorphism Navbar (Brand • Home • Dashboard • New • Profile • Logout)', _load_font(17, bold=True), WHITE)
    d.rectangle([1008, 222, 1712, 278], fill=LIGHT_BG, outline=BORDER, width=2)
    _center_text(d, (1008, 222, 1712, 278), 'Sticky Toolbar (dynamic --nav-height) + Zoom + ATS Pill + PDF/Save/Word', _load_font(16, bold=True), SLATE)
    d.rounded_rectangle([1018, 295, 1310, 855], radius=12, fill=BLUE_BG, outline=BLUE, width=3)
    _center_text(d, (1018, 305, 1310, 350), 'Left Panel (col-lg-5)', _load_font(18, bold=True), BLUE)
    _center_text(d, (1018, 420, 1310, 720), 'Wrapped 8 Tabs\nIndependent Scroll\nFull-width Skills\nAI History Panel', _load_font(17), SLATE)
    d.rounded_rectangle([1330, 295, 1702, 855], radius=12, fill=WHITE, outline=INDIGO, width=3)
    _center_text(d, (1330, 305, 1702, 350), 'Right Live Canvas (col-lg-7)', _load_font(18, bold=True), INDIGO)
    d.rectangle([1365, 365, 1667, 830], fill=WHITE, outline=BORDER, width=2)
    _center_text(d, (1365, 365, 1667, 830), 'A4 Resume Paper\nLive Sync Render\nTheme / Font / Color\nZoom 60% – 140%', _load_font(18), SLATE)
    _center_text(d, (990, 895, 1730, 935), 'Desktop Split-Screen  (>= 992px)', _load_font(22, bold=True), NAVY)

    return _save(img, 'fig_4_10_responsive_wireframes.png')


def fig_ats_weights():
    img, d = _canvas(1800, 860, LIGHT_BG)
    _header(d, 1800, 'Figure 7.1: ATS Readiness Scoring Weight Distribution (100 Points)', 'Transparent 5-Pillar Heuristic Rubric Evaluated Server-Side')

    cats = [
        ('Keyword Coverage\n(JD or Tech Stack)', 30, BLUE),
        ('Required Sections\n(Contact, Edu, Skills, Exp/Proj)', 25, INDIGO),
        ('Content Clarity\n(Action Verbs & Pronouns)', 20, TEAL),
        ('Consistency & Links\n(Summary & Profile URLs)', 15, AMBER),
        ('Clean Formatting\n(Single-Column Linear)', 10, GREEN),
    ]

    # Left: Donut Chart
    cx, cy, r_out, r_in = 480, 480, 260, 125
    start = -90
    for _, val, col in cats:
        extent = val * 3.6
        d.pieslice([cx - r_out, cy - r_out, cx + r_out, cy + r_out], start=start, end=start + extent, fill=col, outline=WHITE, width=5)
        start += extent
    d.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], fill=LIGHT_BG)
    _center_text(d, (cx - 120, cy - 45, cx + 120, cy + 5), '100', _load_font(56, bold=True), NAVY)
    _center_text(d, (cx - 120, cy + 12, cx + 120, cy + 52), 'TOTAL PTS', _load_font(20, bold=True), MUTED)

    # Right: Horizontal Bar Breakdown
    bx, by, bw = 880, 220, 760
    for label, val, col in cats:
        d.text((bx, by), label.replace('\n', ' '), font=_load_font(20, bold=True), fill=NAVY)
        d.rounded_rectangle([bx, by + 34, bx + bw, by + 76], radius=10, fill=(226, 232, 240))
        d.rounded_rectangle([bx, by + 34, bx + int(bw * (val / 35)), by + 76], radius=10, fill=col)
        d.text((bx + int(bw * (val / 35)) + 16, by + 40), f'{val} pts ({val}%)', font=_load_font(20, bold=True), fill=col)
        by += 116
    return _save(img, 'fig_7_1_ats_weights.png')


def fig_code_distribution(layer_stats):
    img, d = _canvas(1800, 860, LIGHT_BG)
    _header(d, 1800, 'Figure 7.2: Codebase Size Distribution by Architectural Layer', 'Verified Exact Line Counts from Live Repository (Excluding Virtual Env & Assets)')

    max_val = max(v for _, v, _ in layer_stats) or 1
    x0, y0, chart_w, chart_h = 180, 190, 1460, 490
    d.line([x0, y0 + chart_h, x0 + chart_w, y0 + chart_h], fill=NAVY, width=4)
    d.line([x0, y0, x0, y0 + chart_h], fill=NAVY, width=4)

    for g in range(5):
        gy = y0 + chart_h - int(chart_h * (g / 4))
        d.line([x0, gy, x0 + chart_w, gy], fill=(226, 232, 240), width=2)
        gv = int(max_val * (g / 4))
        d.text((x0 - 88, gy - 12), str(gv), font=_load_font(18), fill=MUTED)

    bar_slot = chart_w // len(layer_stats)
    bw = int(bar_slot * 0.56)
    for i, (label, val, col) in enumerate(layer_stats):
        bx = x0 + i * bar_slot + (bar_slot - bw) // 2
        bh = int(chart_h * (val / max_val) * 0.92)
        by = y0 + chart_h - bh
        d.rounded_rectangle([bx, by, bx + bw, y0 + chart_h], radius=10, fill=col)
        _center_text(d, (bx - 20, by - 40, bx + bw + 20, by - 6), f'{val} LOC', _load_font(20, bold=True), col)
        _center_text(d, (bx - 30, y0 + chart_h + 18, bx + bw + 30, y0 + chart_h + 80), label, _load_font(18, bold=True), NAVY)

    total = sum(v for _, v, _ in layer_stats)
    _center_text(d, (180, 775, 1640, 825), f'Total Verified Application & Test Source Lines: {total:,} LOC', _load_font(22, bold=True), SLATE)
    return _save(img, 'fig_7_2_code_distribution.png')


def generate_all(layer_stats):
    paths = [
        fig_architecture(),
        fig_blueprints(),
        fig_er_diagram(),
        fig_dfd_level0(),
        fig_dfd_level1(),
        fig_use_case(),
        fig_sequence_save(),
        fig_sequence_ai_pdf(),
        fig_workflow(),
        fig_responsive_wireframes(),
        fig_ats_weights(),
        fig_code_distribution(layer_stats),
    ]
    return paths


if __name__ == '__main__':
    print('Run via scripts/build_full_report.py')
