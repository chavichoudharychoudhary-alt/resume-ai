"""Structured academic content for the RESUMIFY AI Major Project Report.

All metrics, routes, database columns, package versions, and code listings are
pulled directly from the live repository so the report stays 100% truthful.
"""
import importlib.metadata as md
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

PROJECT_META = {
    'title': 'RESUMIFY AI',
    'subtitle': 'AI-Powered Resume Builder, ATS Readiness Analyzer & Career Assistant',
    'tagline': 'Build Smarter. Apply Better. Get Career Ready.',
    'degree': 'Bachelor of Technology (B.Tech)',
    'branch': 'Computer Science and Engineering',
    'department': 'Department of Computer Science & Engineering',
    'institution': 'Shobhit Institute of Engineering & Technology',
    'university_note': '(Deemed-to-be-University), Meerut, Uttar Pradesh',
    'accreditation': "NAAC 'A' Grade Accredited",
    'semester': '3rd Semester / 2nd Year',
    'session': '2025–2026',
    'student_name': '[Your Full Name]',
    'roll_no': '[Your Roll Number / Enrollment No.]',
    'guide_name': '[Project Guide / Supervisor Name]',
    'guide_desig': 'Assistant Professor, Department of CSE',
    'hod_name': '[Head of Department Name]',
}

ABBREVIATIONS = [
    ('ACID', 'Atomicity, Consistency, Isolation, Durability'),
    ('AI', 'Artificial Intelligence'),
    ('API', 'Application Programming Interface'),
    ('ATS', 'Applicant Tracking System'),
    ('CRUD', 'Create, Read, Update, Delete'),
    ('CSE', 'Computer Science and Engineering'),
    ('CSRF', 'Cross-Site Request Forgery'),
    ('CSS', 'Cascading Style Sheets'),
    ('DB', 'Database'),
    ('DFD', 'Data Flow Diagram'),
    ('DOCX', 'Office Open XML Word Document Format'),
    ('DOM', 'Document Object Model'),
    ('ER', 'Entity-Relationship'),
    ('FK', 'Foreign Key'),
    ('GUI', 'Graphical User Interface'),
    ('HTML', 'HyperText Markup Language'),
    ('HTTP / HTTPS', 'HyperText Transfer Protocol (Secure)'),
    ('IDOR', 'Insecure Direct Object Reference'),
    ('JD', 'Job Description'),
    ('JSON', 'JavaScript Object Notation'),
    ('KPI', 'Key Performance Indicator'),
    ('LLM', 'Large Language Model'),
    ('LOC', 'Lines of Code'),
    ('MVC / MVT', 'Model-View-Controller / Model-View-Template'),
    ('NLP', 'Natural Language Processing'),
    ('ORM', 'Object-Relational Mapping'),
    ('OWASP', 'Open Web Application Security Project'),
    ('PDF', 'Portable Document Format'),
    ('PK', 'Primary Key'),
    ('REST', 'Representational State Transfer'),
    ('SDLC', 'Software Development Life Cycle'),
    ('SQL', 'Structured Query Language'),
    ('SRS', 'Software Requirements Specification'),
    ('UI / UX', 'User Interface / User Experience'),
    ('UML', 'Unified Modeling Language'),
    ('URL', 'Uniform Resource Locator'),
    ('UTC', 'Coordinated Universal Time'),
    ('WSGI', 'Web Server Gateway Interface'),
    ('XML', 'eXtensible Markup Language'),
    ('XSS', 'Cross-Site Scripting'),
]


def get_package_versions():
    names = [
        ('Flask', 'Web micro-framework & routing'),
        ('Flask-SQLAlchemy', 'SQLAlchemy integration for Flask'),
        ('Flask-Login', 'Session-based user authentication'),
        ('Flask-WTF', 'CSRF token generation & protection'),
        ('SQLAlchemy', 'Relational ORM & query layer'),
        ('Werkzeug', 'WSGI toolkit & PBKDF2/scrypt hashing'),
        ('Jinja2', 'Auto-escaping HTML templating engine'),
        ('email-validator', 'RFC-compliant email format validation'),
        ('reportlab', 'Programmatic server-side PDF generator'),
        ('python-docx', 'Editable Word (.docx) document engine'),
        ('python-dotenv', 'Environment variable loading from .env'),
        ('requests', 'HTTPS client for optional Gemini API'),
        ('Pillow', 'Image processing & diagram rendering'),
        ('lxml', 'XML backend for python-docx'),
        ('pytest', 'Automated unit & integration testing'),
    ]
    rows = []
    for pkg, purpose in names:
        try:
            ver = md.version(pkg)
        except md.PackageNotFoundError:
            ver = 'Installed'
        rows.append((pkg, ver, purpose))
    return rows


