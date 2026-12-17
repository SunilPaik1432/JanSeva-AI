# JanSeva AI — Security, Privacy & Scanner Report (v4.0.0)

## Static & Security Scanner Findings
- **Ruff (`ruff check app --select E9,F63,F7,F82`):** **All checks passed (`0` errors)**.
- **Bandit (`bandit -r app -ll`):** **`0` High findings** (resolved previous `B324` MD5 advisory in `app/agents/orchestrator.py` by upgrading to `hashlib.sha256`); **`1` Medium finding** (`B104` in `app/services/live_research.py:63`), which is the explicit SSRF deny-list tuple containing `"0.0.0.0"` to block unsafe outbound hosts (false positive).

## Application Security & Privacy Controls (v1–v4)
1. **Authentication, RBAC & Isolation:** PBKDF2-SHA256 hashed passwords, HttpOnly cookie / Bearer JWT tokens, `require_admin` RBAC guards, and strict per-user ownership isolation tested across citizen documents, checklists, family profiles, and v4 ERP inventory/POS records (`test_v4.py` cross-user 404 verification).
2. **RFC 6238 TOTP 2FA & Scoped API Keys:** Fernet-encrypted TOTP secrets (`user_two_factor`) and SHA-256 hashed API keys (`api_keys`).
3. **SSRF & Rate Limiting:** `validate_safe_outbound_url` rejects `localhost`, `127.0.0.1`, `0.0.0.0`, private RFC1918/link-local ranges, metadata endpoints, and non-HTTP schemes; sliding-window limiter enforces `HTTP 429` bursts cleanly per account (`test_phase3.py`).
4. **CSV Formula Injection & Read-Only NL Analytics:** `v4_office_ai.py` neutralizes leading `=`, `+`, `-`, `@`, `\t`, `\r` cells in exported CSVs with leading `'`; `v4_domains.py` NL analytics validates intents strictly against read-only ORM aggregate allowlists and rejects mutating SQL keywords (`DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`).
5. **QR / Shortener Link Checker & PII Redaction:** Flags shortened URLs (`bit.ly`, `tinyurl.com`, `t.co`), lookalike `.gov.in` domains, and unencrypted HTTP links (`v4_office_ai.py`); auto-redacts 12-digit IDs and PAN tokens before AI prompt injection or logging.
6. **Isolated Targeted Mutation Verification:** `3/3` injected mutations (`eligibility_greater_than_swap`, `emi_formula_corrupt`, `fraud_otp_disabled`) were killed (`exit_code=1`) by `pytest tests/test_janseva.py tests/test_v4.py`.
