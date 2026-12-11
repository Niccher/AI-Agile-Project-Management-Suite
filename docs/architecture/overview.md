# System Architecture Overview

The **AI-Agile-Project-Management-Suite** is a unified full-stack monorepo — built as an active hobby project with a scalable, containerized architecture — delivering an agile project management platform paired with an on-premise local LLM copilot backend.

---

## 🏛 C4 System Context

```mermaid
flowchart TD
    subgraph Users
        Dev[Software Developer / QA]
        Mgr[Scrum Master / Agile Manager]
        Admin[System Administrator]
        Client[External Stakeholder / Client]
    end

    subgraph Suite["AI-Agile-Project-Management-Suite"]
        Web[CodeIgniter 4 WebApp :80]
        ML[FastAPI ML Inference Backend :8000]
        MySQL[(MySQL 8.4 Relational Storage)]
        Redis[(Redis 7 Cache & Task Queue)]
        MinIO[(MinIO S3 Object Storage :9000/:9001)]
        Dozzle[Dozzle Real-Time Log Viewer :8888]
    end

    Dev -->|Manage Kanban & Log Time| Web
    Mgr -->|Groom Sprints & Trigger AI Retros| Web
    Admin -->|Monitor Telemetry & Audit Logs| Web
    Admin -->|Stream Live Container Logs| Dozzle
    Client -->|View Sprint Roadmap| Web
    Web -->|Internal REST JSON + API Key| ML
    Web -->|Store Relational State| MySQL
    Web -->|In-Memory Sessions & Cache| Redis
    Web -->|Uploads, Avatars, Backups| MinIO
    ML -->|Direct Async Context Extraction| MySQL
    ML -->|Enqueue Background AI Jobs| Redis
    ML -->|Read Attachments & Store Reports| MinIO
```

---

## 📦 Container Topology & Component Table

All containers participate in the private Docker bridge network `chege-shared-network`:

```mermaid
flowchart LR
    subgraph Clients
        Browser[Web Browser / Client]
        ExtTool[Developer / API Consumer]
    end

    subgraph "Public Edge (Exposed Ports)"
        ApacheWeb["chege-jira-webapp\n(Apache + PHP 8.4 / CI4)\nPort: 80"]
        FastApiML["ml-chege-jira\n(Python 3.12 / FastAPI)\nPort: 8000"]
        MinioStore["shared-minio\n(MinIO S3 & Console)\nPorts: 9000 / 9001"]
        DozzleViewer["shared-dozzle\n(Dozzle Log Viewer)\nPort: 8888"]
    end

    subgraph "Private Network (chege-shared-network - No Host Ports)"
        MySQLDb["shared-mysql\n(MySQL 8.4)\nPort: 3306"]
        RedisCache["shared-redis\n(Redis 7)\nPort: 6379"]
        ModelStorage[("Local Volume:\nmodels/ (*.gguf)")]
        MinioData[("Persistent Volume:\nminio-data")]
    end

    Browser -->|HTTP Port 80| ApacheWeb
    Browser -.->|Pre-Signed S3 Downloads| MinioStore
    Browser -->|HTTP Port 8888| DozzleViewer
    ExtTool -->|HTTP Port 8000| FastApiML
    ApacheWeb -->|HTTP JSON + X-API-Key| FastApiML
    ApacheWeb -->|MySQL Protocol| MySQLDb
    ApacheWeb -->|Redis TCP| RedisCache
    ApacheWeb -->|S3 AWSv4 REST API| MinioStore
    FastApiML -->|Async SQLAlchemy| MySQLDb
    FastApiML -->|Async Task State| RedisCache
    FastApiML -->|Local Read/Write| ModelStorage
    FastApiML -->|S3 Boto3 API| MinioStore
    MinioStore -->|Block Persistence| MinioData
```

### Container Directory & Runtime Mapping

| Container Name | Service Folder | Base Runtime | Exposed Port | Role & Ownership |
| :--- | :--- | :--- | :---: | :--- |
| **`chege-jira-webapp`** | `services/web` | PHP 8.4 Apache (CVE Patched) | `80` (or `$WEB_PORT`) | **Frontend & Business Engine:** Serves HTML/JS, handles user authentication, manages Kanban/Sprints, and owns database migrations. |
| **`ml-chege-jira`** | `services/ml` | Python 3.12 + OpenBLAS | `8000` (or `$ML_PORT`) | **AI Copilot & Worker:** Executes local GGUF models, renders Jinja2 prompts, and manages background AI jobs. |
| **`shared-mysql`** | Built-in Image (`mysql:8.4`) | MySQL 8.4 LTS | `3306` (Internal only) | **Relational Source of Truth:** Stores all agile entities, users, wiki versions, and AI interaction logs. |
| **`shared-redis`** | Built-in Image (`redis:alpine`) | Redis 7 | `6379` (Internal only) | **In-Memory Cache & Job Queue:** Primary session engine for WebApp and async job tracker for ML backend. |
| **`shared-minio`** | Built-in Image (`minio/minio`) | MinIO S3 API & Console | `9000` (API) / `9001` (Console) | **S3-Compatible Object Storage:** Stores task attachments, user avatars, and compressed database backup dumps. |
| **`shared-dozzle`** | Built-in Image (`amir20/dozzle`) | Go Static Binary | `8888` (or `$DOZZLE_PORT`) | **Real-Time Observability:** Streams container stdout/stderr, displays live resource metrics, and filters project logs. |

---

## 🛡 Trust Boundaries & Network Isolation

1. **Public Edge Boundary:**
   - Host-exposed ports are limited to `80` (WebApp), `8000` (ML Swagger/API), `9000`/`9001` (MinIO S3 API & Console), and `8888` (Dozzle Log Viewer).
   - User browsers communicate with the WebApp over HTTP/HTTPS with session cookie and CSRF token protection.
2. **Private Microservice Boundary:**
   - The WebApp calls the ML backend across the Docker bridge network `chege-shared-network` using DNS name `http://ml-chege-jira:8000`.
   - Every inter-service request is authenticated by the `X-API-Key` header configured via `${ML_API_KEY}` in `.env`.
3. **Data Isolation Boundary:**
   - Neither MySQL (`3306`) nor Redis (`6379`) publish host ports in `docker-compose.yml`. Host machines cannot reach the database ports directly, protecting against unauthorized access or port collisions.

---

## 📚 Related Documentation
- [Communication & Networking](communication.md)
- [Data & Storage Architecture](data-and-storage.md)
- [Dual-Engine Resilience & Failover](resilience-and-failover.md)
- [Threat Model & Security](threat-model.md)
- [Deployment Architecture](deployment.md)