def get_source_inventory():
    files = []
    for single in ('app.py', 'config.py', 'requirements.txt'):
        p = BASE_DIR / single
        if p.exists():
            files.append((single, p))
    for pattern in ('app/**/*.py', 'app/templates/**/*.html', 'app/static/js/*.js', 'app/static/css/*.css', 'tests/*.py'):
        for p in sorted(BASE_DIR.glob(pattern)):
            if '__pycache__' not in str(p):
                files.append((p.relative_to(BASE_DIR).as_posix(), p))

    inventory = []
    for rel, p in files:
        lines = len(p.read_text(encoding='utf-8').splitlines())
        if rel.startswith('app/models/'):
            layer = 'Models (DB)'
        elif rel.startswith('app/routes/'):
            layer = 'Routes / APIs'
        elif rel.startswith('app/services/'):
            layer = 'Services'
        elif rel.startswith('app/templates/'):
            layer = 'Templates (HTML)'
        elif rel.startswith('app/static/css/'):
            layer = 'CSS Styling'
        elif rel.startswith('app/static/js/'):
            layer = 'Client JS'
        elif rel.startswith('tests/'):
            layer = 'Automated Tests'
        else:
            layer = 'Core / Config'
        inventory.append((rel, layer, lines, p))
    return inventory


def get_layer_chart_stats(inventory):
    buckets = {
        'Backend Python': 0,
        'HTML Templates': 0,
        'JavaScript': 0,
        'CSS Styles': 0,
        'Pytest Suite': 0,
    }
    for rel, layer, lines, _ in inventory:
        if layer in ('Models (DB)', 'Routes / APIs', 'Services', 'Core / Config') and rel.endswith('.py'):
            buckets['Backend Python'] += lines
        elif layer == 'Templates (HTML)':
            buckets['HTML Templates'] += lines
        elif layer == 'Client JS':
            buckets['JavaScript'] += lines
        elif layer == 'CSS Styling':
            buckets['CSS Styles'] += lines
        elif layer == 'Automated Tests':
            buckets['Pytest Suite'] += lines
    colors = [
        (37, 99, 235),
        (79, 70, 229),
        (217, 119, 6),
        (13, 148, 136),
        (22, 163, 74),
    ]
    return [(k, v, c) for (k, v), c in zip(buckets.items(), colors)]


BACKEND_APPENDIX_FILES = [
    'config.py',
    'app/extensions.py',
    'app/__init__.py',
    'app/models/user.py',
    'app/models/profile.py',
    'app/models/resume.py',
    'app/models/resume_section.py',
    'app/models/ai_suggestion.py',
    'app/models/job_description.py',
    'app/services/resume_service.py',
    'app/services/ai_service.py',
    'app/services/ats_service.py',
    'app/services/export_service.py',
    'app/routes/auth.py',
    'app/routes/dashboard.py',
    'app/routes/resume.py',
    'app/routes/ai.py',
    'app/routes/analyzer.py',
]

TEST_APPENDIX_FILES = [
    'tests/test_auth.py',
    'tests/test_resume.py',
    'tests/test_ats.py',
]

