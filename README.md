# RESUMIFY AI 🚀
### AI-Powered Resume Builder & Career Assistant
*Build Smarter. Apply Better. Get Career Ready.*

A full-stack web application designed for students and job seekers to build ATS-optimized resumes, receive transparent AI-driven suggestions based strictly on verified candidate facts, analyze job descriptions, and export documents seamlessly to PDF and Word (DOCX).

---

## 🌟 Key Features

1. **Structured Candidate Profile & Multi-Resume Manager:**
   - Create, edit, duplicate, and manage multiple role-specific resume versions.
   - User ownership verification ensuring private, isolated data storage.
2. **Interactive Live Builder & Instant Split Preview:**
   - Real-time updates as you type (Education, Technical Skills, Internships, Projects, Certifications).
   - Switch between ATS-Classic and Modern-Clean templates dynamically.
3. **Responsible AI Writing Assistant:**
   - Summary generator and bullet point polisher.
   - Transformed with Harvard-standard action verbs (*Spearheaded, Architected, Engineered*).
   - Works online via Gemini API and includes an intelligent offline rule-based heuristic engine.
4. **Transparent ATS Readiness & Job Keyword Analyzer:**
   - Scans against target Job Descriptions across 5 weighted categories (0 to 100):
     - Required Sections (25%)
     - Job Keyword Coverage (30%)
     - Content Clarity & Action Verbs (20%)
     - Consistency & Links (15%)
     - Clean ATS Formatting (10%)
5. **Dual Document Export Engine:**
   - **PDF:** Sub-second server-side generation using `ReportLab`.
   - **DOCX:** Editable Word document formatting using `python-docx`.

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Presentation** | HTML5, CSS3, JavaScript, Bootstrap 5, Jinja2 | Responsive UI, dynamic form handlers, live preview |
| **Application** | Python 3.12, Flask, Flask-Login, Werkzeug | Routing, authentication, session isolation, business logic |
| **Data Storage** | SQLite (Dev/Demo) / PostgreSQL (Prod), SQLAlchemy | Relational data persistence with cascading constraints |
| **Document Export** | ReportLab (PDF) & python-docx (Word) | ATS-compliant formatting & file streaming |
| **AI & NLP** | Google Gemini API + Rule-based heuristic engine | Role-targeted summaries & action-verb bullet refinement |
| **Testing** | pytest | Automated unit and integration tests |

---

## 🏗️ 3-Tier Architecture

```
[ PRESENTATION LAYER ]
  HTML5 • CSS3 • JavaScript (ES6+) • Bootstrap 5 • Jinja2
             │
             ▼
[ APPLICATION & AI LAYER ]
  Flask Routes • Authentication • AI Assistant • ATS Heuristics • Export Engine
             │
             ▼
[ DATA & DOCUMENT LAYER ]
  SQLite / PostgreSQL • SQLAlchemy ORM • Private File Streams (PDF / DOCX)
```

---

## 🚀 Quick Setup & Installation Guide

### 1. Clone or Open Project Folder
```bash
cd c:\Users\ADMIN\Desktop\resumify-ai
```

### 2. Activate Virtual Environment
```powershell
# On Windows PowerShell:
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
# .env contains:
SECRET_KEY=resumify-super-secret-key-college-demo-2026
DATABASE_URL=sqlite:///resumify.db
GEMINI_API_KEY=   # (Optional: Add your key or leave blank for offline heuristic engine)
```

### 5. Seed Demo Account (For College Presentation)
```bash
python app.py seed-demo
```
*Creates account with pre-filled projects, experience, and education:*
* **Email:** `demo@resumify.edu`
* **Password:** `college123`

### 6. Run the Application
```bash
python app.py
```
Open your browser at: **`http://127.0.0.1:5000`**

---

## 🧪 Running Automated Tests

Run the test suite with pytest:
```bash
.\venv\Scripts\pytest -v
```
All tests check Authentication, Resume CRUD, PDF/DOCX Export streams, and ATS heuristics.

---

## 🎓 College Viva Highlights & Common Questions

* **Q: Why Flask instead of Django or React?**
  * *A:* Flask is a lightweight micro-framework with minimal overhead, allowing clean modular separation of routes, models, and services without unnecessary bloat. It allows beginner developers to clearly demonstrate the underlying HTTP request-response lifecycle and ORM mapping.
* **Q: Does this guarantee candidate selection in real ATS software?**
  * *A:* No. The checker uses an objective heuristic algorithm evaluating formatting, keyword coverage, and readability to guide students. Real company ATS systems vary widely and do not provide direct pass/fail scores.
* **Q: How does the AI maintain honesty?**
  * *A:* The prompt engineering and rule-based fallbacks strictly constrain outputs to user-provided facts and skills. It is programmed never to invent unmentioned certifications, companies, or degrees.
* **Q: Where are API keys and secrets stored?**
  * *A:* Server-side in `.env` files, loaded via `python-dotenv`. They are never sent to the client browser JavaScript.

---
© 2026 RESUMIFY AI &bull; B.Tech Computer Science and Engineering Project.
