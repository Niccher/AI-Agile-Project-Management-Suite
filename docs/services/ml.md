# Local LLM Inference & Model Card

The **ML Backend** service hosts quantized Large Language Models (LLMs) locally using `llama-cpp-python` and OpenBLAS C++ optimizations, guaranteeing complete privacy and zero data egress by default.

For API endpoints and FastAPI code architecture, see the canonical [FastAPI Service Guide](fastapi.md).

---

## 🤖 Supported Local GGUF Model Profiles

`services/ml/app/config.py` and `services/ml/app/core/llm_engine.py` pre-configure four GGUF model profiles downloadable via `services/ml/scripts/download_model.sh` or the Admin AI UI:

| Model Identifier | Full Model Name | Parameters | Default Quantization | Disk Size | Recommended RAM | Ideal Use Case |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **`phi3-mini`** *(Default)* | Phi-3 Mini 4K Instruct | 3.8B | `Q4_K_M` | ~2.2 GB | 4 GB – 8 GB | Fast CPU inference, ticket enhancement, priority estimation, and timelog summaries on modest hardware. |
| **`mistral-7b`** | Mistral 7B Instruct v0.2 | 7.3B | `Q4_K_M` | ~4.1 GB | 8 GB – 16 GB | All-round agile ticket expansion, sprint retrospectives, and project Q&A. |
| **`llama3-8b`** | Meta Llama 3 8B Instruct | 8.0B | `Q4_K_M` | ~4.9 GB | 8 GB – 16 GB | Stronger multi-step reasoning, architectural wiki drafting, and complex sprint analysis. |
| **`deepseek-7b`** | DeepSeek Coder 7B Instruct v1.5 | 7.0B | `Q4_K_M` | ~4.1 GB | 8 GB – 16 GB | Code-heavy tickets, technical stack analysis, and engineering documentation. |

---

## ⚙️ Why `phi3-mini` + `Q4_K_M` Is the Default

The default profile uses **Microsoft Phi-3 Mini (3.8B)** quantized to **`Q4_K_M`** (4-bit Medium K-quant):
- **Accessible Hardware Footprint:** Compresses weights by ~75% compared to FP16 (~7.6 GB → ~2.2 GB), letting a family or small team run the entire 6-container stack on a 4–8 GB RAM laptop or modest VPS without a dedicated GPU.
- **High Quality-to-Size Ratio:** `Q4_K_M` uses mixed-precision K-quants (keeping critical attention/output tensors at 6-bit while quantizing feed-forward layers to 4-bit), retaining >98–99% of FP16 reasoning and structured output accuracy.
- **CPU Vectorization:** Leverages OpenBLAS SIMD instructions (AVX2 / AVX-512 / ARM NEON) for practical CPU latency out of the box.

---

## 📈 Benefits of Larger Models & Lighter Quantization

When you provision larger containers, more RAM, or a GPU (`N_GPU_LAYERS > 0`), upgrading to **larger parameter models** (7B → 8B → 14B–70B) and **lighter quantization** (`Q5_K_M`, `Q6_K`, `Q8_0`, or `FP16`) provides measurable improvements:

| Upgrade Axis | Example | Benefits | Resource Trade-off |
| :--- | :--- | :--- | :--- |
| **Larger Parameter Count** | `3.8B` → `8B` → `14B+` | Deeper multi-step reasoning, better synthesis across long sprint histories, fewer hallucinations, and richer technical/code understanding. | Linearly higher RAM/VRAM and slower tokens/sec on CPU-only hosts. |
| **Less Quantization** | `Q4_K_M` → `Q5_K_M` → `Q8_0` / `FP16` | Higher numerical precision, stricter adherence to structured JSON / Gherkin templates, and fewer subtle formatting or nuance errors on complex prompts. | ~20–100% larger disk & RAM footprint per model. |
| **GPU Offloading** | `N_GPU_LAYERS=0` → `-1` | 5×–20× faster token generation, enabling concurrent multi-user inference with larger models and longer `N_CTX` windows. | Requires an NVIDIA/AMD/Apple Silicon GPU host and container GPU passthrough. |

---

## ☁️ Using Frontier Cloud Models (Optional API-Key Path)

By default, **only local GGUF inference (`llama-cpp-python`) is wired in code** so that no project titles, descriptions, timelogs, or code snippets ever leave your server.

If your team outgrows local hardware and wants frontier-class reasoning (e.g., **Gemini, OpenAI, or Anthropic**):
1. **API Keys Required:** Frontier models require an external provider API key (e.g., `GEMINI_API_KEY`, `OPENAI_API_KEY`, or `ANTHROPIC_API_KEY`) stored strictly in `.env` (never committed to Git).
2. **Integration Point:** Extend `services/ml/app/core/llm_engine.py` with an optional provider adapter (e.g., `LLM_PROVIDER=local|openai|gemini|anthropic`) so all existing Jinja2 prompts (`services/ml/app/prompts/*.j2`) and FastAPI endpoints work unchanged.
3. **Privacy & Data Governance Trade-off:** Enabling a cloud frontier provider means prompt context (task titles, sprint metrics, wiki excerpts) is transmitted to a third-party API. Before enabling external providers for sensitive workloads, review the provider's zero-data-retention policy and apply PII redaction (see [Scaling, Privacy & Multi-Tenant Governance](../architecture/scaling-and-governance.md)).

---

## ⚡ Inference Tuning Parameters

Model execution is tuned via environment variables in `.env` / `docker-compose.yml`:

```env
# Path where *.gguf models reside
MODELS_DIR=/app/models

# Default model loaded on container boot
DEFAULT_MODEL=phi3-mini

# OpenBLAS thread allocation (set to match physical CPU cores)
N_THREADS=4

# Maximum context window size in tokens
N_CTX=4096

# Number of model layers offloaded to GPU (0 = pure CPU, -1 = full GPU offload)
N_GPU_LAYERS=0
```

---

## 📥 Managing & Downloading Models

### 1. Automated CLI Download
Use the pre-configured script inside `services/ml/`:
```bash
# Download default Phi-3 Mini (3.8B Q4_K_M)
bash services/ml/scripts/download_model.sh phi3-mini

# Or download a larger 7B/8B model
bash services/ml/scripts/download_model.sh mistral-7b
bash services/ml/scripts/download_model.sh llama3-8b
bash services/ml/scripts/download_model.sh deepseek-7b
```

### 2. Hot-Loading Models at Runtime
Load `$ML_API_KEY` from `.env` and switch the active in-memory model via HTTP without restarting the container:

```bash
source .env
curl -X POST http://localhost:8000/api/v1/models/load \
  -H "X-API-Key: ${ML_API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{"model_name": "mistral-7b"}'
```

### 3. Inspecting Active Model Vitals
```bash
source .env
curl -s http://localhost:8000/api/v1/models/active \
  -H "X-API-Key: ${ML_API_KEY}" | jq .
```

---

## 📝 Prompt Compilation via Jinja2

Prompt templates reside in `services/ml/app/prompts/` and are compiled using Jinja2:
- `enhance_task.j2`: Structures raw bug descriptions into Gherkin acceptance criteria.
- `suggest_priority.j2`: Evaluates task severity and estimates agile priority.
- `summarise_sprint.j2`: Consolidates burndown velocity, completed points, and blocker notes into executive retrospectives.
- `analyse_timelogs.j2`: Audits logged intervals against estimated story points to surface bottlenecks.
- `ask.j2`: Injects project wiki articles and task context into retrieval-augmented prompts.