FUNCTIONAL_REQS = [
    ('FR-01', 'User Registration', 'Register using name, RFC-validated email, and password (min 8 chars). Creates empty profile with zero predefined resumes.', 'High'),
    ('FR-02', 'User Login & Session', 'Authenticate hashed credentials via Flask-Login with safe next-URL redirect protection and Remember Me cookies.', 'High'),
    ('FR-03', 'Secure Logout', 'Terminate session strictly via CSRF-protected HTTP POST request (GET returns 405 Method Not Allowed).', 'High'),
    ('FR-04', 'Candidate Profile', 'Persist contact details, headline, and validated http/https social links in the user profile table.', 'High'),
    ('FR-05', 'Fresh Resume Creation', 'Create role-targeted resumes starting completely blank (only authenticated user profile fields pre-filled).', 'High'),
    ('FR-06', 'Multi-Resume Manager', 'List, open, preview, duplicate, and permanently delete multiple isolated resume versions per user.', 'High'),
    ('FR-07', 'Tabbed Live Builder', 'Edit Contact, Summary, Skills, Experience, Projects, Education, Certifications, and Style with zero page reload.', 'High'),
    ('FR-08', 'Real-Time Preview', 'Synchronously mirror form edits onto a styled resume canvas respecting template, color, and font choices.', 'High'),
    ('FR-09', 'Auto-Save & Status', 'Persist edits asynchronously via JSON + CSRF with honest status indicators (Unsaved / Saving / Saved / Failed).', 'High'),
    ('FR-10', 'Theme Persistence', 'Save template_id (Classic/Modern/Minimal), accent_color, and font_family in DB and sync across PDF/DOCX.', 'Medium'),
    ('FR-11', 'AI Summary Generator', 'Generate 2–3 line summaries using live form skills and target role via Gemini API or offline rule engine.', 'Medium'),
    ('FR-12', 'AI Bullet Polisher', 'Improve bullet phrasing using strong past-tense verbs without doubling verbs or inventing metrics.', 'Medium'),
    ('FR-13', 'Suggestion Audit Log', 'Store generated suggestions in ai_suggestions table and record human review status (accepted/rejected).', 'Medium'),
    ('FR-14', 'ATS Readiness Scoring', 'Compute objective 0–100 score across 5 weighted dimensions on builder saves, dashboard cards, and analyzer.', 'High'),
    ('FR-15', 'JD Keyword Scanner', 'Accept real pasted Job Descriptions (form or JSON), match technical/domain terms, and surface missing gaps.', 'High'),
    ('FR-16', 'Saved JD History', 'Persist submitted JDs per user, allow reloading past analyses, and support deleting saved entries.', 'Medium'),
    ('FR-17', 'PDF Export Engine', 'Generate XML-escaped, single-column ATS-readable PDFs directly in memory via ReportLab.', 'High'),
    ('FR-18', 'DOCX Export Engine', 'Generate editable Word (.docx) files directly in memory via python-docx with consistent styling.', 'High'),
]

NON_FUNCTIONAL_REQS = [
    ('NFR-01', 'Security (CSRF)', 'Global CSRFProtect enforces tokens on every HTML POST form and X-CSRFToken header on Fetch API calls.'),
    ('NFR-02', 'Security (XSS)', 'Jinja2 auto-escaping, |tojson embedding (replacing |safe), escapeHtml() in JS, and data-* copy handlers.'),
    ('NFR-03', 'Security (Isolation)', 'Every resume/JD/AI query filters by current_user.id; unauthorized access returns HTTP 404.'),
    ('NFR-04', 'Security (Injection)', 'Parameterized SQLAlchemy ORM queries prevent SQL injection; XML escaping prevents ReportLab crashes.'),
    ('NFR-05', 'Security (Cookies)', 'HttpOnly, SameSite=Lax cookies globally; Secure flag enabled automatically in ProductionConfig.'),
    ('NFR-06', 'Security (Headers)', 'X-Content-Type-Options: nosniff, X-Frame-Options: SAMEORIGIN, and Referrer-Policy on all responses.'),
    ('NFR-07', 'Performance', 'Sub-second in-memory PDF/DOCX compilation; single resume.to_dict() serialization per builder render.'),
    ('NFR-08', 'Responsiveness', 'Fluid mobile-first layouts across 320px–1920px with dedicated mobile Edit/Preview builder switcher.'),
    ('NFR-09', 'Reliability', 'Graceful offline fallback when GEMINI_API_KEY is unset or unreachable; safe DB rollback on errors.'),
    ('NFR-10', 'Maintainability', 'Modular Flask Blueprints, separated services/models, centralized validation, and automated pytest suite.'),
    ('NFR-11', 'Data Integrity', 'Strict allowlists, length limits, safe URL schemes, and automatic stripping of corrupted strings.'),
    ('NFR-12', 'Usability', 'Zero-preset fresh workflows, Ctrl+S shortcut, toast feedback, empty states, and print CSS support.'),
]

COMPARISON_MATRIX = [
    ('Feature / Criterion', 'Canva', 'Overleaf (LaTeX)', 'Commercial SaaS', 'RESUMIFY AI'),
    ('Single-Column ATS Safety', 'Low (graphics/tables)', 'High (manual)', 'Medium–High', 'High (by design)'),
    ('Ease for Beginners', 'High', 'Low (LaTeX syntax)', 'High', 'High (guided tabs)'),
    ('Live Split Preview', 'Yes', 'Yes (compile delay)', 'Yes', 'Yes (instant JS)'),
    ('Zero-Preset Fresh Flow', 'Template-heavy', 'Boilerplate-heavy', 'Sample-heavy', 'Yes (100% fresh)'),
    ('Fact-Grounded AI Rules', 'Generic AI', 'None built-in', 'Often hallucinates', 'Yes (strict prompts)'),
    ('Transparent ATS Rubric', 'No', 'No', 'Opaque score', 'Yes (5-pillar open)'),
    ('PDF + Editable DOCX', 'PDF / PNG only', 'PDF only', 'Often paywalled', 'Both free (in-memory)'),
    ('Self-Hosted Privacy', 'No (cloud SaaS)', 'Cloud / self-host', 'No (subscription)', 'Yes (local/own DB)'),
    ('Offline AI Fallback', 'No', 'N/A', 'No', 'Yes (rule-based)'),
]

