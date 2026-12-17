# JanSeva AI — Performance Benchmark Report (v4.0.0)

**Measurement Environment:** Windows local native stack (`127.0.0.1:8060` + `127.0.0.1:3060`, SQLite WAL, local Ollama on `http://127.0.0.1:11434` with `~4.16 GB` free RAM baseline).

## 1. v4.0.0 Live E2E & Concurrency Measurements
- **E2E Smoke & Critical Flows (`tests/e2e/verify_janseva.py`):** Health check `56 ms`, Scheme search `52 ms`, AI chat `63 ms` (deterministic/cached fast path during E2E).
- **Bounded Load Probe (`scripts/verify_v4_load_and_mutation.py`):** `24` concurrent requests (`concurrency=4`) to `/api/schemes/search`: **`0` errors**, **median `43 ms`**, **p95 `112 ms`**, **max `117 ms`**.

## 2. Qwen3 (`qwen3:4b`) vs `qwen2.5:3b` Diagnostic (`scripts/benchmark_qwen3_diagnostic.py`)
Measured directly against `http://127.0.0.1:11434`:
- **`qwen2.5:3b` Cold Load:** `3,897 ms` (`load_duration: 3,241 ms`, `eval_count: 140`, valid answer text returned).
- **`qwen2.5:3b` Warm Hit:** `377 ms` (`load_duration: 5 ms`).
- **`qwen3:4b` Model Switch Cold Load:** `13,058 ms` (`eval_count: 140`, `message.content == ""` because default `qwen3` thinking tokens consumed the `num_predict` budget before emitting visible answer tokens).
- **`qwen3:4b` Warm Call:** `6,225 ms`.
- **Circuit Breaker:** Verified automatic trip after failure threshold & immediate fallback to `qwen2.5:3b` (`345 ms`).
- **Root-Cause Fix Implemented:** [`backend/app/services/ollama_client.py`](file:///D:/Sunil-Resume-Projects/JanSeva-AI/backend/app/services/ollama_client.py) now passes `"think": False` when invoking `qwen3*` models so bounded `num_predict` generations emit direct answer tokens reliably, while `MultiModelRouter` maintains warm `qwen2.5:3b` affinity to avoid swapping overhead on 4 GB free RAM systems.

## 3. Historical v3.0.0 Native Latency Baseline
- Scheme Search: `5 ms` median; Deterministic Eligibility: `72 ms` median; ReportLab PDF Generation: `70 ms` median; Warm `qwen2.5:3b` uncached chat: `3,027 ms` (`5,081 ms` first call); Public Semantic Cache Hit: `90 ms`.
