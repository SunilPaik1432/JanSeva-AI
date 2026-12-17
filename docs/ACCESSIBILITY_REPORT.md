# JanSeva AI v4.0.0 — Accessibility & Multi-Viewport Verification Report

## Automated Checks (`tests/e2e/verify_janseva.py`)
- **Landmarks, Headings & Controls Audit:** Passed on live browser DOM (`PASS: Automated Accessibility Audit (landmarks, headings, aria-labels)`).
- **Skip Link & Keyboard Navigation:** `AppShell.tsx` exposes a `.skip-link` ("Skip to main content") targeting `#main-content` plus `Ctrl+K` / `Escape` keyboard shortcut support in `CommandPalette.tsx`.
- **RTL & Regional Fonts:** Noto Sans & Noto Sans Devanagari loaded cleanly in `globals.css`; `getTextDirection('ur' | 'ks')` enforces `dir="rtl"` via `AppContext.tsx` (verified by Vitest `src/lib/i18n.test.ts` `3/3`).
- **Accessibility Preferences:** Large text, high contrast, reduced motion, and Simplified Citizen Mode (`/simplified`) persist in `localStorage` and user preferences.

## Multi-Viewport Responsive Verification (Chromium 1259)
- **Desktop (`1280x800`+):** Passed across all 36 routes (`37/37` E2E checks).
- **Tablet (`768x1024`):** Verified zero horizontal overflow (`PASS: Tablet (768x1024) no horizontal overflow`).
- **Mobile (`390x844`):** Verified responsive sidebar drawer & zero horizontal overflow (`PASS: Mobile (390x844) responsive layout & zero overflow`); mobile screenshot saved to `evidence/v4/02_landing_mobile.png`.

## Honest Limitations
- Browser checks executed in Chromium (`chromium-1259`); Mozilla Firefox and WebKit Playwright binaries are not installed in the local cache.
- Physical hardware microphone voice input was not automated in headless Chromium (`MANUAL_VERIFICATION_REQUIRED`).
