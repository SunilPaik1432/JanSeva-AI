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

## Cloud candidate verification, 2026-12-17

Base 6197ef4 remains live. Local changes await approval. INR 0.

- Integration with MCP and the combined 500-case evaluation excluded yielded 54 passes and one OCR failure. After adding Hindi and Marathi Tesseract data to the test environment, OCR and two hosted regressions passed. Total unique passing tests 55. Three catalog and eligibility checks passed again after narrowing NCS evidence. Ruff E9/F63/F7/F82 passed.
- Mocked OpenAI-compatible completion through both chat endpoints with Ollama off, including Documents context, returned the served model. Tested consent blocking, profile exclusion, timeout and HTTP 429. Hosted responses are buffered. No live provider success claimed.
- TypeScript and Markdown rendering smoke passed, including escaped HTML and blocked javascript links. Production Next.js build completed 37/37 static generation steps. Backend Docker import and English, Hindi and Marathi OCR language discovery passed. Images predate the NCS metadata edit.
- Public homepage and /ready returned 200. Chromium at 375 x 812 showed no horizontal overflow and one service worker. Two synthetic accounts registered and logged in with Secure HttpOnly cookies. Dashboard, schemes and assessment returned 200. Both baseline chat requests used fallback. A synthetic stored text file matched twice, and another account received 404. Logout succeeded and dashboard returned 401 without bearer credentials. No restart or offline durability claim.
- PyPI version advisory checks found no active advisories for 23 direct and 64 transitive local packages. Docker Scout critical/high counts on existing local images were backend 2/10 and frontend 1/34. Revised frontend 0/0 after excluding npm from runtime. Revised backend 2/15 including Debian Perl CVE-2026-151128 and CVE-2026-151129 with no fix listed by Scout. Resolve or assess exposure before deployment. These are local images, not a scan of Render.
- Source review covers 22 records at field level, with 82 pending and one synthetic. https://ncs.gov.in/ supports no fees. Age not established. https://www.pib.gov.in/PressReleasePage.aspx?PRID=1917668 confirms the original MSSC window ended 31 March 2025. Existing production records were not edited.
- Pending live hosted validation, controlled restart, full multilingual and RTL review, screenshot workflow, physical devices and microphone, multiworker stress, external integrations and output quality across all 25 destinations. See V6_REQUIREMENTS.json for scope. Local logs under release are excluded from distribution.

## Security gate 2026-12-17 (supersedes cloud-rc image counts)

Release held. No push or deployment. Python 3.12 slim trixie base digest sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 still needed eight Debian updates. Installed glibc 2.41-12+deb13u6, OpenSSL 3.5.10-1~deb13u1 and passwd 1:4.17.5-0+deb13u1. Removed the curl CLI dependency from both health checks. Tesseract requires libcurl.

Docker Scout on janseva-security-gate:rc dropped from 2 critical and 15 high to 2 critical and 9 high. Scout listed no fixed version for these remaining trixie findings.

- Perl CVE-2026-151128 and CVE-2026-151129 (critical), CVE-2026-148636 (high). Debian marks perl-base essential. Both critical issues concern Module::Load. No Module/Load.pm under /usr and the module import failed. Keep the findings open pending disposition. See https://security-tracker.debian.org/tracker/CVE-2026-151128 and https://security-tracker.debian.org/tracker/CVE-2026-151129.
- Expat CVE-2026-141595, 137992, 141596, 118370, 117610 (high).
- Kerberos CVE-2026-144714, 137717, 144713 (high).

Isolated check passed with Python 3.12.16, PostgreSQL 16.16 on tmpfs, Alembic f3b1c8d2e904 and PORT 8079. Docker health passed. /ready, /health and /api/health returned 200. OCR recognized a synthetic number with eng+hin+mar loaded. AI modules imported, pip check and Compose validation passed. No production restart.

Google lists free standard input and output for gemini-3.5-flash-lite and redirects the old gemini-2.5-flash alias. See https://ai.google.dev/gemini-api/docs/pricing and https://ai.google.dev/gemini-api/docs/deprecations. No account quota or live inference check. No billing or model change.
