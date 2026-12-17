from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from app.models import GovernmentScheme, SchemeEligibilityRule

DISCLAIMER_TEXT = (
    "JanSeva AI is an independent informational platform, not an official Government of India service. "
    "Screening results reflect rule matching against stored scheme records and are NOT an official approval or guarantee."
)


def _eval_rule(rule: SchemeEligibilityRule, profile: Dict[str, Any]) -> str:
    """Return 'MATCHED', 'UNMATCHED', or 'MISSING'."""
    attr = rule.attribute_name
    val = profile.get(attr, None)
    if val is None or val == "":
        return "MISSING"

    op = rule.operator
    expected = rule.expected_value

    try:
        if op == "exists":
            return "MATCHED" if bool(val) else "UNMATCHED"
        if op == "equals":
            if isinstance(val, str) and isinstance(expected, str):
                return "MATCHED" if val.strip().lower() == expected.strip().lower() else "UNMATCHED"
            return "MATCHED" if val == expected else "UNMATCHED"
        if op == "not_equals":
            if isinstance(val, str) and isinstance(expected, str):
                return "MATCHED" if val.strip().lower() != expected.strip().lower() else "UNMATCHED"
            return "MATCHED" if val != expected else "UNMATCHED"
        if op == "greater_than":
            return "MATCHED" if float(val) > float(expected) else "UNMATCHED"
        if op == "greater_than_or_equal":
            return "MATCHED" if float(val) >= float(expected) else "UNMATCHED"
        if op == "less_than":
            return "MATCHED" if float(val) < float(expected) else "UNMATCHED"
        if op == "less_than_or_equal":
            return "MATCHED" if float(val) <= float(expected) else "UNMATCHED"
        if op == "in":
            norm_val = val.strip().lower() if isinstance(val, str) else val
            norm_list = [x.strip().lower() if isinstance(x, str) else x for x in (expected or [])]
            return "MATCHED" if norm_val in norm_list else "UNMATCHED"
        if op == "not_in":
            norm_val = val.strip().lower() if isinstance(val, str) else val
            norm_list = [x.strip().lower() if isinstance(x, str) else x for x in (expected or [])]
            return "MATCHED" if norm_val not in norm_list else "UNMATCHED"
    except (TypeError, ValueError):
        return "MISSING"

    return "MISSING"


def evaluate_scheme_eligibility(scheme: GovernmentScheme, profile: Dict[str, Any]) -> Dict[str, Any]:
    """Deterministically evaluate a single scheme against a citizen profile."""
    matched_rules: List[Dict[str, Any]] = []
    unmatched_rules: List[Dict[str, Any]] = []
    missing_info: List[Dict[str, Any]] = []
    unverified_rules: List[Dict[str, Any]] = []

    for rule in scheme.eligibility_rules:
        rule_info = {
            "rule_key": rule.rule_key,
            "attribute": rule.attribute_name,
            "description": rule.description,
            "is_mandatory": rule.is_mandatory,
            "is_verified": rule.is_verified,
        }
        if not rule.is_verified:
            unverified_rules.append(rule_info)
            continue

        outcome = _eval_rule(rule, profile)
        if outcome == "MATCHED":
            matched_rules.append(rule_info)
        elif outcome == "UNMATCHED":
            unmatched_rules.append(rule_info)
        else:
            missing_info.append(rule_info)

    source_refs = [
        {
            "title": s.source_title,
            "url": s.source_url,
            "authority": s.authority,
            "verification_status": s.verification_status,
        }
        for s in scheme.sources
    ]

    # Determine status strictly without turning unknown or unverified rules into eligible
    if scheme.verification_status == "UNVERIFIED" or (not matched_rules and not unmatched_rules and unverified_rules):
        status = "MANUAL_VERIFICATION_REQUIRED"
        explanation = (
            f"{scheme.short_name} has unverified rules or status ({scheme.verification_status}). "
            "Excluded from definitive eligibility; please verify directly on the official portal."
        )
    elif any(r["is_mandatory"] for r in unmatched_rules):
        status = "NOT_MATCHED"
        explanation = (
            f"One or more mandatory criteria for {scheme.short_name} did not match your provided profile."
        )
    elif missing_info and not matched_rules:
        status = "INSUFFICIENT_INFORMATION"
        explanation = (
            f"Not enough profile details were provided to check criteria for {scheme.short_name}."
        )
    elif missing_info:
        status = "POTENTIALLY_ELIGIBLE"
        explanation = (
            f"Known criteria matched for {scheme.short_name}, but {len(missing_info)} attribute(s) still need confirmation."
        )
    elif unmatched_rules:
        status = "POTENTIALLY_ELIGIBLE"
        explanation = (
            f"Mandatory criteria matched for {scheme.short_name}, though optional/secondary criteria need review."
        )
    else:
        status = "LIKELY_ELIGIBLE"
        explanation = (
            f"All verified rules checked for {scheme.short_name} matched your provided profile."
        )

    known_count = len(matched_rules) + len(unmatched_rules)
    known_rule_match_ratio = round(len(matched_rules) / known_count, 2) if known_count > 0 else 0.0

    required_docs = [
        {"document_name": d.document_name, "category": d.category, "is_mandatory": d.is_mandatory}
        for d in scheme.required_documents
    ]

    next_steps = []
    if status in ("LIKELY_ELIGIBLE", "POTENTIALLY_ELIGIBLE"):
        next_steps.append(f"Review required documents ({len(required_docs)} listed) in the Document Center.")
        if scheme.official_application_url:
            next_steps.append(f"Confirm final scheme guidelines on {scheme.official_application_url}.")
    elif status == "INSUFFICIENT_INFORMATION":
        attrs = ", ".join(sorted({m["attribute"] for m in missing_info}))
        next_steps.append(f"Provide missing details ({attrs}) to complete screening.")
    else:
        next_steps.append("Check official portal guidelines for any special category exceptions.")

    return {
        "scheme_id": scheme.id,
        "slug": scheme.slug,
        "scheme_name": scheme.official_name,
        "short_name": scheme.short_name,
        "jurisdiction": scheme.jurisdiction,
        "state_name": scheme.state_name,
        "verification_status": scheme.verification_status,
        "status": status,
        "known_rule_match_ratio": known_rule_match_ratio,
        "match_ratio_definition": "Proportion of known verified rules matched (not government approval probability).",
        "matched_rules": matched_rules,
        "unmatched_rules": unmatched_rules,
        "missing_information": missing_info,
        "unverified_rules": unverified_rules,
        "required_documents": required_docs,
        "source_references": source_refs,
        "official_application_url": scheme.official_application_url,
        "explanation": explanation,
        "next_steps": next_steps,
        "disclaimer": DISCLAIMER_TEXT,
    }


def evaluate_all_schemes(
    db: Session,
    profile: Dict[str, Any],
    scheme_ids: Optional[List[int]] = None,
) -> List[Dict[str, Any]]:
    query = db.query(GovernmentScheme).filter(GovernmentScheme.is_active.is_(True))
    if scheme_ids:
        query = query.filter(GovernmentScheme.id.in_(scheme_ids))
    schemes = query.all()

    priority = {
        "LIKELY_ELIGIBLE": 0,
        "POTENTIALLY_ELIGIBLE": 1,
        "INSUFFICIENT_INFORMATION": 2,
        "MANUAL_VERIFICATION_REQUIRED": 3,
        "NOT_MATCHED": 4,
    }
    results = [evaluate_scheme_eligibility(s, profile) for s in schemes]
    results.sort(key=lambda r: (priority.get(r["status"], 5), -r["known_rule_match_ratio"], r["short_name"]))
    return results
