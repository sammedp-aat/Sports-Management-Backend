# Branching Strategy

## 1. Model

Trunk-based development with a protected `main` branch and short-lived
feature branches. Environments are mapped to branches as follows:

| Branch       | Purpose                         | Deploys to        |
| ------------ | ------------------------------- | ----------------- |
| `main`       | Production-ready code           | Production (CI)   |
| `dev`        | Integration branch (staging)    | Staging (CI)      |
| `feature/*`  | Individual features             | None              |
| `fix/*`      | Bug fixes                       | None              |
| `chore/*`    | Tooling / refactors             | None              |
| `release/*`  | Release preparation (optional)  | Staging           |

## 2. Workflow

1. Start from the latest `dev`: `git checkout dev && git pull`
2. Create a branch: `git checkout -b feature/<ticket-id>-<short-name>`
3. Commit frequently using Conventional Commits.
4. Open a **Pull Request** targeting `dev`.
5. CI (`ci.yml` + `lint.yml`) must pass; review required.
6. Merge to `dev`; run staging verification.
7. Promote `dev` → `main` only via approved PR (or a release PR).
8. Pushing to `main` triggers production CI/CD.

## 3. Naming rules

- Feature: `feature/123-add-player-notes`
- Fix: `fix/456-broken-refresh-token`
- Chore: `chore/setup-uv`
- Never branch from `main` directly for new work; use `dev`.

## 4. Protection rules (recommended)

- `main` and `dev` are **protected**:
  - Require PR reviews (1+).
  - Require status checks (lint + tests) to pass.
  - No direct pushes.
- `main` requires CI passing on every merge.

## 5. Tags & releases

- Tag releases on `main`: `v1.0.0` (SemVer).
- Release notes generated from merged PR titles.

## 6. Housekeeping

- Delete branches after merge.
- Rebase (or squash-merge) to keep history linear.
- Keep PRs small (< 400 lines when possible) for faster reviews.
