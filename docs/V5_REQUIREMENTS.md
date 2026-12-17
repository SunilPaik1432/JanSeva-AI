# v5 preview requirement matrix

The 52 historical rows remain in MASTER_REQUIREMENTS_MATRIX.json. These additional rows track the current work. PASS applies only to the described test. No percentage is inferred for untested requirements.

| ID | Requirement | Status | Evidence or gap |
| --- | --- | --- | --- |
| P5-01 | Recovery of nine files | PASS | Archive listing checked against Git status at 559cbcc. |
| P5-02 | Historical requirements | PARTIAL | 52 earlier records retained. No standalone master prompt found. |
| P5-03 | Backend pytest | PASS | 32 passed, 26 warnings. |
| P5-04 | Ruff CI rules | PASS | E9, F63, F7 and F82 passed. |
| P5-05 | Full Ruff configuration | OPEN | 1,106 findings remain across app and tests. |
| P5-06 | Bandit | PASS | Zero findings and scan errors. OAuth bearer protocol literal annotated. |
| P5-07 | Catalog size | PASS | 105 unique slugs, including one synthetic record. |
| P5-08 | Official evidence | PARTIAL | Eight scoped checks. See V5_SOURCE_REVIEW.tsv for the pending 96. |
| P5-09 | Directory | PASS | 25 named capabilities with API paths or a chat link. |
| P5-10 | Independent agent behavior | OPEN | No validation of 25 independently executing AI models. |
| P5-11 | MCP discovery | PASS | 51 registrations, stdio listing and sample invocation. |
| P5-12 | MCP behavior | PARTIAL | Individual verification of every operation remains open. |
| P5-13 | Evaluation | PASS | 250 deterministic checks with distinct identifiers. |
| P5-14 | Revision 004 | PASS | PostgreSQL 16 upgraded through e91b34a7c210. |
| P5-15 | Revision 005 | PASS | PostgreSQL 16 reached b7198fa2d105 and seeded 105 records. |
| P5-16 | Deferred jobs | PASS | Separate worker, owner isolation, retry and queued execution tested. |
| P5-17 | Job recovery | PARTIAL | Recovery endpoint exercised. Multiworker crash and long-running lease scenarios pending. |
| P5-18 | Document collaboration | PASS | Read, edit, owner isolation and revocation tested. |
| P5-19 | Checklist sharing | PARTIAL | Ownership checked. Recipient workflow pending. |
| P5-20 | PDF text redaction | PASS | Synthetic text removal and malformed PDF tests. |
| P5-21 | Scans and layout retention | OPEN | Image and layout retention unsupported by text reconstruction. |
| P5-22 | Text editor | PASS | Versioned content and DOCX export exercised. |
| P5-23 | Spreadsheet | PASS | Formulas, invalid expressions and CSV download tested. |
| P5-24 | Office file import | OPEN | Native DOCX and XLSX round-trip editing pending. |
| P5-25 | Finance | PARTIAL | GST, deposit, prepayment and reference tax cases exercised. Surcharge and special rates excluded. |
| P5-26 | Claim screening | PASS | Fraud warning, insufficient evidence and PMJDY ranking checked. |
| P5-27 | Landing and dashboard | PASS | Separate public layout and authenticated workspace. |
| P5-28 | Navigation | PASS | Collapsible groups, search, command palette and mobile menu. |
| P5-29 | Module redesign | PARTIAL | Office, landing, finance, chat, documents and ERP changed. Further module-specific work remains. |
| P5-30 | Offline shell | PASS | Browser registration and offline fallback passed. Public allowlist excludes private routes. |
| P5-31 | Cache upgrades | PARTIAL | Scoped eviction and network-first navigation implemented. Upgrade from an installed v4 client still needs testing. |
| P5-32 | Themes | PASS | 16 viewport checks and 67 Chromium route/theme checks. |
| P5-33 | Localization | PARTIAL | 23 choices. New landing strings in English, Hindi, Marathi and Urdu. Other keys still fall back to English. |
| P5-34 | Privacy | PARTIAL | Grant checks, token-bound MCP tools and cache boundaries improved. Database content and email ownership need further hardening. |
| P5-35 | Browser workflow | PASS | 37 E2E checks plus the new office test. |
| P5-36 | Screenshots | PASS | Inspected desktop and mobile captures. Mobile clipping corrected. |
| P5-37 | Other browser engines | OPEN | Firefox and WebKit remain untested. |
| P5-38 | KALNYX | PARTIAL | Private draft only. Official rules, deadline and upload schema unconfirmed. |
| P5-39 | External publication | EXCLUDED | User explicitly prohibited submission and publication. |
| P5-40 | Release certification | OPEN | Preview only until open release gates are met. |
| P5-41 | Docker Compose smoke test | PASS | Isolated build and startup, PostgreSQL migration, API counts and office HTTP 200. No restore drill. |
| P5-42 | Service worker cache policy | PASS | Three Node tests cover eviction, private exclusions and offline refresh. |

See [recovery instructions](V5_RECOVERY.md), [source review](V5_SOURCE_REVIEW.tsv) and [the evidence directory](../evidence/v5/). Candidate links are search leads. Only the checked_field column records a specific reviewed claim. Seed status is inherited application metadata. The historical external integrations, microphone test, dual model residency, push and hosting constraints remain open or excluded by the user.
