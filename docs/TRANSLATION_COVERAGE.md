# JanSeva AI 6.0.0-rc2 translation coverage

2026-12-17. Direct dictionary audit before edits confirmed en/hi/mr 81, ur 53, 16 locales 50 and brx/mni/sat 29. After edits all 23 locales have 81 of 81 explicit nonempty keys. Comparing each non-English value to the English value found zero exact copies. No fallback counted. Vitest checks key presence, unknown keys and direction.

| Direction | Locale codes | Keys per locale |
|---|---|---|
| RTL | ur, ks, sd | 81 |
| LTR | en, hi, mr, gu, te, ta, kn, bn, pa, ml, or, as, brx, doi, kok, mai, mni, ne, sa, sat | 81 |

These are draft strings. Native speakers should review terminology, grammar and script choices. Dictionary coverage does not measure UI coverage. Chat, AI Studio, errors and some workspace controls still include inline English. Check long headers, warnings, forms and empty states in both directions at mobile widths before release.

RC2 final pass reused existing labels for chat document and application links plus the Office document filter. Bank and workflow text still needs localization.
