# EcoSpark Nexus

**An internal resource-management workspace for EcoSpark Innovations.** EcoSpark Nexus brings equipment records, document storage, staff access and operational activity into one responsive application.

> Status: competition prototype / local deployment baseline. The backend and frontend are implemented as a working foundation. Read **Known limitations** before presenting it as a production enterprise system.

## Problem statement

Equipment, shared files and staff responsibilities can become fragmented across spreadsheets, messages and disconnected folders. That makes availability difficult to verify, returns easy to miss and operational history hard to audit.

## Solution

EcoSpark Nexus provides a central dashboard backed by a relational database and authenticated API. Staff can view equipment and documents; managers can maintain the equipment register and assign assets; administrators control staff creation and sensitive deletion operations.

## Main features

- Responsive dark enterprise interface with EcoSpark visual identity.
- JWT-based sign-in, password hashing and role checks (`admin`, `manager`, `staff`).
- Dashboard metrics calculated from database records, overdue-return count and recent activity.
- Equipment creation, editing, deletion, search, category/status filtering through API, assignment and return endpoints.
- Document upload, metadata listing, download, starring and manager/admin deletion.
- Staff directory and recent activity/audit feed.
- Upload extension allowlist and configurable maximum file size.
- SQLite by default; database URL can be changed for PostgreSQL with an appropriate SQLAlchemy driver.

## Screenshots

Add genuine screenshots after running the application. Suggested captures:

1. `docs/screenshots/login.png` — secure sign-in screen.
2. `docs/screenshots/dashboard.png` — live overview and operational signals.
3. `docs/screenshots/inventory.png` — equipment register.
4. `docs/screenshots/documents.png` — document library.

Do not use mock screenshots or claim that screenshots show features that are not implemented.

## Technology

- Frontend: React, Vite, JavaScript, Recharts, Lucide icons, CSS.
- Backend: Python, FastAPI, SQLAlchemy, Pydantic Settings.
- Database: SQLite by default.
- Authentication: signed JWT access tokens and bcrypt password hashing.
- File storage: local `backend/uploads/` directory.

## Architecture

```text
Browser (React/Vite)
       | HTTP + Bearer JWT
       v
FastAPI REST API  ---- role/permission checks
       |                         |
       v                         v
SQLAlchemy ORM              Local file storage
       |
       v
SQLite database (default; configurable DATABASE_URL)
```

## Folder structure

```text
ecospark-nexus/
├── backend/
│   ├── app/                 # API, models, schemas, auth, configuration
│   ├── tests/               # API smoke test
│   ├── create_admin.py      # interactive first-admin bootstrap
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/main.jsx         # React application and API workflows
│   ├── src/style.css        # responsive visual system
│   ├── index.html
│   └── package.json
├── docs/
│   └── presentation-script.md
└── README.md
```

## Prerequisites

- Python 3.11 or newer (Python 3.13 is also suitable when compatible wheels are available).
- Node.js 20 or newer and npm.
- Windows PowerShell, macOS Terminal or Linux shell.

## Run locally — Windows PowerShell

### 1. Backend

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set `SECRET_KEY` to a long random value. Then create the first administrator interactively:

```powershell
python create_admin.py
```

Start the API:

```powershell
uvicorn app.main:app --reload
```

API health check: `http://localhost:8000/api/health`  
Interactive API documentation: `http://localhost:8000/docs`

### 2. Frontend (second terminal)

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` and sign in using the administrator account created above.

## Run locally — macOS / Linux

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Set a strong `SECRET_KEY` in `.env`, then run:

```bash
python create_admin.py
uvicorn app.main:app --reload
```

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

## Environment configuration

| Variable | Purpose | Default |
|---|---|---|
| `SECRET_KEY` | JWT signing key; replace before use | Development placeholder |
| `DATABASE_URL` | SQLAlchemy database URL | `sqlite:///./ecospark.db` |
| `UPLOAD_DIR` | Uploaded-file directory | `./uploads` |
| `MAX_UPLOAD_MB` | Maximum accepted upload size | `15` |
| `CORS_ORIGINS` | Comma-separated trusted frontend origins | `http://localhost:5173` |

