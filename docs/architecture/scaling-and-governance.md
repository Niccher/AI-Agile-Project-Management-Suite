# Scaling, Privacy & Multi-Tenant Data Governance

**AI-Agile-Project-Management-Suite** is built out of the box as a lightweight, self-hosted hobby project sized for **small groups (family members or small teams of ~5–20 users)**. Because all application state is externalized into dedicated containers (MySQL 8.4, Redis 7, MinIO S3), the exact same codebase can scale to handle much larger teams and datasets when deployed with proper Docker and governance practices.

---

## 📈 3-Tier Docker Scaling Strategy

```mermaid
flowchart LR
    subgraph "Tier 1: 1-20 Users (Default)"
        T1["Single Docker Host\n1x Web + 1x ML (CPU)\n4-8 GB RAM"]
    end

    subgraph "Tier 2: 20-100 Users (Vertical)"
        T2["Larger Container Host\nHigher CPU/RAM Limits\nMySQL Tuned + GPU ML"]
    end

    subgraph "Tier 3: 100+ Users (Horizontal)"
        LB["Reverse Proxy / TLS\n(Nginx / Traefik / Caddy)"]
        W1["chege-jira Replica 1"]
        W2["chege-jira Replica N"]
        M1["ml-chege-jira Worker 1..N\n(or Frontier API)"]
        DATA["Managed / Clustered\nMySQL + Redis + S3"]
        LB --> W1
        LB --> W2
        W1 --> DATA
        W2 --> DATA
        W1 --> M1
        W2 --> M1
        M1 --> DATA
    end

    T1 --> T2 --> T3
```

### Tier 1 — Small Group / Family (~5–20 Users, Default)
- **Topology:** Standard `docker-compose.yml` on a single laptop, mini-PC, or 4–8 GB RAM VPS.
- **AI Profile:** `phi3-mini` (3.8B, `Q4_K_M`, ~2.2 GB) running on CPU (`N_THREADS=4`, `N_GPU_LAYERS=0`).
- **Why it fits:** Low resource overhead, zero external API bills, and one-command deployment via `bash scripts/deploy.sh`.

### Tier 2 — Growing Team (20–100 Users, Vertical Docker Scaling)
Apply larger container resource budgets using the provided [`docker-compose.scale.yml`](../../docker-compose.scale.yml) override:

```bash
docker compose -f docker-compose.yml -f docker-compose.scale.yml up -d
```

- **WebApp & MySQL:** Allocate more vCPUs and RAM (`deploy.resources.limits`), and tune MySQL `innodb_buffer_pool_size` to ~50% of available DB container RAM.
- **ML Inference:** Increase `N_THREADS`, upgrade to `mistral-7b` or `llama3-8b`, or attach an NVIDIA GPU with `N_GPU_LAYERS=-1` for 5×–20× faster inference.

### Tier 3 — Large Organization (100+ Users, Horizontal Docker Scaling)
Because WebApp sessions live in **Redis** (with MySQL failover) and binary uploads live in **MinIO S3**, the WebApp tier is stateless and ready for horizontal scaling:
1. **Reverse Proxy & TLS:** Terminate HTTPS with Nginx, Traefik, or Caddy in front of multiple `chege-jira` replicas (remove fixed `container_name` and host port `80` bindings on `chege-jira` so Compose/Swarm/Kubernetes can run `N` replicas).
2. **ML Worker Pool:** Run multiple `ml-chege-jira` containers consuming async jobs coordinated through Redis (or opt into a frontier cloud API provider when concurrency exceeds local GPU capacity).
3. **Managed Data Tier:** Move MySQL 8.4, Redis 7, and MinIO/S3 to managed or clustered services (e.g., Cloud SQL, Memorystore, AWS RDS/S3, or multi-node MinIO).

---

## 🔒 Privacy Architecture When Scaling

Scaling to more users and external networks introduces higher privacy obligations:

