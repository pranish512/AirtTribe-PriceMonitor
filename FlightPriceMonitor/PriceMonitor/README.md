# PulseNotify (FlightPriceMonitor)

A flight price monitoring service. Users set price alerts for routes
(e.g. `DEL-BOM`); a background job checks prices every 60 seconds and fires a
notification the moment a target is hit.

Built with **Django + DRF + SimpleJWT**, **Celery + Celery Beat**, **Redis**
(broker) and **PostgreSQL**.

---

## Architecture

```
User sets alert (POST /api/alerts/)  ->  PriceAlert saved to DB
        Celery Beat fires check_prices every 60s
        check_prices  ->  GET /api/flights/price/?route=DEL-BOM  (internal mock feed)
        price <= threshold?  ->  send_notification.delay()   (async)
        NotificationLog written to DB
        GET /api/admin/summary/  ->  admin sees stats
```

Two Celery tasks (`app/tasks.py`):

- **`check_prices`** — scheduled by Celery Beat every 60s. Fetches the current
  price for each active-alert route and fires `send_notification` when a
  threshold is met.
- **`send_notification`** — called with `.delay()` (async). Writes a
  `NotificationLog` and marks the alert `TRIGGERED` so it won't fire again.

---

## Requirements

- Python 3.11+ (developed on 3.14)
- Docker Desktop (for PostgreSQL + Redis)

---

## Setup

```bash
# 1. From the project folder (where manage.py lives)
cd PriceMonitor

# 2. Create + activate a virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows (PowerShell/cmd)
# source .venv/bin/activate   # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create your .env (already provided; copy from the example if needed)
copy .env.example .env        # Windows
# cp .env.example .env        # macOS/Linux

# 5. Start PostgreSQL + Redis
docker compose up -d

# 6. Run migrations
python manage.py migrate

# 7. (optional) create a Django admin superuser
python manage.py createsuperuser
```

---

## Running — three processes

PulseNotify needs three processes running at the same time. Open three
terminals (activate the venv in each):

```bash
# Terminal 1 — web server
python manage.py runserver

# Terminal 2 — Celery worker (processes send_notification)
celery -A PriceMonitor worker --loglevel=info --pool=solo

# Terminal 3 — Celery Beat scheduler (fires check_prices every 60s)
celery -A PriceMonitor beat --loglevel=info
```

> On Windows use `--pool=solo` for the worker (the default prefork pool does
> not run on Windows).

Watch **Terminal 2** for `send_notification` tasks arriving, and **Terminal 3**
for `check_prices` firing every 60 seconds. When a mock price drops below an
alert's threshold, a `NotificationLog` row appears in the database.

---

## Making an admin user

The `/api/admin/summary/` endpoint requires `role = admin`. After registering a
user, promote them from the Django admin (`/admin/` → User profiles) or the shell:

```bash
python manage.py shell -c "from app.models import UserProfile; p=UserProfile.objects.get(user__username='alice'); p.role='admin'; p.save()"
```

---

## Endpoints

| Method | Path                     | Auth      | Purpose                                  |
|--------|--------------------------|-----------|------------------------------------------|
| POST   | `/api/auth/register/`    | Public    | Create user + profile, return JWT        |
| POST   | `/api/auth/login/`       | Public    | Validate credentials, return JWT         |
| POST   | `/api/alerts/`           | JWT       | Create a price alert (user from token)   |
| GET    | `/api/alerts/`           | JWT       | List the logged-in user's alerts only    |
| DELETE | `/api/alerts/<id>/`      | JWT       | Deactivate an alert (status → inactive)  |
| GET    | `/api/flights/price/`    | None      | Internal mock price feed                 |
| GET    | `/api/admin/summary/`    | JWT+Admin | Platform-wide stats (403 for non-admins) |

Send the JWT as `Authorization: Bearer <access>` on protected endpoints.

---

## Tests

```bash
# Against PostgreSQL (Docker must be running):
python manage.py test

# Or without Docker, using a throwaway SQLite DB:
#   PowerShell:
$env:USE_SQLITE=1; python manage.py test
#   bash:
USE_SQLITE=1 python manage.py test
```

The suite covers threshold logic, `NotificationLog` creation, alert scoping,
and the `UserProfile` auto-creation signal.

---

## Settings layout

```
PriceMonitor/settings/
  base.py        # shared config (apps, DRF, JWT, Celery, Beat schedule)
  local.py       # DEBUG=True, local Postgres (USE_SQLITE=1 toggle for tests)
  production.py  # DEBUG=False, prod DB + security hardening
```

Selected via `DJANGO_SETTINGS_MODULE` in `.env` (default
`PriceMonitor.settings.local`). Switch to `PriceMonitor.settings.production`
when deploying.

---

## Postman

Import `postman_collection.json` and run the requests top to bottom. The
register/login requests auto-save the returned `access` token into a collection
variable, so the protected requests work without manual copy-paste.
