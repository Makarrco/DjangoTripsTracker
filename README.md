# Business Trip System

A Django web app for submitting, reviewing, and tracking employee business-trip
applications — with a server-rendered HTML interface for staff and a JSON REST
API for programmatic access, backed by a single Django app (`blog`).

## Stack

- **Python** 3.13
- **Django** 6.0 — models/ORM, URL routing, server-rendered templates, admin site
- **Django REST Framework (DRF)** 3.17 — `@api_view` function-based views and
  `ModelSerializer`s for the JSON API
- **SQLite** (`db.sqlite3`) — default database, zero setup required
- **Django Template Language** — HTML pages (`blog/templates/`), extending a
  shared `base.html`
- Plain **CSS** (`blog/static/css/style.css`) — no frontend framework or build
  step; templates are rendered directly by Django

## Project layout

```
BusinessTripSystem/     # project config: settings.py, urls.py (root routing)
blog/                   # the single Django app containing everything
  models.py             # Application, TripPurpose, Comment, StatusHistory
  views.py              # HTML views + DRF API views + serializers
  forms.py              # ApplicationForm, CommentForm, StatusForm
  admin.py              # Django admin registration for all models
  templates/            # server-rendered HTML pages
  static/css/            # stylesheet
  tests.py              # test suite (models, HTML views, API views)
  migrations/           # schema history
```

## Data model

- **TripPurpose** — a reusable trip purpose/goal (e.g. "Conference",
  "Training"), referenced by applications.
- **Application** — the core business-trip request: `purpose` (FK),
  `description`, `field` (direction/department), `start_date`, `end_date`,
  `importance` (1–5), `email`, `status` (`PENDING` / `APPROVED` / `REJECTED`),
  `created_date`, and a soft-delete flag `is_deleted`.
- **Comment** — free-text comments attached to an `Application`.
- **StatusHistory** — an audit trail recording every `prev → new` status
  transition for an `Application`.

## Functionality

### HTML pages (server-rendered)

| Page | URL | Description |
|---|---|---|
| Dashboard | `/` | Totals: pending / approved / rejected counts |
| Application list | `/business-trips/` | Filter by `status`, search (`q`) across purpose name, field, description, and email |
| New application | `/business-trips/new/` | Create form |
| Application detail | `/business-trips/<id>/` | Full details, comments, status history |
| Edit application | `/business-trips/<id>/edit/` | Update form |
| Delete application | `/business-trips/<id>/delete/` | Confirm-then-delete |
| Change status | `/business-trips/<id>/status/` | Update status, logs a `StatusHistory` entry |
| Add comment | `/business-trips/<id>/comment/` | Comment form |
| Trip purposes | `/trip-purposes/` and `/trip-purposes/<id>/` | List purposes with application counts, and drill into one |
| Admin site | `/admin/` | Full CRUD over all models via Django admin |
| Seed data | `/seed/` | Wipes and repopulates the database with sample purposes/applications/comments/history — for demos and local testing |

Custom 404 page (`blog/views.py::custom_404`) is wired up via `handler404`.

### REST API (JSON, under `/api/business-trips/`)

All API endpoints exclude soft-deleted (`is_deleted=True`) applications.

| Method | URL | Description |
|---|---|---|
| GET, POST | `/api/business-trips/` | List (filter by `status`, search `q`, `sort`) / create |
| GET | `/api/business-trips/<id>/` | Retrieve one |
| PUT | `/api/business-trips/<id>/put/` | Full update |
| PATCH | `/api/business-trips/<id>/patch/` | Partial update |
| DELETE | `/api/business-trips/<id>/delete/` | Soft delete (sets `is_deleted=True`) |
| GET, POST | `/api/business-trips/<id>/comments/` | List / add comments |
| GET | `/api/business-trips/<id>/history/` | Status change history |
| PATCH | `/api/business-trips/<id>/status/` | Change status (also logs history) |
| GET | `/api/business-trips/search/` | Search across purpose name, field, description, email |
| GET | `/api/business-trips/recent/` | 5 most recently created |
| GET | `/api/business-trips/random/` | One random application |
| GET | `/api/business-trips/count/` | Total count + breakdown by status |
| GET | `/api/business-trips/filters/` | Distinct statuses in use |
| GET | `/api/business-trips/<id>/similar/` | Other applications sharing the same status |

Serializers validate that `start_date` isn't in the past and that
`end_date` is after `start_date`.

## Setup

```bash
pip install django djangorestframework
python manage.py migrate
python manage.py runserver
```

Then visit `http://127.0.0.1:8000/` (or `/seed/` first to populate sample
data, and `/admin/` after creating a superuser with
`python manage.py createsuperuser`).

## Tests

```bash
python manage.py test blog
```

`blog/tests.py` covers model `__str__` methods, every HTML view (including
form submissions and redirects), and every REST API endpoint (list/create,
retrieve, full/partial update, soft delete, comments, history, status
changes, search, and the misc listing endpoints).