For PostgreSQL, install a compatible PostgreSQL driver (for example `psycopg[binary]`) and set `DATABASE_URL` to the corresponding SQLAlchemy URL. Back up the database and uploaded files together.

## Administrator and roles

Create the initial administrator with `python create_admin.py`; passwords are entered interactively and are not written to the terminal. Additional users are created through the authenticated `POST /api/users` endpoint, which is administrator-only. Never expose the bootstrap script or development API publicly.

- **Admin:** staff creation, equipment creation/edit/deletion, document deletion, assignment and returns.
- **Manager:** equipment creation/editing, document deletion, assignment and returns.
- **Staff:** authenticated read access and document uploads/downloads/starring.

## API overview

| Method | Endpoint | Access |
|---|---|---|
| `POST` | `/api/auth/login` | Public sign-in |
| `GET` | `/api/auth/me` | Authenticated |
| `GET` | `/api/dashboard` | Authenticated |
| `GET`, `POST` | `/api/equipment` | Authenticated / manager or admin for create |
| `PATCH`, `DELETE` | `/api/equipment/{id}` | Manager/admin for edit; admin for delete |
| `POST` | `/api/equipment/{id}/assign` | Manager/admin |
| `POST` | `/api/equipment/{id}/return` | Manager/admin |
| `GET`, `POST` | `/api/documents` | Authenticated |
| `GET` | `/api/documents/{id}/download` | Authenticated |
| `PATCH` | `/api/documents/{id}/star` | Authenticated |
| `DELETE` | `/api/documents/{id}` | Manager/admin |
| `GET`, `POST` | `/api/users` | Authenticated / admin for create |
| `GET` | `/api/activity` | Authenticated |

## Testing

From `backend/` with the virtual environment activated:

```bash
pytest -q
```

The included automated test is a health-endpoint smoke test. It is not a substitute for full security, integration, browser, load or deployment testing. Use `/docs` to exercise protected API routes after creating an admin and obtaining a token.

Frontend production build:

```bash
cd frontend
npm run build
```

The build output is `frontend/dist/`.

## Deployment checklist

1. Use HTTPS and a production ASGI server/reverse proxy.
2. Set a unique high-entropy `SECRET_KEY`; never commit `.env`.
3. Set `CORS_ORIGINS` to the exact deployed frontend origin(s).
4. Use PostgreSQL for multi-user production workloads and add Alembic migrations.
5. Move uploads to private object storage or a protected persistent volume; enforce malware scanning and access policies.
6. Add rate limiting, login throttling, password reset, MFA and session revocation.
7. Configure backups, monitoring, structured logs and retention policies.
8. Run dependency and security scans, full automated tests and a manual authorization review.
9. Build the frontend and serve it from a trusted HTTPS host; configure `VITE_API_URL` at build time if the API is not at `http://localhost:8000/api`.

## GitHub setup

```bash
git init
git add .
git commit -m "Build EcoSpark Nexus resource management system"
git branch -M main
git remote add origin <your-repository-url>
git push -u origin main
```

Ensure `.env`, database files, uploaded company documents and credentials are excluded before pushing.

## Known limitations and next steps

- Folder creation/organization, file renaming, file previews, QR identification, exportable reports and full global search are not implemented yet.
- The interface currently provides an inventory create flow and read table; editing, deletion, assignment and return are available through the API but do not yet have complete UI workflows.
- Staff management currently displays the directory; the UI does not yet expose user creation or role editing.
- The chart visualizes live category totals in a compact form; it is not a historical time-series analytics engine.
- The landing/login environment uses CSS-based layered depth and animated-style lighting; it does not currently use Three.js/WebGL.
- SQLite table creation is automatic for the prototype; production schema evolution should use Alembic migrations.
- File validation uses an extension allowlist and size limit. Production deployments should additionally inspect file signatures, scan for malware, and use private object storage.
- Add pagination, audit actor display, notification preferences, automated overdue reminders, comprehensive tests and accessibility testing before production rollout.

## Credits and project information

Project: **EcoSpark Nexus**  
Organization concept: **EcoSpark Innovations**  
Purpose: Internal equipment, document and staff resource management.  
Version: 1.0.0 prototype baseline.