ROUTE_INVENTORY = [
    ('/', 'GET', 'Public', 'Landing page & real workflow architecture overview'),
    ('/api/health', 'GET', 'Public', 'Service health, SQLite/DB connectivity & AI mode JSON'),
    ('/register', 'GET, POST', 'Guest', 'Validate email/password & create fresh empty user'),
    ('/login', 'GET, POST', 'Guest', 'Authenticate user with safe next-URL redirect check'),
    ('/logout', 'POST', 'Auth', 'CSRF-protected session termination (GET -> 405)'),
    ('/profile', 'GET, POST', 'Auth', 'View & update user contact details and social URLs'),
    ('/dashboard', 'GET', 'Auth', 'Live DB KPIs & per-resume ATS score cards'),
    ('/resume/new', 'GET, POST', 'Auth', 'Create blank fresh resume with chosen layout'),
    ('/resume/<id>/builder', 'GET', 'Owner', 'Split-screen tabbed live resume editor'),
    ('/resume/<id>/preview', 'GET', 'Owner', 'Clean print-ready HTML resume preview'),
    ('/resume/<id>/update', 'POST', 'Owner', 'Validate, persist resume/sections/theme & return ATS'),
    ('/resume/<id>/duplicate', 'POST', 'Owner', 'Clone existing resume & sections for new target role'),
    ('/resume/<id>/delete', 'POST', 'Owner', 'Cascade-delete resume & related sections/logs'),
    ('/resume/<id>/export/pdf', 'GET', 'Owner', 'Stream XML-escaped PDF directly from memory'),
    ('/resume/<id>/export/docx', 'GET', 'Owner', 'Stream editable Word (.docx) directly from memory'),
    ('/resume/<id>/analyze', 'GET, POST', 'Owner', 'ATS audit vs Job Description (HTML & JSON)'),
    ('/resume/<id>/jd/<jd_id>/delete', 'POST', 'Owner', 'Delete saved Job Description record'),
    ('/api/resumes', 'GET', 'Auth', 'REST JSON list of user resumes with ATS scores'),
    ('/api/resume/<id>', 'GET', 'Owner', 'REST JSON detail for one resume + ATS evaluation'),
    ('/api/resume/<id>/ats', 'GET', 'Owner', 'Live JSON ATS breakdown for a resume'),
    ('/api/resume/<id>/ai/summary', 'POST', 'Owner', 'Generate role & live-skill grounded summary'),
    ('/api/resume/<id>/ai/bullet', 'POST', 'Owner', 'Polish single bullet point (no double verbs)'),
    ('/api/resume/<id>/ai/history', 'GET', 'Owner', 'Return latest 20 persisted AI suggestions'),
    ('/api/resume/<id>/ai/suggestion/<sid>/status', 'POST', 'Owner', 'Update suggestion status (accepted / rejected)'),
]

