# Sports Management Backend

> Production-ready Django REST API scaffold for a Sports Management platform.
> This repository currently contains **only project structure and configuration placeholders** — no business logic, models, or APIs have been implemented yet.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Architecture](#architecture)
- [Folder Structure](#folder-structure)
- [Tech Stack](#tech-stack)
- [Setup Instructions](#setup-instructions)
- [Development Roadmap](#development-roadmap)
- [Future AI Roadmap](#future-ai-roadmap)
- [License](#license)

---

## Project Overview

A modular, scalable backend service that will manage teams, players, matches, venues, and training for a sports organization. Built on **Django + Django REST Framework**, with **JWT authentication**, **Celery** for async work, **PostgreSQL** for persistence, and **Redis** as the message broker / cache.

The project follows **Clean Architecture** principles:

- **Domain layer** → `apps/*/models.py` (future)
- **Application layer** → `apps/*/services.py`, `apps/*/selectors.py` (business logic + read models)
- **Interface layer** → `apps/*/views.py`, `apps/*/serializers.py` (HTTP / API)
- **Infrastructure layer** → `config/settings/*`, `docker/`, Celery

The scaffold is intentionally **feature-free** so that every increment can be built, tested, and reviewed cleanly.

---

## Architecture

```
┌────────────────────────────┐
│        HTTP Clients        │
│  (Admin UI / Mobile / App) │
└──────────────┬─────────────┘
               │ JSON (REST) + JWT
┌──────────────▼─────────────┐
│   Django REST Framework    │   config/urls.py
│   Views + Serializers      │   apps/*/views.py
├────────────────────────────┤
│   Application Services     │   apps/*/services.py   (commands / mutations)
│   Selectors (read side)    │   apps/*/selectors.py  (queries)
│   Permissions              │   apps/*/permissions.py
├────────────────────────────┤
│   Domain / Models          │   apps/*/models.py     (future)
├────────────────────────────┤
│        Celery Workers      │   config/celery.py     (async jobs)
└───────┬────────────┬───────┘
        │            │
  PostgreSQL     Redis (broker/cache)
```

**Key decisions**

- **Separate `apps/` package** keeps each bounded context (users, teams, players, matches, venues, training) isolated and independently testable.
- **Services / Selectors split** enforces Command Query Separation (CQS): mutations live in services, reads live in selectors, and views stay thin.
- **Settings split by environment** (`base` / `local` / `production` / `test`) keeps configuration explicit and safe.
- **Environment variables** are loaded via `python-dotenv`; secrets never live in code.
- **Async-ready**: Celery + Redis wired from day one for notifications, reports, and future AI workloads.

---

## Folder Structure

```
sports-management-backend/
├── apps/                      # Django applications (bounded contexts)
│   ├── common/                #   shared helpers, base classes, utilities
│   ├── users/                 #   authentication, profiles, roles
│   ├── teams/                 #   team management
│   ├── players/               #   player management
│   ├── matches/               #   matches, fixtures, results
│   ├── venues/                #   venues & facilities
│   ├── training/              #   training sessions & drills
│   └── ai/                    #   [FUTURE] AI agents / RAG / integrations
├── config/                    # Django project package
│   ├── settings/
│   │   ├── base.py            #   shared settings
│   │   ├── local.py           #   local development
│   │   ├── production.py      #   production
│   │   └── test.py            #   automated tests
│   ├── urls.py                #   root URL routing
│   ├── asgi.py                #   ASGI entrypoint
│   ├── wsgi.py                #   WSGI entrypoint
│   └── celery.py              #   Celery application
├── docs/                      # Architecture & process documentation
│   ├── architecture.md
│   ├── api-guidelines.md
│   ├── coding-standards.md
│   └── branching-strategy.md
├── docker/                    # Container build files
│   ├── Dockerfile             #   production image
│   ├── Dockerfile.dev         #   development image
│   └── entrypoint.sh          #   container entrypoint
├── requirements/              # Python dependency manifests
│   ├── base.txt
│   ├── dev.txt
│   └── prod.txt
├── scripts/                   # Developer helper scripts
│   ├── start.sh
│   ├── test.sh
│   ├── lint.sh
│   └── format.sh
├── tests/                     # Project-wide test suite
│   ├── __init__.py
│   └── conftest.py
├── .github/workflows/         # CI/CD pipelines (placeholders)
│   ├── ci.yml
│   └── lint.yml
├── .env.example               # Environment template
├── .gitignore
├── .pre-commit-config.yaml    # Git hooks
├── docker-compose.yml         # PostgreSQL + Redis (local infra)
├── pyproject.toml             # Tooling: Ruff, Black, Pytest, Coverage
└── README.md
```

Each Django app contains placeholder modules:

```
apps/<name>/
├── __init__.py       # package marker
├── apps.py           # Django AppConfig
├── admin.py          # admin registrations (future)
├── models.py         # domain models (future)
├── views.py          # DRF views / viewsets (future)
├── serializers.py    # DRF serializers (future)
├── urls.py           # app-level routes (future)
├── services.py       # write-side business logic (future)
├── selectors.py      # read-side queries (future)
├── permissions.py    # custom permissions (future)
└── tests.py          # app tests (future)
```

---

## Tech Stack

| Layer             | Technology                                        |
| ----------------- | ------------------------------------------------- |
| Language          | Python 3.12+                                      |
| Web Framework     | Django + Django REST Framework                    |
| Database          | PostgreSQL 16                                     |
| Cache / Broker    | Redis 7                                           |
| Async tasks       | Celery                                            |
| Authentication    | JWT (djangorestframework-simplejwt)               |
| API Docs          | drf-spectacular (Swagger/OpenAPI)                 |
| Config            | python-dotenv                                     |
| Containerization  | Docker / docker-compose                           |
| Linting / Format  | Ruff, Black                                       |
| Testing           | Pytest, pytest-django, pytest-cov                 |
| Git hooks         | pre-commit                                        |
| CI/CD             | GitHub Actions (placeholders)                     |

### Future integrations (structure prepared only)

- AI Agents · LangChain · RAG · OpenAI · Vector Database

---

## Setup Instructions

> **NOTE:** Steps below are placeholders until dependencies are installed and apps are implemented. All commands assume a Unix-like shell or Git Bash on Windows.

### 1. Prerequisites

- Python 3.12+
- Docker + Docker Compose
- (Recommended) `uv` or a virtual environment tool

### 2. Clone & environment

```bash
git clone <repository-url> sports-management-backend
cd sports-management-backend

# Copy environment template and edit values
cp .env.example .env
```

### 3. Start infrastructure (PostgreSQL + Redis)

```bash
docker compose up -d
```

### 4. Create virtual environment & install dependencies

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements/dev.txt
```

### 5. Apply migrations & run the server

```bash
python manage.py migrate
python manage.py runserver
```

### 6. Run quality gates

```bash
./scripts/format.sh     # Black + Ruff format
./scripts/lint.sh       # Ruff lint
./scripts/test.sh       # Pytest + coverage
pre-commit install      # enable git hooks
```

---

## Development Roadmap

- [ ] **Phase 0 — Scaffold (current)** — project structure, tooling, docs
- [ ] **Phase 1 — Core domain** — User & authentication (JWT), base models
- [ ] **Phase 2 — Teams & Players** — models, serializers, services, APIs
- [ ] **Phase 3 — Matches & Venues** — fixtures, results, venue booking
- [ ] **Phase 4 — Training** — sessions, attendance, analytics
- [ ] **Phase 5 — Async & integrations** — notifications, reports via Celery
- [ ] **Phase 6 — Production hardening** — monitoring, rate limiting, backup
- [ ] **Phase 7 — AI enablement** — see roadmap below

---

## Future AI Roadmap

The project is architected to absorb AI features without rework:

1. **Vector Database** — Redis (existing) can serve as cache/vector store; a dedicated vector DB (e.g., pgvector on the existing PostgreSQL) will be added for RAG.
2. **RAG over domain data** — embed match reports, player notes, training docs; retrieve context for coaches/analysts.
3. **AI Agents (LangChain)** — agents for match analysis, opponent scouting, and player performance insights; orchestrated via Celery background tasks.
4. **OpenAI / LLM providers** — provider-agnostic adapter layer under `apps/ai/` with environment-managed API keys.
5. **Guardrails** — PII-safe handling, rate limits, audit logging for all AI outputs.

> The `apps/ai/` application is scaffolded as a placeholder bounded context so these features can be added incrementally.

---

## License

Distributed under the **MIT License**. See [LICENSE](LICENSE).
