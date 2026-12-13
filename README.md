# AI-Agile-Project-Management-Suite

<div align="center">

[![Status](https://img.shields.io/badge/Status-Work_in_Progress-orange.svg)](#roadmap-contributing--license)
[![Scale](https://img.shields.io/badge/Default_Scale-Family_%2F_~20_Users_(Scalable)-informational.svg)](docs/architecture/scaling-and-governance.md)
[![License](https://img.shields.io/badge/License-Apache_2.0-green.svg)](LICENSE)
[![PHP](https://img.shields.io/badge/PHP-8.4_%7C_CodeIgniter_4-777BB4.svg?logo=php&logoColor=white)](services/web)
[![Python](https://img.shields.io/badge/Python-3.12_%7C_FastAPI-3776AB.svg?logo=python&logoColor=white)](services/ml)
[![Docs](https://img.shields.io/badge/Docs-MkDocs_Material-blueviolet.svg)](docs/README.md)

**A self-hosted agile project management & issue tracking suite with an on-premise local LLM copilot — sized for ~5–20 users out of the box and built on Docker to scale cleanly as your team and data grow.**

</div>

> **Work in Progress — Contributors Welcome!** This is an active hobby project designed for small teams or family groups (~5–20 users) that scales vertically or horizontally with Docker as demand grows. Fellow coders, designers, and testers are warmly invited to open issues and submit PRs against `dev` — see [CONTRIBUTING.md](CONTRIBUTING.md).

**If you only need to deploy and run the system, this page is enough.**  
Software engineers & contributors: see [docs/README.md](docs/README.md) and [AGENTS.md](AGENTS.md).

---

## Key Capabilities & Feature Matrix

| Capability | Details | Status |
| :--- | :--- | :---: |
| **Agile Sprints & Kanban Boards** | Sprint planning, drag-and-drop Kanban columns, backlogs, story points, and velocity tracking | Implemented |
| **Issue Tracking & Time Logs** | Granular task workflows, priorities, assignments, time tracking, approvals, and client portals | Implemented |
| **Versioned Project Wiki** | Built-in project documentation wiki backed by MySQL 8.4 | Implemented |
| **On-Premise AI Copilot** | Local `llama-cpp-python` (`phi3-mini` 3.8B `Q4_K_M`, ~2.2 GB) for sprint summaries, task refinement, and Q&A | Implemented |
| **Private S3 File Storage** | MinIO S3-compatible object storage for task attachments, avatars, and DB backups | Implemented |
| **Dynamic Secret Bootstrap** | `scripts/deploy.sh` generates unique per-host credentials into git-ignored `.env` (`chmod 600`) | Implemented |

---

## High-Level Architecture

All core containers share the private `chege-shared-network` bridge so databases and caches remain isolated while application services communicate over internal Docker DNS:

```mermaid
flowchart LR
    User["Team / Client Browser"] --> Web["chege-jira-webapp (:80)\nCodeIgniter 4 · PHP 8.4 Apache\nWeb UI · RBAC · Kanban · Wiki"]

    subgraph Internal["Private Docker Network (chege-shared-network)"]
        Web -- "HTTP JSON (X-API-Key)" --> ML["ml-chege-jira (:8000)\nFastAPI · Python 3.12 · llama-cpp-python\n(non-root appuser)"]
        Web <--> MySQL[("shared-mysql (:3306)\nMySQL 8.4 LTS")]
        Web <--> Redis[("shared-redis (:6379)\nSessions & Async Queue")]
        Web <--> MinIO[("shared-minio (:9000/:9001)\nS3 Attachments & Backups")]
        ML <--> MySQL
        ML <--> Redis
        ML <--> MinIO
    end
```

- **Default Local AI (`phi3-mini`, 3.8B `Q4_K_M`, ~2.2 GB):** Runs smoothly on 4–8 GB CPU-only hosts with zero external data egress.
- **Upgrading AI:** Swap in larger GGUF models (`mistral-7b`, `llama3-8b`, `deepseek-7b`, or `Q5_K_M`/`Q8_0` with GPU offload) or configure optional frontier API keys — see [docs/services/ml.md](docs/services/ml.md).

---

## Tech Stack Summary

| Layer | Technology | Role & Interaction |
| :--- | :--- | :--- |
| **Web Portal & Gateway** | PHP 8.4, CodeIgniter 4, Apache (`services/web/`) | Web UI, RBAC auth, Kanban/sprints, migrations; calls `ml-chege-jira` with `X-API-Key` |
| **AI Copilot Service** | Python 3.12, FastAPI, `llama-cpp-python` (`services/ml/`) | Local LLM inference, Swagger UI (`/docs`), async Redis job consumption |
| **Relational Database** | MySQL 8.4 LTS (`shared-mysql`) | Source of truth for tasks, sprints, users, timelogs, wiki, and AI logs (internal only) |
| **Cache & Queue** | Redis 7 Alpine (`shared-redis`) | WebApp session store (with MySQL failover) and async ML queue (internal only) |
| **Object Storage** | MinIO (`RELEASE.2024-06-13T22-53-53Z`) | Private S3 buckets for attachments, avatars, and database backups |
| **Container Logs** | Dozzle (`v8.11.8`, `:8888`) | Read-only live container log viewer |

---

## Prerequisites

- **Git**, **Docker Engine 24+**, and **Docker Compose v2**
- **>= 4 GB RAM** (8 GB recommended when running local GGUF inference)
- **Download:** Use `git clone` (recommended for updates and `scripts/deploy.sh`), or download a tagged archive from GitHub Releases

---

## Quick Start & Dynamic Secret Bootstrap

### 1. Clone & One-Click Deploy (Recommended)

```bash
git clone https://github.com/Niccher/AI-Agile-Project-Management-Suite.git
cd AI-Agile-Project-Management-Suite

# Auto-generates .env (chmod 600) with unique per-host secrets and boots the stack
bash scripts/deploy.sh
# or: make deploy
```

> **Dynamic Secret Generation:** [`.env.example`](.env.example) contains safe `CHANGE_ME_*` placeholders only. On first deploy, `scripts/deploy.sh` writes a git-ignored `.env` (`chmod 600`) with unique cryptographically random keys (`<container>_YYYY_MM_DD_<8hex>`) for MySQL, MinIO, ML API, Admin, and Dozzle. Re-running `deploy.sh` preserves existing keys so volumes never break.

### 2. Verify & Stop

```bash
# Verify core health probe
curl -f http://localhost/health

# Stop containers cleanly (preserves volumes)
docker compose down
# or: make down
```

### What "Running" Looks Like

| Surface | URL / Endpoint | Credentials & Access |
| :--- | :--- | :--- |
| **Web Dashboard** | `http://localhost` (`$WEB_PORT`, default `80`) | User: `admin` / Password: `ADMIN_PASSWORD` in `.env` |
| **ML API Swagger** | `http://localhost:8000/docs` (`$ML_PORT`) | Header: `X-API-Key` (`ML_API_KEY` in `.env`) |
| **MinIO S3 & Console** | `http://localhost:9001` (S3 API `:9000`) | User: `minio_admin` / Password: `MINIO_ROOT_PASSWORD` in `.env` |
| **Health Probe** | `GET http://localhost/health` | Returns `HTTP 200` `{"status":"healthy"}` |
| **Dozzle Log Viewer** | `http://localhost:8888` (`$DOZZLE_PORT`) | Read-only live container logs |

---

## Configuration & Ports Reference

| Variable | Service | Default / Source | Purpose |
| :--- | :--- | :--- | :--- |
| `WEB_PORT` / `ML_PORT` | WebApp / ML | `80` / `8000` | Host ports for Web UI and FastAPI Swagger |
| `APP_URL` / `DB_NAME` | WebApp / MySQL | Auto-detected / `db_chege_jira` | Public application URL and database name |
| `DB_ROOT_PASSWORD`, `ML_API_KEY` | MySQL / ML | Auto-generated in `.env` | Unique per-host service credentials |
| `MINIO_ROOT_PASSWORD`, `ADMIN_PASSWORD` | MinIO / WebApp | Auto-generated in `.env` | Object storage and initial admin credentials |

Full configuration & troubleshooting reference: [docs/user/configuration.md](docs/user/configuration.md) · [docs/user/troubleshooting.md](docs/user/troubleshooting.md).

---

## Verification & Testing Commands

Run these checks locally before committing or opening a pull request:

```bash
# Validate Docker Compose configuration
docker compose config --quiet

# Web (CodeIgniter 4) syntax & tests
composer --working-dir=services/web validate --no-check-publish
cd services/web && ./vendor/bin/phpunit && cd ../..

# ML (FastAPI / Python) lint & tests
ruff check services/ml
pytest services/ml/tests

# Docs lint & strict MkDocs build
python3 scripts/lint-docs.py
mkdocs build --strict
```

---

## Project Layout & Documentation Map

```text
AI-Agile-Project-Management-Suite/
├── services/
│   ├── web/              # CodeIgniter 4 WebApp, RBAC, Kanban, Wiki, PHPUnit tests
│   └── ml/               # FastAPI + llama-cpp-python AI copilot (non-root Dockerfile)
├── scripts/              # deploy.sh, generate_synthetic_agile_data.py, lint-docs.py
├── docs/                 # Architecture, ADRs, ERD, API contract, scaling & user guides
├── docker-compose.yml    # Multi-container orchestration on shared-network
├── mkdocs.yml            # MkDocs Material documentation config
└── AGENTS.md             # Ground-truth boundaries & commands for AI coding agents
```

| Audience | Document |
| :--- | :--- |
| **Engineers (Start Here)** | [docs/README.md](docs/README.md) · [AGENTS.md](AGENTS.md) |
| **Architecture & Communication** | [docs/architecture/overview.md](docs/architecture/overview.md) · [docs/architecture/communication.md](docs/architecture/communication.md) |
| **Scaling & Multi-Tenant Governance** | [docs/architecture/scaling-and-governance.md](docs/architecture/scaling-and-governance.md) |
| **Data, ERD & API Contract** | [docs/architecture/data-and-storage.md](docs/architecture/data-and-storage.md) · [docs/api/contract.md](docs/api/contract.md) |
| **Local LLM & Frontier APIs** | [docs/services/ml.md](docs/services/ml.md) |
| **Community & Policy** | [CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [SECURITY.md](SECURITY.md) · [CHANGELOG.md](CHANGELOG.md) |

---

## Roadmap, Contributing & License

- **Branch Workflow:** Stage all work on **`dev`**, then open a Pull Request into **`master`**.
- **License:** Released under the [Apache License 2.0](LICENSE).
