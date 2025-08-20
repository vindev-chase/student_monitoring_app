# Student Monitoring Database (FastAPI)

A production-ready starter implementing:

- FastAPI + SQLAlchemy
- Role-based users (admin, staff, viewer) with login/logout
- CRUD for Students, Subjects, Sections
- Enrollments linking students, subjects, sections
- Search & pagination on list pages
- CSV import endpoints and CLI utilities
- Simple server-rendered UI (Jinja2 + Tailwind CDN)
- Optional Google Sheets sync (e.g., from Google Forms)
- Dockerfile + docker-compose for local Postgres

---

## 1) Quick Start (Local, No Docker)

**Prereqs:** Python 3.11+, `pip`, ideally a running Postgres (or use SQLite).

```bash
# 1. Clone/unzip this project, then:
cd student_monitoring_app

# 2. Create and fill your .env
cp .env.example .env
# edit .env as needed (DATABASE_URL, secrets, etc.)

# 3. Create venv and install deps
python -m venv .venv
source ./.venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 4. Initialize DB tables
python -m app.main --init-db

# 5. Create an admin user
python manage.py create-admin --email admin@example.com --password admin123 --role admin

# 6. Run the app
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 in your browser.
Login with the admin account you created, and explore the Students/Subjects/Sections pages.

---

## 2) Local with Docker Compose

```bash
cd student_monitoring_app
docker compose up --build
```

App: http://127.0.0.1:8000  •  DB: localhost:5432 (postgres/postgres)

If you need to create the admin via a running container:
```bash
docker compose exec app python manage.py create-admin --email admin@example.com --password admin123 --role admin
```

---

## 3) Google Sheets Sync (Optional)

1. Create a Google Cloud project, enable the Sheets API.
2. Create a Service Account, download its JSON credentials to the project root (e.g., `google-service-account.json`).
3. Share your Google Sheet with that service account email.
4. Fill these in `.env`:
   - `GOOGLE_SHEETS_KEYFILE_PATH=./google-service-account.json`
   - `GOOGLE_SHEETS_SPREADSHEET_ID=...`
   - `GOOGLE_SHEETS_WORKSHEET_NAME=FormResponses1`

Run once:
```bash
python manage.py sync-google
```

You can also schedule it in your infra (cron, ECS scheduled task, etc.).

---

## 4) CSV Import (Admin)

### Endpoints
- `POST /api/v1/admin/import/students`  (multipart/form-data: `file` CSV)
- `POST /api/v1/admin/import/subjects`
- `POST /api/v1/admin/import/sections`

CSV headers supported:
- **students**: `student_id,name,email,phone`
- **subjects**: `code,name,units`
- **sections**: `name`

### CLI (handy for bulk imports)
```bash
python manage.py import-csv students --path ./data/students.csv
python manage.py import-csv subjects --path ./data/subjects.csv
python manage.py import-csv sections --path ./data/sections.csv
```

---

## 5) Pagination & Search

- Use the search box on list pages (e.g., Students).
- Query params: `?q=keyword&page=2&size=20`
- Defaults: `page=1`, `size=10`

---

## 6) Role-Based Access

- **admin**: full access (CRUD + imports + sync)
- **staff**: CRUD on core entities
- **viewer**: read-only

Create more users via CLI:
```bash
python manage.py create-admin --email staff@example.com --password staff123 --role staff
```

---

## 7) Deploying to AWS ECS Fargate (High-level)

1. Push the image to ECR:
   ```bash
   aws ecr create-repository --repository-name student-monitoring-app
   # Build & push
   docker build -t student-monitoring-app .
   docker tag student-monitoring-app:latest <acct>.dkr.ecr.<region>.amazonaws.com/student-monitoring-app:latest
   docker push <acct>.dkr.ecr.<region>.amazonaws.com/student-monitoring-app:latest
   ```
2. Create an RDS Postgres instance. Put its SQLAlchemy URL into your Task Definition as `DATABASE_URL`.
3. Create a Task Definition using Fargate with the image from ECR and env vars (SECRET_KEY, DATABASE_URL, etc.).
4. Create a Service (desired count >= 1) with an Application Load Balancer pointing to port 8000.
5. Run a one-off task to initialize DB tables:
   ```bash
   # In your container command for a single run (override):
   python -m app.main --init-db
   # Then create admin:
   python manage.py create-admin --email admin@example.com --password admin123 --role admin
   ```

> Tip: For HTTPS, attach an ACM cert to your ALB listener (443).

---

## 8) Project Structure

```
app/
  api/v1/...
  auth/...
  services/...
  ui/templates/...
  main.py           # FastAPI app + routes registration
  database.py       # Engine & session
  config.py         # Settings
  models.py         # SQLAlchemy models
  schemas.py        # Pydantic schemas
  deps.py           # Dependencies (auth/DB/roles)
manage.py           # CLI (create-admin, import-csv, sync-google)
```

---

## 9) Notes

- For production, consider adding Alembic migrations. This starter creates tables on first run.
- Tailwind is loaded from CDN in templates for convenience—no build step needed.
- If you prefer a SPA frontend later, these APIs are already under `/api/v1/*`.
