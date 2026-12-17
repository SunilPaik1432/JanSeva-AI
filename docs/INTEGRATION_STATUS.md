# JanSeva AI v4.0.0 — External & Platform Integration Status

| Integration | Status | Notes |
|---|---|---|
| Local Ollama (`http://127.0.0.1:11434`) | **VERIFIED** | `qwen2.5:3b`, `qwen3:4b`, `nomic-embed-text:latest` verified both natively and from inside Docker (`host.docker.internal:11434`). |
| Tesseract OCR (`5.4.0.20240606`) | **VERIFIED** | Local binary with `eng`, `hin`, `mar` language packs tested via `test_phase2.py`. |
| Standalone MCP Stdio Server | **VERIFIED** | Real `ClientSession` handshake (`tools/list`, `tools/call`, argument validation) verified in `test_phase2.py`. |
| PostgreSQL 16 + Docker Compose | **VERIFIED** | `janseva-ai-stack` healthy (`janseva-postgres`, `janseva-backend`, `janseva-frontend`), Alembic `c4e91f02a8d1`, `pg_dump` restore passed. |
| Official `.gov.in` / `.nic.in` Sources | **CURATED & SSRF-GUARDED LIVE RESEARCH** | 42 verified schemes across 44 sources + 1 explicitly unverified demo scheme; outbound fetcher blocks localhost/RFC1918/metadata IPs. |
| DigiLocker / UMANG / API Setu / BHASHINI / e-Sign | **BLOCKED_EXTERNAL_PERMISSION** | Production access requires official government entity onboarding & OAuth client credentials. Never spoofed. |
| KALNYX Challenge Portal (`KX-005`) | **BLOCKED_SOURCE_VERIFICATION** | Official challenge rules & portal fields not publicly verified; manual review required before submission. |
| GitHub Remote Push & Cloud CI | **BLOCKED_EXTERNAL_PERMISSION** | `.github/workflows/ci.yml` configured with `master` parity; push held per no-unauthorized-publish policy. |
