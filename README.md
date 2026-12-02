# ♻️ EcoClean WMS

**A lightweight waste collection and complaint tracking app built with Flask and SQLite.**

Residents can report local waste issues and follow their status. Administrators can manage collection schedules, review reports, update complaint progress, and export records as CSV.

## What it does

| Resident | Administrator |
| --- | --- |
| Sign in and view a dashboard | Review complaint totals and category/area summaries |
| Submit complaints by waste category and location | Update complaint and schedule statuses |
| Track complaint history and progress | Add collection schedules and export complaints to CSV |
| View collection schedules | |

## How the app is organized

```text
Browser → app.py routes → feature modules → SQLite
                  ↓
             Jinja templates
```

- `app.py` is the Flask request hub: it maps URLs to route functions, checks the session role, calls feature helpers, and renders pages.
- `auth.py` checks credentials and seeds demo accounts. Account records and password hashes are stored in SQLite; the HTML login forms live in `templates/`.
- `database.py` creates SQLite connections and initializes the users, complaints, and schedules tables.
- `module1.py` validates and stores complaints and supports complaint lookups and status updates.
- `schedules.py` validates and stores collection schedules and their status changes.
- `admin.py` prepares dashboard statistics, grouped reports, and CSV output.
- `templates/` contains Jinja pages. Most authenticated pages extend `templates/base.html`.
- `tests/` contains pytest tests for route behavior and feature helpers.

For a guided reading path and a small practice exercise, see [LEARNING_GUIDE.md](LEARNING_GUIDE.md).

## Run locally

Requires Python 3.9 or later.

From the repository root:

```bash
python -m venv .venv
```

Activate the environment and install dependencies:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

```bash
python -m pip install -r requirements-dev.txt
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). The app creates `data/ecoclean.db` relative to its working directory and inserts demo accounts on startup.

### Local demo accounts

| Role | Username | Password |
| --- | --- | --- |
| Administrator | `admin` | `admin123` |
| Resident | `diwakar` | `ecoclean` |
| Resident | `dhiya` | `ecoclean` |
| Resident | `toshith` | `ecoclean` |

These are public demo credentials. Render generates a separate administrator password through its Blueprint configuration. The resident demo accounts remain publicly known, so use this deployment for demonstration only; it is not ready for real user records. The app's fallback Flask secret key is for local development only.

## Deploy to Render

The repository includes [`render.yaml`](render.yaml), which configures a Render Python web service, installs `requirements.txt`, and starts the app with Gunicorn. To deploy:

1. Push this repository to GitHub or another Git provider supported by Render.
2. In Render, choose **New → Blueprint** and connect the repository.
3. Review the `ecoclean-wms` service and deploy it. Render generates `SECRET_KEY` and `ADMIN_PASSWORD`; retrieve the generated administrator password from the service's environment settings.
4. After deployment, open the service URL and sign in as `admin` with the generated password.

The Blueprint uses Render's free plan so the app can be brought up without choosing a paid instance. Free services have an ephemeral filesystem: SQLite data can be lost when the service restarts or redeploys. For records that must persist, attach a persistent disk (available on paid services), mount it at `/var/data`, and set `DATABASE_PATH` to `/var/data/ecoclean.db` in the service environment. For multi-instance or production use, move from SQLite to a managed database such as PostgreSQL.

## Run the tests

From the repository root after installing development requirements:

```bash
pytest -q
```

## Project structure

```text
app.py                 # Flask routes and request handling
auth.py                # Login checks and demo account setup
database.py            # SQLite setup and connections
module1.py             # Complaint operations
schedules.py           # Collection schedule operations
admin.py               # Reports and CSV export
requirements.txt       # Runtime dependencies
requirements-dev.txt   # Test and development dependencies
render.yaml            # Render Blueprint configuration
data/                  # SQLite database created at runtime
templates/             # Jinja HTML templates
static/                # Static assets
tests/                 # pytest test suite
```