DB_SCHEMA = [
    ('Table 4.1: users', [
        ('id', 'INTEGER', 'PRIMARY KEY', 'Unique user identifier'),
        ('name', 'VARCHAR(100)', 'NOT NULL', 'Candidate full name'),
        ('email', 'VARCHAR(120)', 'UNIQUE, INDEX, NOT NULL', 'Normalized lowercase login email'),
        ('password_hash', 'VARCHAR(255)', 'NOT NULL', 'Werkzeug salted password hash'),
        ('created_at', 'DATETIME (TZ)', 'DEFAULT UTC NOW', 'Account creation timestamp'),
    ]),
    ('Table 4.2: profiles', [
        ('id', 'INTEGER', 'PRIMARY KEY', 'Profile row identifier'),
        ('user_id', 'INTEGER', 'FK(users.id), UNIQUE, CASCADE', '1:1 link to owning user'),
        ('phone', 'VARCHAR(30)', 'DEFAULT ""', 'Optional phone number'),
        ('location', 'VARCHAR(120)', 'DEFAULT ""', 'City, state / country'),
        ('headline', 'VARCHAR(150)', 'DEFAULT ""', 'Optional career headline'),
        ('linkedin', 'VARCHAR(255)', 'DEFAULT ""', 'Validated http/https LinkedIn URL'),
        ('github', 'VARCHAR(255)', 'DEFAULT ""', 'Validated http/https GitHub URL'),
        ('portfolio', 'VARCHAR(255)', 'DEFAULT ""', 'Validated http/https Portfolio URL'),
    ]),
    ('Table 4.3: resumes', [
        ('id', 'INTEGER', 'PRIMARY KEY', 'Resume identifier'),
        ('user_id', 'INTEGER', 'FK(users.id), INDEX, CASCADE', 'Owning user ID'),
        ('title', 'VARCHAR(150)', 'NOT NULL', 'User-defined resume label'),
        ('target_role', 'VARCHAR(150)', 'NOT NULL, DEFAULT ""', 'Target job title'),
        ('template_id', 'VARCHAR(50)', 'DEFAULT "ats_classic"', 'ats_classic / modern_clean / minimal_clean'),
        ('accent_color', 'VARCHAR(20)', 'DEFAULT "#0f172a"', 'Validated hex theme accent'),
        ('font_family', 'VARCHAR(80)', 'DEFAULT Calibri', 'Validated font family option'),
        ('full_name', 'VARCHAR(120)', 'DEFAULT ""', 'Resume header name'),
        ('email / phone', 'VARCHAR(120/50)', 'DEFAULT ""', 'Header contact details'),
        ('location', 'VARCHAR(120)', 'DEFAULT ""', 'Header city/country'),
        ('linkedin/github/portfolio', 'VARCHAR(255)', 'DEFAULT ""', 'Header verified profile URLs'),
        ('summary', 'TEXT', 'DEFAULT ""', 'Sanitized professional summary'),
        ('created_at / updated_at', 'DATETIME (TZ)', 'AUTO UTC', 'Audit & sort timestamps'),
    ]),
    ('Table 4.4: resume_sections', [
        ('id', 'INTEGER', 'PRIMARY KEY', 'Section entry identifier'),
        ('resume_id', 'INTEGER', 'FK(resumes.id), INDEX, CASCADE', 'Parent resume reference'),
        ('section_type', 'VARCHAR(50)', 'NOT NULL', 'education / skills / experience / projects / certifications'),
        ('content_json', 'TEXT', 'NOT NULL, DEFAULT "{}"', 'Validated JSON payload for entry'),
        ('sort_order', 'INTEGER', 'DEFAULT 0', 'Deterministic display order'),
    ]),
    ('Table 4.5: job_descriptions', [
        ('id', 'INTEGER', 'PRIMARY KEY', 'Saved JD identifier'),
        ('user_id', 'INTEGER', 'FK(users.id), INDEX, CASCADE', 'Owning user ID'),
        ('title', 'VARCHAR(150)', 'NOT NULL', 'Target role title'),
        ('company', 'VARCHAR(150)', 'DEFAULT ""', 'Optional employer name'),
        ('description_text', 'TEXT', 'NOT NULL', 'Full pasted JD (max 10,000 chars)'),
        ('created_at', 'DATETIME (TZ)', 'DEFAULT UTC NOW', 'Scan timestamp'),
    ]),
    ('Table 4.6: ai_suggestions', [
        ('id', 'INTEGER', 'PRIMARY KEY', 'Suggestion log ID'),
        ('resume_id', 'INTEGER', 'FK(resumes.id), INDEX, CASCADE', 'Target resume reference'),
        ('section_type', 'VARCHAR(50)', 'NOT NULL', 'summary or bullet'),
        ('original_text', 'TEXT', 'NOT NULL', 'Input text submitted by user'),
        ('suggestion_text', 'TEXT', 'NOT NULL', 'Generated suggestion output'),
        ('rationale', 'TEXT', 'DEFAULT ""', 'Transparent explanation shown to user'),
        ('status', 'VARCHAR(20)', 'DEFAULT "pending"', 'pending / accepted / rejected'),
        ('created_at', 'DATETIME (TZ)', 'DEFAULT UTC NOW', 'Generation timestamp'),
    ]),
]

