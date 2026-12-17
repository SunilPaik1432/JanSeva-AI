# JanSeva AI v4.0.0 — Design System & UI Architecture

## Foundation & Tokens
- **Token File:** [`frontend/src/styles/tokens.css`](file:///D:/Sunil-Resume-Projects/JanSeva-AI/frontend/src/styles/tokens.css) imported via [`frontend/src/app/globals.css`](file:///D:/Sunil-Resume-Projects/JanSeva-AI/frontend/src/app/globals.css).
- **Visual Direction:** Deep Navy primary surfaces, Emerald/Teal civic trust accents, clean accessible neutral surfaces, restrained Amber warnings (never copying official government seals or branding).
- **Dark & Light Themes:** `.dark` class swaps `--bg-canvas`, `--bg-surface`, `--text-primary`, `--text-muted`, and `--border-subtle` tokens cleanly (`evidence/v4/21_dark_theme.png`).

## Reusable Enterprise Components & Navigation
- [`frontend/src/components/ui/EnterpriseUI.tsx`](file:///D:/Sunil-Resume-Projects/JanSeva-AI/frontend/src/components/ui/EnterpriseUI.tsx): `PageHeader`, `MetricTile`, `DataTable`, `VerifiedBadge`, `DisclaimerFooter`.
- [`frontend/src/components/CommandPalette.tsx`](file:///D:/Sunil-Resume-Projects/JanSeva-AI/frontend/src/components/CommandPalette.tsx): Global `Ctrl+K` quick-switcher across citizen, AI, ERP, finance, document, and admin routes.
- [`frontend/src/components/AppShell.tsx`](file:///D:/Sunil-Resume-Projects/JanSeva-AI/frontend/src/components/AppShell.tsx): Collapsible desktop/mobile navigation groups, top breadcrumbs, 23-language selector, theme toggle, `.skip-link`, and persistent independent platform disclaimer.
