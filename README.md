# AI-Agile-Project-Management-Suite

<div align="center">

[![Status](https://img.shields.io/badge/Status-Work_in_Progress-orange.svg)](#contributing--repository-files)
[![Scale](https://img.shields.io/badge/Default_Scale-Family_%2F_~20_Users_(Scalable)-informational.svg)](docs/architecture/scaling-and-governance.md)
[![License](https://img.shields.io/badge/License-Apache_2.0-green.svg)](LICENSE)
[![PHP](https://img.shields.io/badge/PHP-8.4_%7C_CodeIgniter_4-777BB4.svg?logo=php&logoColor=white)](services/web)
[![Python](https://img.shields.io/badge/Python-3.12_%7C_FastAPI-3776AB.svg?logo=python&logoColor=white)](services/ml)
[![Docs](https://img.shields.io/badge/Docs-MkDocs_Material-blueviolet.svg)](docs/README.md)

**A hobby agile project management & issue tracking suite with an on-premise local LLM copilot — sized for ~5–20 users out of the box and built on Docker to scale cleanly as your data grows.**

</div>

> **Work in Progress — Contributors Welcome!** This is an active hobby project designed for small teams or family groups (~5–20 users) that can scale vertically or horizontally with Docker as demand grows. Fellow coders, designers, and testers are warmly invited to open issues and submit PRs to `dev` — see [CONTRIBUTING.md](CONTRIBUTING.md).

---

## 🎯 What It Does & Local AI Default

**AI-Agile-Project-Management-Suite** is a self-hosted monorepo combining agile sprints, Kanban boards, time tracking, a versioned Wiki, approvals, and client portals with an on-premise AI copilot (`llama-cpp-python`).

- **Default LLM:** `phi3-mini` (3.8B, `Q4_K_M` 4-bit quantization, ~2.2 GB) — chosen to run smoothly on 4–8 GB CPU-only machines while keeping ~98%+ reasoning accuracy and zero data egress.
- **Upgrading AI:** Switch to larger/less-quantized GGUF models (`mistral-7b`, `llama3-8b`, `deepseek-7b`, or `Q5_K_M`/`Q8_0` with GPU offload) or read the optional frontier API-key path in [docs/services/ml.md](docs/services/ml.md).

**If you only need to run the system, this page is enough.** Engineers: [docs/README.md](docs/README.md).

---

## 🧩 Tech Stack & Container Architecture

All six Docker containers share the private `chege-shared-network` bridge so databases remain isolated while services communicate over internal DNS:

| Container | Tech Stack | Exposed Port | What It Does & How It Interacts |
| :--- | :--- | :---: | :--- |
| **`chege-jira-webapp`** | CodeIgniter 4, PHP 8.4 Apache | `80` (`$WEB_PORT`) | Web UI, RBAC auth, Kanban/sprints, and DB migrations. Calls `ml-chege-jira` via HTTP JSON (`X-API-Key`), stores state in `shared-mysql`, sessions in `shared-redis` (with MySQL failover), and files in `shared-minio`. |
| **`ml-chege-jira`** | FastAPI, Python 3.12, `llama-cpp-python` | `8000` (`$ML_PORT`) | Local LLM copilot & Swagger API (`/docs`). Reads context from `shared-mysql` & `shared-minio`, queues async AI jobs in `shared-redis`, and runs GGUF weights from `services/ml/models/`. |
| **`shared-mysql`** | MySQL 8.4 LTS | Internal (`3306`) | Shared relational source of truth for tasks, sprints, users, timelogs, wiki, and AI logs. Never exposed to host. |
| **`shared-redis`** | Redis 7 (Alpine) | Internal (`6379`) | In-memory session store for WebApp and async job queue for ML inference. Never exposed to host. |
| **`shared-minio`** | MinIO (S3-Compatible) | `9000` / `9001` | Private S3 object storage for task attachments, avatars, and DB backups, with optional pre-signed downloads. |
| **`shared-dozzle`** | Dozzle (Go) | `8888` (`$DOZZLE_PORT`) | Real-time container log viewer and resource monitor attached read-only to Docker. |

---

## 🏛 What “Running” Looks Like

| Piece | URL / How to Open | Credentials & Access |
| :--- | :--- | :--- |
| **Web Dashboard** | [http://localhost](http://localhost) (Port 80) | User: `admin` / Password: `ADMIN_PASSWORD` in `.env` |
| **ML API Swagger** | [http://localhost:8000/docs](http://localhost:8000/docs) (Port 8000) | Header: `X-API-Key` (`ML_API_KEY` in `.env`) |
| **MinIO S3 & Console** | [http://localhost:9001](http://localhost:9001) (Console: 9001, S3: 9000) | User: `minio_admin` / Password: `MINIO_ROOT_PASSWORD` in `.env` |
| **Dozzle Log Viewer** | [http://localhost:8888](http://localhost:8888) (Port 8888) | Live container logs & resource stats |
| **Health Probe** | `GET http://localhost/health` | Returns HTTP 200 `{"status":"healthy"}` |

---

## ⚡ Prerequisites & Download

- [Git](https://git-scm.com/), [Docker Engine 24+](https://docs.docker.com/engine/) & Docker Compose v2, and ≥ 4 GB RAM.
- **Recommended download:** `git clone` (keeps `scripts/deploy.sh` and `git pull` updates working). For frozen snapshots without Git, download the auto-generated `.zip`/`.tar.gz` archive from **GitHub Releases**.

---

## 🚀 Setup, Dynamic Keys & Run

1. **Clone and enter the repository:**
   ```bash
   git clone https://github.com/Niccher/AI-Agile-Project-Management-Suite.git
   cd AI-Agile-Project-Management-Suite
   ```
2. **Run the one-click deployment pipeline:**
   ```bash
   bash scripts/deploy.sh
   # or: make deploy
   ```
   **Dynamic Secret Generation:** [`.env.example`](.env.example) stores safe `CHANGE_ME_*` placeholders only. On first deploy, `scripts/deploy.sh` creates a gitignored `.env` (`chmod 600`) and automatically generates unique cryptographically random keys in the format `<container_name>_YYYY_MM_DD_<8chars_random_hex>` for MySQL, MinIO/S3, ML API, Admin, and Dozzle. Re-running `deploy.sh` preserves existing keys so Docker volumes never break.
3. **Stop the stack:**
   ```bash
   make down
   # or: docker compose down
   ```

---

## ⚙️ Configuration & Troubleshooting

| Variable | Service | Default / Source | Purpose |
| :--- | :--- | :--- | :--- |
| `WEB_PORT` / `ML_PORT` | WebApp / ML | `80` / `8000` | Host ports for Web UI and FastAPI Swagger |
| `APP_URL` / `DB_NAME` | WebApp / MySQL | Auto-detected / `db_chege_jira` | Public URL and MySQL database name |
| `DB_ROOT_PASSWORD`, `ML_API_KEY`, `MINIO_ROOT_PASSWORD`, `ADMIN_PASSWORD` | All | Auto-generated in `.env` | Unique per-host secrets (`<container>_YYYY_MM_DD_<8hex>`) |
| Full list & fixes | All | — | [docs/user/configuration.md](docs/user/configuration.md) · [docs/user/troubleshooting.md](docs/user/troubleshooting.md) |

---

## 🤝 Contributing & Repository Files

We use a two-branch workflow: stage all work on **`dev`**, then open a Merge/Pull Request into **`master`**.

- **License:** [LICENSE](LICENSE) (Apache 2.0) · **Contributing:** [CONTRIBUTING.md](CONTRIBUTING.md) · **Code of Conduct:** [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · **Security:** [SECURITY.md](SECURITY.md)

## 📚 Software Engineers

- **Architecture & Communication:** [docs/architecture/overview.md](docs/architecture/overview.md) · [docs/architecture/communication.md](docs/architecture/communication.md)
- **Scaling, Privacy & Multi-Tenant Governance:** [docs/architecture/scaling-and-governance.md](docs/architecture/scaling-and-governance.md)
- **Local LLM Model Card & Frontier APIs:** [docs/services/ml.md](docs/services/ml.md)
- **Database ERD & API Contract:** [docs/architecture/data-and-storage.md](docs/architecture/data-and-storage.md) · [docs/api/contract.md](docs/api/contract.md)
- **Engineering Portal Home:** [docs/README.md](docs/README.md)
