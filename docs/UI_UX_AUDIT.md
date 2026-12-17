# JanSeva AI v4.0.1 — UI/UX Root-Cause Audit

**Baseline Inspected:** Commit `bec7329` (`v4.0.0`) -> **Fixed in `v4.0.1`**

## Root Causes Identified & Resolved
1. **Clobbered Hero Gradient (`globals.css` line 69 vs `page.tsx` line 116):** `.hero-grid-pattern` defined `background-image: radial-gradient(...)` after `@tailwind utilities`, completely overriding Tailwind's `bg-gradient-to-br from-[#06111e] via-[#0b1e36] to-[#0d6f68]`. Because no `background-color` fallback existed on the hero section, the container became transparent `#f4f7fb` while hero headline, description, `Check Eligibility`, and `Platform Guarantees` remained white (`contrast ratio 1.02–1.17`).
   - **Fix:** Replaced `.hero-grid-pattern` with `.hero-surface` using a solid `#0b1e36` fallback and layered multi-image CSS (`radial-gradient(...), linear-gradient(135deg, #06111e 0%, #0b1e36 52%, #0f5f5c 100%)`), plus an explicit `#071629/95` card surface for `Platform Guarantees`.
2. **Truncated Tailwind Color Scale (`tailwind.config.ts`):** Defining `teal: { 600, 500, 50 }` stripped default Tailwind `teal-100..400` and `teal-700..950` utilities, breaking classes such as `text-teal-300`, `text-teal-700`, `bg-teal-400`, and `bg-teal-500/20`.
   - **Fix:** Preserved full `tailwindcss/colors` (`...colors.teal`, `...colors.amber`) while pinning brand `teal-600` to `#0f766e` (`5.47:1` on white) and full `navy` palette (`50..950`).
3. **Sub-4.5:1 Muted & Emerald Utilities (`tokens.css` & `globals.css`):**
   - Light mode `--text-muted: #64748b` on `#f4f7fb` measured `4.43:1`, `text-rose-600` measured `4.49:1`, and `text-emerald-600`/`bg-emerald-600` measured `3.6–3.77:1`.
   - **Fix:** Raised `--text-muted` to `#475569` (`6.5:1+`), `--text-secondary` to `#334155` (`9.5:1+`), light `text-emerald-600` / `bg-emerald-600` to `#047857` (`5.48:1`), light `text-rose-600` to `#be123c` (`5.6:1+`), dark `text-teal-600` / `bg-teal-50` / `bg-emerald-50` / `bg-slate-100` to high-contrast dark pairs, native `<select>/<option>` styles for Windows Chromium, and `simplified/page.tsx` card text to full white (`#ffffff`).
4. **Sidebar, Shell, Mobile Truncation & Reusable UI Primitives (`AppShell.tsx`, `EnterpriseUI.tsx`, `CommandPalette.tsx`):**
   - Added standardized `Button` (`primary`, `secondary`, `teal`, `ghost`, `danger`) and `Card` (`default`, `elevated`, `muted`) variants, upgraded sidebar active left-border indicators, compact mobile language selector width (eliminating `"Ja..."` brand truncation at `390px`), `Escape` dismissal on `CommandPalette`, and high-contrast footer (`Enterprise v4.0.1`).
5. **Stale Asset Cache Process Hygiene (`scripts/stop.ps1`):** Added automatic cleanup of orphaned JanSeva backend/frontend processes on ports `8060`/`3060` so rebuilt static bundles never collide with stale processes.