| Control | How It Is Implemented / Enforced |
| :--- | :--- |
| **Zero-Egress Local AI** | Default `llama-cpp-python` execution runs 100% locally. No task text, wiki pages, or timelogs leave your infrastructure unless you explicitly wire an external frontier API. |
| **Dynamic Per-Host Secrets** | `scripts/deploy.sh` generates unique `<container_name>_YYYY_MM_DD_<8hex>` keys into `.env` (`chmod 600`) on first deploy, avoiding shared static defaults. |
| **Constant-Time API Auth** | `services/ml/app/core/security.py` validates `X-API-Key` using `secrets.compare_digest` to prevent timing side-channel leaks. |
| **Transport Encryption (TLS)** | When moving beyond LAN/localhost, always terminate HTTPS at a reverse proxy (Nginx/Caddy/Traefik) and enable HSTS + Secure cookies. |
| **Private Object Storage** | MinIO buckets (`agile-attachments`, `agile-avatars`, `agile-backups`) are private by default; downloads require RBAC permission verification before issuing 1-hour pre-signed URLs. |
| **Audit Trail & Retention** | All key mutations are logged to `audit_logs` (user ID, IP, timestamp, changed fields). Define retention windows for `audit_logs` and `ai_qa_log` as user counts grow. |

---

## 🏢 Data Governance & Multi-Tenant Isolation

### Current Architecture (Honest Baseline)
In the current schema (`db_chege_jira`), **all tables belong to a single organization/instance** — there is **no `tenants` table or `tenant_id` column** yet. Isolation inside an instance is enforced via:
- **3-Tier RBAC (`admin`, `manager`, `user`)** via CodeIgniter Shield (`auth_groups_users`, `auth_permissions_users`).
- **Project & Task Ownership Checks** (`manager_id`, `assignee_id`) and token-gated external client portals (`project_portal_tokens`).

> **Important:** Within a single database instance, `admin` users have global visibility across all projects, and `services/ml/app/db/readers/` queries MySQL by `project_id`/`sprint_id`/`task_id` without a `tenant_id` filter. **Do not host unrelated external organizations inside the same single MySQL schema without adopting one of the two isolation models below.**

### Preventing Cross-Tenant Data Mixups

#### Option A — Container-per-Tenant Isolation *(Recommended Today)*
Deploy one isolated Docker Compose stack per family, team, or organization using Compose project namespaces (`-p`):

```bash
# Tenant A (isolated network, MySQL volume, Redis, MinIO, and .env keys)
docker compose -p tenant_a --env-file .env.tenant_a up -d

# Tenant B (completely separate containers, volumes, and credentials)
docker compose -p tenant_b --env-file .env.tenant_b up -d
```

- **Zero Data-Mixup Guarantee:** Each tenant has physically separate MySQL volumes, Redis memory, MinIO buckets, and `.env` secrets behind a host-based reverse proxy (`team-a.example.com`, `team-b.example.com`).
- **Zero Schema Rewrite Required:** Works immediately with the current codebase.

#### Option B — Logical Multi-Tenancy *(Future SaaS Roadmap)*
If you later evolve the codebase into a shared-database SaaS platform, enforce all four layers together:
1. **Schema Partitioning:** Add a `tenants` table and mandatory indexed `tenant_id` foreign keys on `users`, `projects`, `sprints`, `tasks`, `time_logs`, `project_wiki_pages`, `audit_logs`, and all `ai_*` tables.
2. **WebApp Global Scoping:** Enforce automatic `WHERE tenant_id = ?` scoping in a shared CodeIgniter base model and authentication filter so no controller can accidentally query across tenants.
3. **ML Context Isolation:** Require `tenant_id` on every FastAPI `/api/v1/resources/*` request and filter every SQLAlchemy reader query by `(tenant_id, entity_id)`.
4. **Object Storage Partitioning:** Prefix all MinIO object keys with `tenants/{tenant_id}/projects/{project_id}/...` and verify tenant ownership before generating pre-signed URLs.

---

## 📚 Related Documentation
- [Deployment Architecture](deployment.md)
- [Threat Model & Security Architecture](threat-model.md)
- [Dual-Engine Resilience & Failover](resilience-and-failover.md)
- [Local LLM Inference & Model Card](../services/ml.md)
