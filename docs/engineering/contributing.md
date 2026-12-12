# Engineering Contribution Guidelines

Thank you for contributing to the **AI-Agile-Project-Management-Suite**. This document outlines development standards, branch workflows, and PR expectations for all contributors.

---

## 🌿 Branching Strategy

This repository maintains two primary branches:
- **`master`**: Stable branch representing verified, release-ready code.
- **`dev`**: Active integration and staging branch where all feature, fix, and documentation work is merged before opening a Merge/Pull Request into `master`.

Branch off `dev` using standard naming conventions:

| Prefix | Description | Example |
| :--- | :--- | :--- |
| `feature/` | New functionality or user-facing feature | `feature/burndown-enhancement` |
| `bugfix/` | Bug or issue resolution | `bugfix/session-failover-timeout` |
| `refactor/` | Code refactoring without changing behavior | `refactor/ml-reader-queries` |
| `docs/` | Documentation additions or updates | `docs/add-adr-storage` |

---

## 📝 Code Standards

### PHP (CodeIgniter 4 WebApp)
- Follow **PSR-12** formatting and CodeIgniter 4 framework conventions.
- Keep business logic in Services or Models; keep Controllers thin.
- Parameterize all database queries using the CodeIgniter Query Builder.
- Never hardcode URLs or environment credentials.

### Python (FastAPI ML Backend)
- Format code using **Ruff** (`ruff format` and `ruff check`).
- Ensure type hints are included for all route signatures and Pydantic schemas.
- Place all prompt templates in `services/ml/app/prompts/` as Jinja2 (`.j2`) files.
- Thread CPU-heavy inference tasks via `engine_manager` execution locks.

### Documentation (Markdown)
- Adhere to the [project-docs specification](../README.md).
- Keep operator instructions in `README.md` and user guides (`docs/user/`).
- Keep engineering architecture and code modification details in `docs/`.
- Validate with `python3 scripts/lint-docs.py .` before committing.

---

## 🚀 Pull / Merge Request Checklist

Before opening a PR/MR into `dev` (or promoting `dev` → `master`), ensure:
1. Local quality checks pass: `docker compose config`, `python3 scripts/lint-docs.py .`, PHPUnit, and Pytest.
2. Code fulfills the [Definition of Done](making-changes.md).
3. The PR/MR description clearly summarizes the motivation, key changes, and verification steps.
4. No sensitive information, `.env` files, or compiled bytecode (`__pycache__/`) are included in the git commit history.
