# AI Agile Project Management Suite — Agent Ground Truth

## Stack & Layout
- **Role:** Unified multi-service agile project management platform with AI insights.
- **Layout:** `services/web/` (WebApp gateway & UI), `services/ml/` (FastAPI ML microservice), `scripts/` (`deploy.sh`, `generate_synthetic_agile_data.py`, `lint-docs.py`), `docs/` (`mkdocs.yml`).

## System Boundaries
- **Core Services (`docker-compose.yml`):** `chege-jira` (web), `ml-chege-jira` (ML), `mysql`, `redis`, `minio`, `dozzle` on `shared-network`.
- **Gateway Pattern:** External clients communicate with `chege-jira`; `ml-chege-jira`, `mysql`, `redis`, and `minio` remain internal.

## Verification Commands (Run Before Finishing)
- **Compose:** `docker compose config --quiet`
- **Web / ML Checks:** Run stack-appropriate linters/tests inside `services/web/` and `services/ml/`.
- **Docs:** `python3 scripts/lint-docs.py` and `mkdocs build --strict`

## Repo-Specific Constraints
- Keep `.env.example` synchronized with all compose variables.
- Never document auxiliary dev tools as core services.