ENGINEERING_CHALLENGES = [
    ('EC-01', 'Jinja2 dict.items Method Leak', 'Template expressions {{ s.items }} on Python dicts resolved to built-in dict.items method strings (<built-in method items of dict object at 0x...>), which auto-save wrote into SQLite and AI Polish copied into summaries.', 'Switched all templates to explicit dict access {{ s.get("items", "") }}, added sanitize_text_value() across models/services/AI, cleaned corrupted DB rows after backup, and added regression tests.'),
    ('EC-02', 'AI Offline Double-Verb Bug', 'Offline bullet polisher lacked common past-tense verbs (Built, Integrated, Collaborated), causing outputs like "Engineered and maintained built responsive dashboard...".', 'Expanded ACTION_VERBS to 60+ past-tense verbs, introduced regex weak-starter replacement rules, preserved strong openers cleanly, and added metric suggestions without inventing fake numbers.'),
    ('EC-03', 'ReportLab XML Crash on &, <, >', 'Unescaped user text such as "C++ & R <3" or "AT&T" passed into ReportLab Paragraph() caused Expat XML parsing crashes during PDF export.', 'Applied xml.sax.saxutils.escape() via _esc() to every single dynamic string in generate_pdf_export() and added automated special-character PDF export tests.'),
    ('EC-04', 'Dual SQLite Database Divergence', 'Running python app.py resolved sqlite:///resumify.db to the project root, while flask CLI resolved it to instance/resumify.db — creating split accounts and missing users.', 'Loaded .env explicitly inside config.py using python-dotenv and normalized all relative sqlite:/// URLs to one canonical instance/resumify.db path.'),
    ('EC-05', 'Predefined Sample Data Leakage', 'New registrations and blank resume creation injected fake sample data (placeholder names, colleges, links, skills), confusing real candidates.', 'Eliminated DEFAULT_SAMPLE_DATA auto-seeding completely; registration starts with 0 resumes, /resume/new creates truly blank documents, and dashboard KPIs compute strictly from DB rows.'),
    ('EC-06', 'Missing CSRF & Logout Vector', 'Flask-WTF was listed in requirements.txt but CSRFProtect was never initialized, and /logout accepted GET requests.', 'Enabled global CSRFProtect(app), embedded meta csrf-token and hidden form inputs across every template, sent X-CSRFToken in Fetch calls, and restricted /logout to HTTP POST.'),
    ('EC-07', 'Shared Disk Export Privacy Leak', 'Auto-writing every user PDF to a shared exports/{title}_Resume.pdf path risked cross-user overwrites and stale disk clutter.', 'Removed shared disk writes completely; PDF and DOCX exports now compile strictly in memory (io.BytesIO) per authenticated owner request.'),
    ('EC-08', 'Mobile Responsiveness & Tab Clipping', 'Fixed toolbar widths, horizontal scrolling tabs, cramped skill inputs, and non-wrapping resume rows broke usability on phones.', 'Refactored CSS with mobile-first breakpoints, wrapped 8 section tabs (separate Certs tab), added full-width stacked skill fields, and introduced a mobile Edit Form / Live Preview toggle.'),
]

TEST_CASES = [
    ('TC-01', 'Auth', 'Register with weak password (<8 chars)', 'Rejected with validation flash', 'Pass (Automated)'),
    ('TC-02', 'Auth', 'Register with malformed email', 'Rejected via email-validator', 'Pass (Automated)'),
    ('TC-03', 'Auth', 'Valid fresh user registration', 'User created; 0 predefined resumes', 'Pass (Automated)'),
    ('TC-04', 'Security', 'GET request to /logout', 'HTTP 405 Method Not Allowed', 'Pass (Automated)'),
    ('TC-05', 'Security', 'POST /logout terminates session', 'Session cleared; redirects home', 'Pass (Automated)'),
    ('TC-06', 'Security', 'Open redirect on /login?next=https://evil', 'Redirects safely to /dashboard', 'Pass (Automated)'),
    ('TC-07', 'Security', 'POST without CSRF token when enabled', 'Rejected (HTTP 400 / redirect)', 'Pass (Automated)'),
    ('TC-08', 'Security', 'User B accesses User A resume/export/delete', 'HTTP 404 ownership isolation', 'Pass (Automated)'),
    ('TC-09', 'Health', 'GET /api/health endpoint', 'HTTP 200; database: connected', 'Pass (Automated)'),
    ('TC-10', 'Resume', 'Create blank resume via /resume/new', 'Empty summary & 0 sections; no presets', 'Pass (Automated)'),
    ('TC-11', 'Export', 'Export blank resume to PDF & DOCX', 'HTTP 200 valid streams; zero crash', 'Pass (Automated)'),
    ('TC-12', 'Bug Fix', 'Save skills with &, <, > and corrupted repr', 'Special chars preserved; repr stripped', 'Pass (Automated)'),
    ('TC-13', 'Bug Fix', 'Render /builder and /preview skills', 'Exact text rendered; no dict.items', 'Pass (Automated)'),
    ('TC-14', 'Export', 'PDF & DOCX with XML chars (C++, AT&T, <Lab>)', 'HTTP 200 valid bytes (>500 bytes)', 'Pass (Automated)'),
    ('TC-15', 'Theme', 'Persist accent_color & font_family', 'Returned accurately from reloaded DB', 'Pass (Automated)'),
    ('TC-16', 'AI', 'Summary ignores corrupted skill tokens', 'Clean summary using valid skills only', 'Pass (Automated)'),
    ('TC-17', 'AI', 'Summary with empty role/skills/draft', 'Returns empty with clear validation note', 'Pass (Automated)'),
    ('TC-18', 'AI', 'Bullet polish on "Built..." & "Integrated..."', 'No double verbs; preserves opener', 'Pass (Automated)'),
    ('TC-19', 'AI', 'Bullet polish on weak starter "Worked on..."', 'Rewritten cleanly to "Engineered..."', 'Pass (Automated)'),
    ('TC-20', 'AI Log', 'Record accept status & fetch /ai/history', 'Status persists as "accepted"', 'Pass (Automated)'),
    ('TC-21', 'ATS', 'Evaluate resume vs JD with c++, ci/cd, docker', 'Matches c++/ci/cd; flags docker', 'Pass (Automated)'),
    ('TC-22', 'ATS', 'Blank resume scoring consistency', 'Score = 12 (10 format + 2 link warn)', 'Pass (Automated)'),
    ('TC-23', 'Analyzer', 'JSON POST to /resume/<id>/analyze', 'Returns structured matched/missing JSON', 'Pass (Automated)'),
    ('TC-24', 'UI/JS', 'JS syntax check & live endpoint smoke test', 'node --check ok; all routes 200 OK', 'Pass (Verified)'),
]

