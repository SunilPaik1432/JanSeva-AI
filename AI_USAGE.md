## v5.0.0 preview

Codex continued the uncommitted Antigravity implementation from 559cbcc, using local tests, Chromium, disposable Docker infrastructure and public source searches. The directory lists capabilities. The deterministic evaluation measures catalog and application behavior. It does not benchmark language-model quality. See [verification limits](docs/V5_RECOVERY.md).

# AI Usage & Verification Disclosure (v4.0.0)

## Engineering & Verification Disclosure
- Structured specifications were prepared with ChatGPT assistance, and Google Antigravity assisted with implementation, refactoring, debugging, test authoring, and documentation generation.
- Every local service, migration, calculator, ERP flow, Docker container, backup/restore script, static analyzer, Playwright E2E scenario, and load/mutation test reported as `VERIFIED_PASS` was directly executed in this workspace.
- External challenge submission, public cloud deployment, and git remote publishing remain manual user actions.

## Runtime AI Stack (INR 0 Local Inference)
- **Runtime:** Local Ollama (`http://127.0.0.1:11434` natively, `http://host.docker.internal:11434` inside Docker Compose)
- **Models:** `qwen2.5:3b` (warm default for fast grounded explanations), `qwen3:4b` (deep compare / reasoning with `think=False` suppression under bounded tokens), `nomic-embed-text:latest` (embeddings for Hybrid RAG)
- **Fallback:** Deterministic source-grounded templates handle Ollama unavailability cleanly without ever impersonating live LLM inference.
