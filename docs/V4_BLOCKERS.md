# JanSeva AI v4.0.0 — Active Blockers & Environmental Constraints

| ID | Category | Description | Disposition |
|---|---|---|---|
| BLK-01 | Browser Engines | Only Chromium (`chromium-1259`) is cached locally in `ms-playwright`. Firefox & WebKit binaries are not installed. | Documented; run cross-viewport & responsive tests on Chromium cleanly (`<=1` engine caveat in report). |
| BLK-02 | Physical Microphone | Automated browser suite runs headless without hardware microphone input. | SpeechRecognition UI, permissions error handling, read-aloud, and disclosure verified; physical microphone requires manual test (`MANUAL_VERIFICATION_REQUIRED`). |
| BLK-03 | Gov APIs (DigiLocker / UMANG / API Setu / BHASHINI) | Production government API integrations require official entity onboarding/OAuth client credentials. | Documented as `BLOCKED_EXTERNAL_PERMISSION`; zero mocked government APIs used, verified official links & preparation checklists provided instead. |
| BLK-04 | KALNYX Challenge Rules | Official KALNYX Build Challenge 2026 rules/submission portal fields for `KX-005` are not publicly indexed. | Marked `BLOCKED_SOURCE_VERIFICATION`; never fabricated. |
| BLK-05 | Remote GitHub Actions | Unauthorized public push to GitHub is explicitly prohibited (`PART 09`). | Run complete local CI equivalents; document remote trigger pending user authorization. |
| BLK-06 | Host RAM (~4.1–4.3 GB Free) | `qwen3:4b` (2.5 GB) + `qwen2.5:3b` (1.9 GB) cannot reside simultaneously without paging/timeout. | Sequential model routing (`MultiModelRouter`), warm `qwen2.5:3b` affinity, and measured Qwen3 diagnostic trace. |
