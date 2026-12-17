# JanSeva AI — Official Source Verification Policy

1. **No Fabrication:** Benefits, financial limits, deadlines, and official portal URLs are recorded only from verified public government sources (e.g., `.gov.in`, `.nic.in`, `jansamarth.in`, `standupmitra.in`).
2. **Explicit Uncertainty:** Any rule or deadline that cannot be confirmed is marked `UNVERIFIED` or `UNKNOWN` and excluded from deterministic `LIKELY_ELIGIBLE` outcomes.
3. **Traceable Knowledge Graph:** `KnowledgeRelation` records created by the platform preserve `is_inferred = false` and cite supporting official URLs.
4. **Source Versioning & Change Control:** Admin source refresh computes content SHA-256 checksums, detects drift against stored versions, and logs `SourceReviewTask` records for human review instead of silently changing eligibility logic.
5. **Independent Platform Disclaimer:** All AI answers, readiness scores, financial models, and reports remind citizens that final decisions rest solely with official government authorities.
