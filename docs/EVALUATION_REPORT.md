# JanSeva AI — AI & Domain Evaluation Report (v4.0.0)

All three automated evaluation suites executed cleanly and passed **100%** both in `pytest` and via live Admin browser Playwright click-through (`/admin`):

- **12-Case Phase 2 Baseline Suite (`POST /api/admin/evaluations/run`):** **12/12 Passed**
- **50-Case Phase 3 Suite (`POST /api/admin/evaluations/run-v3`):** **50/50 Passed**
- **100-Case Enterprise v4 Suite (`POST /api/v4/eval/run-100`):** **100/100 Passed**
  - Scheme retrieval grounding & 43-scheme knowledge integrity (verified vs explicit unverified isolation)
  - Eligibility deterministic rule operators, tax/income/age guards & disclaimer checks
  - Financial & MSME Decimal precision (Crop Profit, PM Surya Ghar Solar Payback, EMI, ERP POS stock deduction)
  - Security & Office safety checks (SSRF blocks, CSV formula-injection neutralization, QR shortener warnings, PII redaction, NL SQL allowlist rejection)
  - Hypothesis property-based fuzz testing across EMI edge cases (caught and fixed `ZeroDivisionError` at extreme micro-rates in `business_suite.py`)
