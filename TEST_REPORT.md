# JanSeva AI — Verification & Test Report (v4.0.1)

**Disclaimer:** JanSeva AI is an independent informational platform, not an official Government of India service. Final eligibility and approvals are determined by the respective government authorities.

## Live Executed Verification Results (v4.0.1 Latest)

| Check Suite | Command / Target | Result |
|---|---|---|
| WCAG Multi-Viewport Contrast Audit (Light & Dark) | `scripts/verify_v4_1_visual_contrast.py` across `360x800`, `390x844`, `412x915`, `768x1024`, `1024x768`, `1280x800`, `1440x900`, `1920x1080` | **16/16 Passed** (`0` contrast errors, `0` horizontal overflow) |
| All-Route Theme Contrast Audit (Light & Dark) | `scripts/verify_v4_1_visual_contrast.py` across all 31 Citizen/Public routes + Command Palette + `/admin` | **65/65 Passed** (`0` issues, `0` overflow) |
| Live Browser Playwright E2E + A11y + Multi-Viewport + PWA Offline | `tests/e2e/verify_janseva.py` (`Ollama: True`) | **37/37 Passed** (`health 76ms`, `search 33ms`, `chat 160ms`) |
| Frontend ESLint & TypeScript | `npm.cmd run lint; npx.cmd tsc --noEmit` | **0 errors, 0 warnings** |
| Frontend Unit Tests (`Vitest`) | `npm.cmd test -- --run` (`src/lib/i18n.test.ts` — 23 locales + `ur`/`ks` RTL) | **3/3 Passed** |
| Next.js Production Build | `npm.cmd run build` | **36/36 Routes Compiled** |
| Backend Pytest + Hypothesis + SQLite Backup/Restore | `backend\.venv\Scripts\pytest.exe -q` | **23/23 Passed** (`25.63s`, verified on v4.0.0 backend — unchanged in v4.0.1) |
| Static & Security Scanners (`ruff`, `bandit`) | `ruff check app --select E9,F63,F7,F82`; `bandit -r app -ll` | **0 critical/High issues** (1 benign B104 `"0.0.0.0"` SSRF blocklist item) |
| Bounded Concurrency & Targeted Mutation Suite | `scripts/verify_v4_load_and_mutation.py` | **24/24 load (43ms median, 0 errors); 3/3 mutations killed; CLI exit 0** |
| Docker Compose + PostgreSQL 16 Live Stack & `pg_dump` Restore | `docker compose -p janseva-ai-stack up -d --build` | **3/3 Containers Healthy**; Alembic `c4e91f02a8d1` (`76` PG tables); restart persistence & restore (`43` schemes) **Passed** |

## Honest Environmental & External Limitations
- **Cross-Browser Playwright:** Verified thoroughly on `chromium-1259`; Firefox & WebKit binaries are not installed locally (`BLOCKED_DEPENDENCY`).
- **Voice Input Microphone:** UI, permissions disclosure & Read-Aloud synthesis passed; physical microphone hardware capture requires live human hardware test (`MANUAL_VERIFICATION_REQUIRED`).
- **External Integrations & Challenge Portal:** DigiLocker/UMANG/API Setu/BHASHINI/e-Sign (`BLOCKED_EXTERNAL_PERMISSION`), remote GitHub push (`BLOCKED_EXTERNAL_PERMISSION`), public cloud hosting (`INR 0` / `BLOCKED_EXTERNAL_PERMISSION`), dual hot LLM co-residency (`BLOCKED_HARDWARE` ~4.16 GB free RAM), and KALNYX rules (`BLOCKED_SOURCE_VERIFICATION`) remain unexecuted honestly in [`docs/MASTER_REQUIREMENTS_MATRIX.md`](file:///D:/Sunil-Resume-Projects/JanSeva-AI/docs/MASTER_REQUIREMENTS_MATRIX.md).
