import re
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

OFFICIAL_SUFFIXES = (".gov.in", ".nic.in")
OFFICIAL_EXACT_HOSTS = {
    "myscheme.gov.in",
    "pmkisan.gov.in",
    "pmvishwakarma.gov.in",
    "scholarships.gov.in",
    "udyamregistration.gov.in",
    "pmegp.msme.gov.in",
    "maha-cmegp.gov.in",
    "mahadbt2.maharashtra.gov.in",
    "mahadbt.maharashtra.gov.in",
    "pmsvanidhi.mohua.gov.in",
    "pmfby.gov.in",
    "pmaymis.gov.in",
    "pmjay.gov.in",
    "beneficiary.nha.gov.in",
    "ncs.gov.in",
    "skillindiadigital.gov.in",
    "apprenticeshipindia.gov.in",
    "jansamarth.in",
    "standupmitra.in",
    "jansuraksha.gov.in",
    "financialservices.gov.in",
}

SHORTENER_DOMAINS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "rb.gy", "is.gd", "ow.ly", "cutt.ly"}


def analyze_suspicious_content(text: str, url: Optional[str] = None) -> Dict[str, Any]:
    """Deterministic fraud-awareness indicator check. Does NOT visit external URLs."""
    indicators: List[Dict[str, str]] = []
    combined = f"{text or ''} {url or ''}".strip()
    lower = combined.lower()

    if re.search(r"(advance\s+fee|processing\s+fee|registration\s+fee|security\s+deposit|pay\s*₹?\s*\d+|upi\s+to\s+claim)", lower):
        indicators.append({
            "code": "ADVANCE_FEE_REQUEST",
            "severity": "HIGH",
            "title": "Request for Advance or Processing Fee",
            "detail": "Official portals like Udyam, PM-KISAN, NSP, and NCS do not ask citizens to pay private processing fees or UPI transfers to unlock grants or loans.",
        })

    if re.search(r"(\botp\b|one[- ]time\s+password|mpin|upi\s+pin|cvv|atm\s+pin|share\s+password)", lower):
        indicators.append({
            "code": "OTP_OR_CREDENTIAL_REQUEST",
            "severity": "HIGH",
            "title": "OTP, PIN, or Password Solicitation",
            "detail": "Never share OTPs, bank PINs, or passwords with callers, WhatsApp contacts, or unofficial websites.",
        })

    if re.search(
        r"(guaranteed\s+(?:\d+%\s+)?(?:government\s+|govt\s+|loan\s+)?approval|100%\s+(?:government\s+)?(?:loan\s+)?approval|instant\s+sanction\s+without\s+verification|pre-approved\s+govt\s+grant)",
        lower,
    ):
        indicators.append({
            "code": "GUARANTEED_APPROVAL_CLAIM",
            "severity": "HIGH",
            "title": "Guaranteed Approval Claim",
            "detail": "Government schemes and banks require eligibility verification; no third party can guarantee government or loan approval.",
        })

    if re.search(r"(urgent|within\s+\d+\s+hours|expires\s+today|last\s+chance|immediately\s+click|account\s+will\s+be\s+blocked)", lower):
        indicators.append({
            "code": "ARTIFICIAL_URGENCY",
            "severity": "MEDIUM",
            "title": "Unusual Urgency / Pressure Language",
            "detail": "Artificial urgency is commonly used to rush citizens before they verify on official .gov.in portals.",
        })

    if re.search(r"(whatsapp\s+only|call\s+agent|private\s+subsidy\s+agent|50%\s+flat\s+cashback\s+subsidy)", lower):
        indicators.append({
            "code": "UNVERIFIED_INTERMEDIARY",
            "severity": "MEDIUM",
            "title": "Unofficial Intermediary / Unverified Subsidy Claim",
            "detail": "Verify scheme guidelines independently through official .gov.in portals or Common Service Centres (CSCs).",
        })

    # Extract URLs from both explicit url field and text body
    urls_to_check: List[str] = []
    if url and url.strip():
        urls_to_check.append(url.strip())
    urls_to_check.extend(re.findall(r"https?://[^\s]+", text or ""))

    for candidate in urls_to_check:
        parsed = urlparse(candidate if "://" in candidate else f"https://{candidate}")
        host = (parsed.hostname or "").lower()
        if not host:
            continue
        if host in SHORTENER_DOMAINS:
            indicators.append({
                "code": "SHORTENED_URL",
                "severity": "HIGH",
                "title": "Shortened or Concealed URL",
                "detail": f"Shortened URL ({host}) hides the destination domain. Official schemes use transparent .gov.in or designated domains.",
            })
        elif any(kw in host for kw in ("pmkisan", "mudra", "udyam", "pmegp", "vishwakarma", "mahadbt", "pmjay", "svanidhi", "scholarships", "gov")) and not (
            host.endswith(OFFICIAL_SUFFIXES) or host in OFFICIAL_EXACT_HOSTS
        ):
            indicators.append({
                "code": "LOOKALIKE_DOMAIN",
                "severity": "HIGH",
                "title": "Suspicious or Lookalike Domain",
                "detail": f"Domain '{host}' resembles government scheme names but is NOT an official .gov.in/.nic.in domain.",
            })
        elif parsed.scheme == "http":
            indicators.append({
                "code": "INSECURE_HTTP",
                "severity": "MEDIUM",
                "title": "Unencrypted HTTP Link",
                "detail": f"URL '{host}' uses insecure http:// rather than https://.",
            })

    if indicators:
        has_high = any(i["severity"] == "HIGH" for i in indicators)
        classification = "Warning signs detected"
        summary = (
            "High-risk warning signs were detected. Do NOT share OTPs, Aadhaar/PAN, or send money. Verify independently on official .gov.in portals."
            if has_high
            else "Potential warning signs detected. Independent verification on official government portals is strongly recommended."
        )
    else:
        classification = "No listed warning signs detected"
        summary = (
            "No listed automated warning patterns matched, but absence of warning signs does NOT prove legitimacy. "
            "Always verify URLs and scheme offers directly on official .gov.in portals."
        )

    return {
        "classification": classification,
        "summary": summary,
        "indicators": indicators,
        "official_verification_suggestions": [
            "Confirm scheme details directly on https://www.myscheme.gov.in or the ministry's .gov.in website.",
            "Check official credit portal https://www.jansamarth.in for central loan programmes.",
            "Report suspected cyber/financial fraud on the National Cyber Crime Reporting Portal (https://cybercrime.gov.in) or helpline 1930.",
        ],
        "disclaimer": (
            "JanSeva AI did not visit any external URL. Automated checks flag common warning patterns only and cannot guarantee whether a message is legitimate or fraudulent."
        ),
    }
