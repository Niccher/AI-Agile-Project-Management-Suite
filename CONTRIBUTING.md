# Contributing to AI-Agile-Project-Management-Suite

Thank you for your interest in contributing to **AI-Agile-Project-Management-Suite**! This is an active, work-in-progress hobby project built to scale cleanly with growing datasets, and we warmly welcome fellow coders, designers, testers, and writers to help improve it — whether through bug fixes, new agile features, UI polish, documentation, or prompt optimizations.

---

## 🧭 Code of Conduct

All contributors are expected to uphold our standards of conduct. Please review our [Code of Conduct](CODE_OF_CONDUCT.md) before participating.

---

## 🛠 Getting Started

### 1. Fork & Clone
```bash
git clone https://github.com/<your-username>/AI-Agile-Project-Management-Suite.git
cd AI-Agile-Project-Management-Suite
```

### 2. Branching Model (`master` & `dev`)
This repository uses a **two-branch staging workflow**:
- **`master`** — stable, release-ready branch.
- **`dev`** — active staging/integration branch where all ongoing work is collected before opening a Merge/Pull Request into `master`.

Always create your feature or bugfix branch from `dev` and target `dev` in your Pull/Merge Request:
- `feat/kanban-swimlanes` (for new features)
- `fix/timelog-export-500` (for bug fixes)
- `docs/gcp-cloud-sql-guide` (for documentation)
- `perf/llama-context-caching` (for performance improvements)

```bash
git checkout dev
git pull origin dev
git checkout -b feat/your-feature-name
```

---

## 🧪 Development & Coding Standards

### 1. WebApp (PHP 8.4 / CodeIgniter 4)
- **Style:** Follow **PSR-12** formatting and CodeIgniter 4 conventions.
- **Linting:** Run `php -l` on modified files to ensure zero syntax errors.
- **Testing:** Add PHPUnit tests in `services/web/tests/`:
  ```bash
  docker compose exec chege-jira ./vendor/bin/phpunit
  ```

### 2. ML Inference Backend (Python 3.12 / FastAPI)
- **Style:** Adhere to **PEP 8** and modern type hinting.
- **Linting & Formatting:** Formatted via **Ruff**:
  ```bash
  ruff check services/ml/app
  ruff format services/ml/app
  ```
- **Testing:** Add unit and integration tests in `services/ml/tests/`:
  ```bash
  make test-ml
  # or: docker compose exec ml-chege-jira pytest tests/
  ```

### 3. Docker Compose & Environment
- Validate Docker syntax whenever changing `docker-compose.yml`:
  ```bash
  docker compose config
  ```
- Never commit `.env` or service account credentials.

---

## 🔒 Privacy & Synthetic Test Data

To preserve privacy and prevent leakage of proprietary project descriptions or personal data:
- **Never commit real company tasks, customer names, or API keys.**
- Use our built-in synthetic agile data generator for development and testing:
  ```bash
  python3 scripts/generate_synthetic_agile_data.py --count 100
  ```

---

## 🚀 Submitting a Pull / Merge Request

1. **Keep PRs Focused:** Limit each PR/MR to a single feature, fix, or documentation improvement, and target the `dev` branch.
2. **Describe Your Changes Clearly:** Include a concise summary of what changed, why it was needed, and how you tested it.
3. **Run Local Quality Checks:** Ensure `python3 scripts/lint-docs.py .`, `docker compose config`, PHPUnit, and Pytest pass cleanly before pushing.
