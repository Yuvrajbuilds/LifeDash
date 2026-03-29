# ◈ Life Dashboard

A full-stack personal productivity web app — task manager + expense tracker + analytics dashboard — built with **Python Flask**.

---

## Features

| Feature | Details |
|---|---|
| 🔐 Auth | Register / login / logout with hashed passwords (Werkzeug PBKDF2) |
| ✅ Tasks | Add, edit, delete, mark complete. Filter by status & priority |
| 💰 Expenses | Add, edit, delete. Filter by category |
| 📊 Charts | Monthly bar chart + category doughnut chart (Chart.js) |
| 🌙 Dark Mode | Toggle persisted to DB per user |
| 📱 Responsive | Mobile-friendly sidebar |
| 🔒 Secure | Session-based auth, CSRF-safe forms, no plain-text passwords |

---

## Local Setup

```bash
# 1. Create & activate virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python app.py
```

Visit **http://localhost:5000** — register an account and start tracking!

---

## Project Structure

```
life-dashboard/
├── app.py                  # App factory + entry point
├── extensions.py           # db & login_manager (avoids circular imports)
├── context_processors.py   # Injects `now` into all templates
├── requirements.txt
├── vercel.json             # Vercel deployment config
│
├── models/
│   └── __init__.py         # User, Task, Expense SQLAlchemy models
│
├── routes/
│   ├── auth.py             # /login  /register  /logout  /toggle-dark-mode
│   ├── dashboard.py        # /dashboard  (summary + charts)
│   ├── tasks.py            # /tasks  CRUD + AJAX toggle
│   └── expenses.py         # /expenses  CRUD
│
├── templates/
│   ├── base.html           # Shell: sidebar, topbar, flash messages
│   ├── auth/
│   │   ├── login.html
│   │   └── register.html
│   ├── dashboard/
│   │   └── index.html      # Cards + quick-add forms + charts + recent lists
│   ├── tasks/
│   │   └── index.html      # Full task list + edit modal
│   └── expenses/
│       └── index.html      # Expense table + edit modal
│
└── static/
    ├── css/style.css       # Full design system (light + dark)
    └── js/
        ├── main.js         # Sidebar, dark mode, modals, AJAX toggle
        └── charts.js       # Chart.js bar + doughnut charts
```

---

## Deploying to Vercel

> **Note:** Vercel's Python runtime supports stateless functions. SQLite works for demos but the database resets on each deploy. For persistent data, swap `SQLALCHEMY_DATABASE_URI` for a hosted Postgres (e.g. Neon, Supabase, Railway).

### Steps

1. Push this folder to a **GitHub repo**
2. Go to [vercel.com](https://vercel.com) → **New Project** → Import your repo
3. Vercel auto-detects `vercel.json` — no extra config needed
4. Add **Environment Variables** in Vercel dashboard:
   - `SECRET_KEY` → any long random string
   - `DATABASE_URL` → your Postgres connection string (recommended)
5. Click **Deploy** ✓

### Quick Postgres swap (recommended for Vercel)

```bash
pip install psycopg2-binary
```

Set `DATABASE_URL` to:
```
postgresql://user:password@host:5432/dbname
```

The app reads `DATABASE_URL` from environment automatically — no code changes needed.

---

## Security Notes

- Passwords hashed with **Werkzeug** `generate_password_hash` (PBKDF2-HMAC-SHA256)
- Flask-Login handles session management + `@login_required` protection
- All DB queries scoped to `current_user.id` — users can't access each other's data
- Change `SECRET_KEY` to a strong random value in production

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.10+, Flask 3, Flask-SQLAlchemy, Flask-Login |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Frontend | Jinja2, HTML5, CSS3 (custom design system), Vanilla JS |
| Charts | Chart.js v4 |
| Fonts | Syne (display) + DM Sans (body) via Google Fonts |
| Hosting | Vercel (Python serverless) |
