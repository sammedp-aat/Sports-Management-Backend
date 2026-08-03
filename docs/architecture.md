# Architecture

## 1. Overview

The Sports Management Backend is a modular Django REST API following
**Clean Architecture** principles. Each domain concern lives in its own
Django app ("bounded context") inside the `apps/` package, and the
`config/` package holds project-level wiring.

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

## 2. Layers

| Layer            | Location                   | Responsibility                                   |
| ---------------- | -------------------------- | ------------------------------------------------ |
| Domain           | `apps/*/models.py`         | Entities, relationships, constraints             |
| Application      | `apps/*/services.py`       | Write-side use cases / business rules            |
| Application      | `apps/*/selectors.py`      | Read-side queries (CQS)                          |
| Interface        | `apps/*/views.py`          | HTTP views / viewsets (thin)                     |
| Interface        | `apps/*/serializers.py`    | Input validation / output representation         |
| Interface        | `apps/*/permissions.py`    | Authorization rules                              |
| Infrastructure   | `config/settings/*`        | Environment configuration                        |
| Infrastructure   | `docker/`, `config/celery.py` | Containers, async task queue                  |

## 3. Bounded contexts

| App       | Purpose                                              |
| --------- | ---------------------------------------------------- |
| common    | Shared base classes, mixins, utilities               |
| users     | Authentication (JWT), profiles, roles                |
| teams     | Team management                                      |
| players   | Player management, performance records               |
| matches   | Fixtures, schedules, results, statistics             |
| venues    | Facilities, locations, availability                  |
| training  | Sessions, drills, attendance                         |
| ai        | [FUTURE] AI agents, RAG, LLM integrations            |

Cross-context access should happen through **services** or **selectors**,
not by reaching directly into another app's models.

## 4. Key decisions

- **Command Query Separation (CQS):** mutations in `services.py`, reads in
  `selectors.py`. Views remain thin and testable.
- **Environment-based settings:** `base` / `local` / `production` / `test`.
- **12-factor config:** everything environment-driven via `.env`
  (`python-dotenv`); no secrets in code.
- **Async by default:** Celery + Redis wired from day one.
- **API versioning:** URL path versioning (`/api/v1/...`).

## 5. Deployment topology (planned)

- Web: Gunicorn (WSGI) behind Nginx, optional Uvicorn for async.
- Workers: Celery worker + beat containers.
- Data: PostgreSQL (persistence), Redis (broker/cache/vector-store later).
- CI/CD: GitHub Actions on `main` → build → test → deploy.

## 6. Future AI architecture

- **RAG:** domain documents (reports, notes) → embeddings → vector store.
- **Vector store:** pgvector on the existing PostgreSQL, or a dedicated DB.
- **Agents:** LangChain agents orchestrated as Celery tasks.
- **Providers:** provider-agnostic adapter layer inside `apps/ai/`.
- **Guardrails:** PII-safe handling, audit logs, rate limits.