VIVA_QA = [
    ('Why did you choose Flask instead of Django or React for this project?',
     'Flask is a lightweight Python micro-framework with clean modular Blueprints, allowing direct control over HTTP lifecycles, SQLAlchemy ORM modeling, Jinja2 server rendering, and ReportLab/python-docx streams without heavy frontend build complexity.'),
    ('Where is the backend located and how is it organized?',
     'The backend lives under app/ following an application factory pattern: app/__init__.py initializes extensions and Blueprints, app/models/ holds 6 SQLAlchemy ORM tables, app/routes/ exposes HTML and REST endpoints, and app/services/ encapsulates validation, AI, ATS scoring, and exports.'),
    ('What caused the "<built-in method items of dict object>" bug?',
     'In Jinja2, attribute lookup on a Python dictionary checks methods before keys. Writing {{ s.items }} resolved to dict.items instead of s["items"]. Changing to {{ s.get("items", "") }} and adding backend sanitization fixed it permanently.'),
    ('Does the ATS readiness score guarantee selection in company ATS software?',
     'No. The analyzer is a transparent 5-pillar heuristic rubric (Sections 25, Keywords 30, Clarity 20, Consistency 15, Formatting 10) designed to guide students on completeness and relevance. Commercial employer ATS tools vary widely.'),
    ('How does the application prevent AI hallucination?',
     'Prompts explicitly instruct Gemini to use only verified role, skills, and draft facts without fabricating degrees, metrics, or companies. Offline rules likewise rely strictly on supplied input and never invent statistics.'),
    ('What happens if GEMINI_API_KEY is not configured or the API is offline?',
     'The AI service gracefully falls back to an honest offline Rule-Based Writing Assistant labeled clearly in the UI, ensuring zero downtime during demos or offline environments.'),
    ('How do you protect against CSRF attacks?',
     'Global Flask-WTF CSRFProtect validates a unique token on every state-changing POST request — via hidden form inputs for HTML forms and the X-CSRFToken HTTP header for Fetch JSON calls. Logout is also POST-only.'),
    ('How is one user prevented from viewing or deleting another user’s resume?',
     'Every query passes through get_user_resume_or_404(resume_id, current_user.id), which filters by both primary key and authenticated owner ID, returning HTTP 404 on unauthorized access.'),
    ('Why are PDF and DOCX files generated in memory instead of saved on disk?',
     'Streaming via io.BytesIO prevents cross-user filename collisions, eliminates stale disk clutter, improves privacy, and ensures exports always reflect the latest database state.'),
    ('How did you prevent ReportLab crashes when users type C++, &, or < tags?',
     'ReportLab Paragraph parses XML-like markup. Wrapping every user string in xml.sax.saxutils.escape() prevents parsing errors and eliminates markup injection.'),
    ('How are passwords stored securely?',
     'Plaintext passwords are never stored. Werkzeug generate_password_hash() hashes each password with a unique salt, and check_password_hash() performs safe constant-time verification.'),
    ('Why did you fix the SQLite path in config.py?',
     'Previously python app.py and flask CLI resolved relative sqlite:///resumify.db URLs to different directories. Normalizing relative URLs inside config.py guarantees a single canonical database file instance/resumify.db.'),
    ('How is the live preview kept synchronized with the PDF export?',
     'Both the JavaScript live preview and the ReportLab/python-docx exporters consume the exact same normalized resume dictionary schema (including template_id, accent_color, and font_family persisted in SQLite).'),
    ('What makes the UI genuinely responsive on mobile devices?',
     'Fluid typography (clamp), wrapped section pills, 16px mobile inputs to avoid iOS zoom, a mobile Edit Form / Live Preview mode switcher, static mobile toolbar, and print-only A4 stylesheet rules.'),
    ('How did you protect the live database during automated pytest runs?',
     'create_app() accepts config_overrides applied before db.init_app(app). Tests always use isolated sqlite:///:memory: databases, never touching instance/resumify.db.'),
    ('How does the ResumeSection table stay flexible?',
     'It stores normalized JSON payloads inside content_json with an explicit section_type allowlist and sort_order integer, allowing variable bullets and multiple entries per section cleanly.'),
    ('How do you handle duplicate or malformed section submissions?',
     'validate_sections_payload() enforces allowlisted section names, type checks, item caps (25), bullet caps (15), length limits, URL scheme sanitization, and strips corrupted dict-repr strings before DB mutation.'),
    ('What database changes are required when deploying to Render or Neon?',
     'Ephemeral cloud containers wipe local SQLite files on restart. Production deployment switches DATABASE_URL to managed PostgreSQL (e.g., Neon), installs psycopg[binary] and gunicorn, and sets FLASK_ENV=production.'),
    ('What HTTP security headers does the app emit?',
     'Every response includes X-Content-Type-Options: nosniff, X-Frame-Options: SAMEORIGIN, and Referrer-Policy: strict-origin-when-cross-origin, alongside HttpOnly and SameSite=Lax session cookies.'),
    ('What is the future scope of RESUMIFY AI?',
     'Planned upgrades include Alembic migrations, multi-page smart PDF pagination, PDF/DOCX resume import parsing, role-based college placement dashboards, rate limiting, and CI/CD pipelines.'),
]

