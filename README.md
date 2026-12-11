# AI-Agile-Project-Management-Suite

<div align="center">

[![Status](https://img.shields.io/badge/Status-Work_in_Progress-orange.svg)](#contributing--repository-files)
[![Project](https://img.shields.io/badge/Type-Scalable_Hobby_Project-informational.svg)](#tech-stack--container-architecture)
[![License](https://img.shields.io/badge/License-Apache_2.0-green.svg)](LICENSE)
[![PHP](https://img.shields.io/badge/PHP-8.4_%7C_CodeIgniter_4-777BB4.svg?logo=php&logoColor=white)](services/web)
[![Python](https://img.shields.io/badge/Python-3.12_%7C_FastAPI-3776AB.svg?logo=python&logoColor=white)](services/ml)
[![Docs](https://img.shields.io/badge/Docs-MkDocs_Material-blueviolet.svg)](docs/README.md)

**A hobby agile project management & issue tracking suite with an on-premise local LLM copilot — built to scale as your data grows.**

</div>

> **Work in Progress — Contributors Welcome!** This repository is an active hobby project under ongoing development. It is designed with a containerized, production-inspired architecture so it can scale cleanly to handle larger teams and datasets. Fellow coders, designers, and testers are warmly invited to jump in, open issues, and submit PRs to the `dev` branch — see [CONTRIBUTING.md](CONTRIBUTING.md).

---

## 🎯 What It Does

**AI-Agile-Project-Management-Suite** is a self-hosted monorepo that combines agile project tracking (sprints, Kanban boards, time tracking, versioned project Wiki, management approvals, and client portals) with an on-premise AI assistant powered by local quantized GGUF models (`llama-cpp-python`) — keeping all project data private on your own hardware.

**If you only need to run the system, this page is enough.**  
Software engineers & contributors: [docs/README.md](docs/README.md).

---

## 🧩 Tech Stack & Container Architecture

All six Docker containers run on the private `chege-shared-network` bridge so databases stay isolated while services communicate over internal DNS:

| Container | Tech Stack | Exposed Port | What It Does & How It Interacts |
| :--- | :--- | :---: | :--- |
| **`chege-jira-webapp`** | CodeIgniter 4, PHP 8.4 Apache | `80` (`$WEB_PORT`) | Web UI, auth, Kanban/sprints, and DB migrations. Calls `ml-chege-jira` via HTTP JSON (`X-API-Key`), stores state in `shared-mysql`, sessions in `shared-redis` (with MySQL failover), and files in `shared-minio`. |
| **`ml-chege-jira`** | FastAPI, Python 3.12, `llama-cpp-python` | `8000` (`$ML_PORT`) | Local LLM copilot & Swagger API (`/docs`). Reads context from `shared-mysql` & `shared-minio`, queues async AI jobs in `shared-redis`, and runs local GGUF models from `services/ml/models/`. |
| **`shared-mysql`** | MySQL 8.4 LTS | Internal (`3306`) | Shared relational source of truth for tasks, sprints, users, timelogs, wiki, and AI logs. Not exposed to the host. |
| **`shared-redis`** | Redis 7 (Alpine) | Internal (`6379`) | In-memory session cache for WebApp and background task queue for ML inference. Not exposed to the host. |
| **`shared-minio`** | MinIO (S3-Compatible) | `9000` / `9001` | Object storage for task attachments, avatars, and DB backups, with optional pre-signed direct downloads. |
| **`shared-dozzle`** | Dozzle (Go) | `8888` (`$DOZZLE_PORT`) | Real-time container log viewer and resource monitor attached read-only to Docker. |

---

## 🏛 What “Running” Looks Like

| Piece | URL / How to Open | Dev Login / Credentials |
| :--- | :--- | :--- |
| **Web Dashboard** | [http://localhost](http://localhost) (Port 80) | Username: `admin` / Password: `admin_password_123` |
| **ML API Swagger** | [http://localhost:8000/docs](http://localhost:8000/docs) (Port 8000) | Header: `X-API-Key` (see `.env.example`) |
| **MinIO S3 & Console** | [http://localhost:9001](http://localhost:9001) (Console: 9001, S3: 9000) | User: `minio_admin` / Password: `minio_super_secret_2026` |
| **Dozzle Log Viewer** | [http://localhost:8888](http://localhost:8888) (Port 8888) | Live container log streaming & resource stats |
| **Health Probe** | `GET http://localhost/health` | Returns HTTP 200 `{"status":"healthy"}` |

---

## ⚡ Prerequisites

- [Git](https://git-scm.com/)
- [Docker Engine 24+](https://docs.docker.com/engine/) & Docker Compose v2 (or Docker Desktop)
- Minimum 4 GB RAM recommended for local quantized LLM inference

---

## 🚀 Setup and Run (One-Click Deployment)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Niccher/AI-Agile-Project-Management-Suite.git
   cd AI-Agile-Project-Management-Suite
   ```
2. **Run the automated deployment pipeline:**
   ```bash
   bash scripts/deploy.sh
   # or: make deploy
   ```
   This detects your host IP, prepares `.env`, builds and starts all 6 containers, provisions MinIO buckets, runs database migrations, seeds demo data, and verifies health checks.
3. **Stop the stack:**
   ```bash
   make down
   # or: docker compose down
   ```

---

## ⚙️ Configuration Users May Change

| Variable | Service | Default | Purpose |
| :--- | :--- | :--- | :--- |
| `WEB_PORT` | WebApp | `80` | Host port for the Web Dashboard |
| `ML_PORT` | ML Service | `8000` | Host port for FastAPI & Swagger UI |
| `APP_URL` | WebApp | `http://localhost` | Public web address for links and redirects |
| `DB_NAME` | Database | `db_chege_jira` | MySQL database name |
| Full list | All | — | See [docs/user/configuration.md](docs/user/configuration.md) |

---

## 🛠 Something Went Wrong?

- **Port in use:** Edit `.env` (`WEB_PORT=8080`, `ML_PORT=8001`), then run `docker compose up -d`.
- **Database not ready:** Run migrations manually with `make migrate && make seed`.
- **Inspect logs:** `make logs` or open Dozzle at [http://localhost:8888](http://localhost:8888).
- **Detailed guide:** See [docs/user/troubleshooting.md](docs/user/troubleshooting.md).

---

## 🤝 Contributing & Repository Files

We follow a two-branch workflow: stage all changes on **`dev`**, then open a Merge/Pull Request into **`master`**.

- **License:** [LICENSE](LICENSE) (Apache License 2.0)
- **Contributing Guide:** [CONTRIBUTING.md](CONTRIBUTING.md)
- **Code of Conduct:** [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- **Security Policy:** [SECURITY.md](SECURITY.md)

## 📚 Software Engineers

- **Architecture & Diagrams:** [docs/architecture/overview.md](docs/architecture/overview.md)
- **Container Communication & Sequences:** [docs/architecture/communication.md](docs/architecture/communication.md)
- **Database ERD & Storage:** [docs/architecture/data-and-storage.md](docs/architecture/data-and-storage.md)
- **API Contract & OpenAPI:** [docs/api/contract.md](docs/api/contract.md)
- **Making Changes Safely:** [docs/engineering/making-changes.md](docs/engineering/making-changes.md)
- **Engineering Portal Home:** [docs/README.md](docs/README.md)
