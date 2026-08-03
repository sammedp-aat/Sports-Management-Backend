# Coding Standards

## 1. Python & Django

- Python **3.12+**.
- Django 4.2 LTS-compatible code style.
- Use type hints on all new functions and methods.
- Follow PEP 8, enforced by **Ruff** (E/F/W/I/B/UP/C4/D/SIM/ASYNC).
- Formatting enforced by **Black** with `line-length = 120`.

## 2. Architecture rules

- **Views are thin.** They parse requests, call services/selectors, return responses.
- **Write operations** go through `services.py` (no business logic in views/serializers).
- **Read operations** go through `selectors.py` (no queries in views).
- Models stay thin; keep DB-only concerns on the model, domain rules in services.
- No cross-app imports of models; use services/selectors instead.
- All new code ships with tests.

## 3. Naming conventions

- Apps: plural nouns (`users`, `teams`, `players`).
- Models: singular (`Team`, `Player`).
- Services: verb-first functions (`create_team`, `archive_player`).
- Selectors: `get_*` / `list_*` prefixes.
- URL patterns: kebab-case paths, snake_case query params.

## 4. Docstrings

- Module docstring at the top of every module.
- Class/method docstrings where behavior is not obvious.
- Use **Google style**:
  ```python
  def create_team(*, name: str) -> Team:
      """Create a new team.

      Args:
          name: The team display name.

      Returns:
          The newly created Team instance.
      """
  ```

## 5. Imports

- Order (enforced by Ruff `I`):
  1. Standard library
  2. Third-party
  3. First-party (`apps.*`, `config.*`)
- Absolute imports only.

## 6. Testing

- Tests live in `tests.py` (per app) or `tests/` (project-wide).
- Use pytest + pytest-django; factories via factory-boy.
- Name tests as `test_<what>_<scenario>_<expectation>`.
- Coverage target: **≥ 80%** (see pyproject.toml).

## 7. Git / commit hygiene

- Conventional Commits: `feat:`, `fix:`, `chore:`, `docs:`, `refactor:`, `test:`.
- Small, focused commits; one logical change per commit.
- Never commit secrets, `.env`, media, or local tooling state.
- Run pre-commit hooks before every commit (auto-installed).

## 8. Security baseline

- No secrets in code; use environment variables.
- `DEBUG=False` in production; HTTPS enforced.
- Never log PII or tokens.
- Review with the security lens for anything touching user data.