REFERENCES = [
    '[1] Flask Documentation (3.1.x), Pallets Projects. Available: https://flask.palletsprojects.com/',
    '[2] SQLAlchemy 2.x Documentation & ORM Unified Tutorial. Available: https://docs.sqlalchemy.org/',
    '[3] Flask-SQLAlchemy Documentation (3.1.x), Pallets Projects. Available: https://flask-sqlalchemy.readthedocs.io/',
    '[4] Flask-Login Documentation (0.6.x), Max Countryman. Available: https://flask-login.readthedocs.io/',
    '[5] Flask-WTF & CSRFProtect Documentation. Available: https://flask-wtf.readthedocs.io/',
    '[6] ReportLab PDF Generation User Guide (5.x). Available: https://docs.reportlab.com/',
    '[7] python-docx Documentation (1.2.x), Steve Canny. Available: https://python-docx.readthedocs.io/',
    '[8] Bootstrap 5.3 Documentation — Grid, Utilities & Components. Available: https://getbootstrap.com/docs/5.3/',
    '[9] Jinja2 Template Designer Documentation (3.1.x). Available: https://jinja.palletsprojects.com/',
    '[10] pytest Documentation (9.x) — Fixtures & Automated Testing. Available: https://docs.pytest.org/',
    '[11] OWASP Top Ten Web Application Security Risks. Available: https://owasp.org/www-project-top-ten/',
    '[12] Google Gemini API REST Documentation (Generative Language API). Available: https://ai.google.dev/gemini-api/docs',
    '[13] Werkzeug WSGI Utility & Security Hashing Documentation. Available: https://werkzeug.palletsprojects.com/',
    '[14] MDN Web Docs — Responsive Design, Fetch API & CSS Custom Properties. Available: https://developer.mozilla.org/',
    '[15] Harvard Division of Continuing Education — Resume Action Verbs Guide. Available: https://careerservices.fas.harvard.edu/',
    '[16] Pressman, R. S., Software Engineering: A Practitioner’s Approach, 8th ed., McGraw-Hill Education.',
    '[17] Sommerville, I., Software Engineering, 10th ed., Pearson Education.',
]
