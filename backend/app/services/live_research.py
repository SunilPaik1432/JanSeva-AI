"""SSRF-protected live official government source retrieval & source versioning."""
import hashlib
import ipaddress
import re
import socket
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse
import httpx
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.models import GovernmentScheme, SchemeSource, SourceReviewTask, SourceVersion
from app.security.auth import sanitize_untrusted_text

settings = get_settings()

APPROVED_EXACT_HOSTS = {
    "myscheme.gov.in",
    "www.myscheme.gov.in",
    "india.gov.in",
    "www.india.gov.in",
    "jansamarth.in",
    "www.jansamarth.in",
    "standupmitra.in",
    "www.standupmitra.in",
    "cgtmse.in",
    "www.cgtmse.in",
    "maandhan.in",
    "www.maandhan.in",
    "nsmny.mahait.org",
}

APPROVED_SUFFIXES = (".gov.in", ".nic.in")
MAX_BYTES = 512 * 1024  # 512 KB cap
MAX_REDIRECTS = 3

_research_cache: Dict[str, Tuple[float, Dict[str, Any]]] = {}
CACHE_TTL_SECONDS = 300


def is_approved_official_host(host: str) -> bool:
    h = (host or "").strip().lower()
    if not h:
        return False
    return h in APPROVED_EXACT_HOSTS or h.endswith(APPROVED_SUFFIXES)


def validate_safe_outbound_url(url: str) -> Tuple[bool, str]:
    """Validate URL scheme, official allowlist, and resolved IP against SSRF targets."""
    try:
        parsed = urlparse(url.strip())
    except Exception:
        return False, "Malformed URL"

    if parsed.scheme not in ("https", "http"):
        return False, f"Unsupported scheme: {parsed.scheme}"

    host = (parsed.hostname or "").lower()
    if not host:
        return False, "Missing hostname"

    if host in ("localhost", "127.0.0.1", "::1") or host.endswith(".local"):
        return False, "Localhost targets are blocked"

    # Block direct IP literals and cloud metadata endpoints
    try:
        ip_obj = ipaddress.ip_address(host)
        if (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_multicast
            or ip_obj.is_reserved
        ):
            return False, f"Blocked non-public IP literal: {host}"
    except ValueError:
        pass

    if not is_approved_official_host(host):
        return False, f"Host '{host}' is not on the approved official government allowlist"

    # Resolve DNS and check every returned IP against private/link-local/loopback ranges
    try:
        infos = socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80))
        for info in infos:
            addr_str = info[4][0]
            ip_obj = ipaddress.ip_address(addr_str)
            if (
                ip_obj.is_private
                or ip_obj.is_loopback
                or ip_obj.is_link_local
                or ip_obj.is_multicast
                or ip_obj.is_reserved
            ):
                return False, f"Resolved IP {addr_str} is private/loopback/link-local"
    except (OSError, ValueError):
        return False, "Unable to validate destination address"

    return True, "OK"


def _extract_html_summary(html: str) -> Dict[str, str]:
    title_m = re.search(r"<title[^>]*>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
    title = re.sub(r"\s+", " ", title_m.group(1)).strip() if title_m else "Official Government Portal"
    # Strip scripts/styles and tags
    cleaned = re.sub(r"(?is)<(script|style).*?>.*?</\1>", " ", html)
    text = re.sub(r"<[^>]+>", " ", cleaned)
    text = re.sub(r"\s+", " ", text).strip()
    return {
        "title": sanitize_untrusted_text(title, max_len=200),
        "excerpt": sanitize_untrusted_text(text, max_len=1200),
    }


def fetch_official_url_safely(url: str) -> Dict[str, Any]:
    """Fetch an approved official government URL with SSRF & redirect validation and caching."""
    if not settings.ENABLE_LIVE_RESEARCH:
        return {"ok": False, "is_live": False, "error": "ENABLE_LIVE_RESEARCH feature flag is disabled"}

    now = time.time()
    cached = _research_cache.get(url)
    if cached and (now - cached[0]) < CACHE_TTL_SECONDS:
        out = dict(cached[1])
        out["from_cache"] = True
        out["is_live"] = False
        return out

    current_url = url.strip()
    visited = set()

    for _ in range(MAX_REDIRECTS + 1):
        ok, reason = validate_safe_outbound_url(current_url)
        if not ok:
            return {"ok": False, "is_live": False, "error": f"SSRF/Allowlist block: {reason}", "url": current_url}
        visited.add(current_url)
        try:
            with httpx.Client(follow_redirects=False, timeout=httpx.Timeout(8.0, connect=4.0)) as client:
                resp = client.get(current_url, headers={"User-Agent": "JanSevaAI-ResearchBot/1.0 (+informational)"})
                if resp.status_code in (301, 302, 303, 307, 308):
                    loc = resp.headers.get("location")
                    if not loc:
                        return {"ok": False, "is_live": False, "error": "Redirect missing Location header"}
                    next_url = urljoin(current_url, loc)
                    if next_url in visited:
                        return {"ok": False, "is_live": False, "error": "Redirect loop detected"}
                    current_url = next_url
                    continue

                raw_bytes = resp.content[:MAX_BYTES]
                text_body = raw_bytes.decode("utf-8", errors="ignore")
                parsed = _extract_html_summary(text_body)
                checksum = hashlib.sha256(raw_bytes).hexdigest()
                result = {
                    "ok": resp.status_code < 400,
                    "status_code": resp.status_code,
                    "url": current_url,
                    "title": parsed["title"],
                    "excerpt": parsed["excerpt"],
                    "checksum": checksum,
                    "retrieved_at": datetime.now(timezone.utc).isoformat(),
                    "is_live": True,
                    "from_cache": False,
                }
                _research_cache[url] = (now, result)
                return result
        except Exception as exc:
            return {"ok": False, "is_live": False, "error": str(exc)[:200], "url": current_url}

    return {"ok": False, "is_live": False, "error": "Exceeded maximum allowed redirects"}


def check_and_version_source(db: Session, source: SchemeSource) -> Dict[str, Any]:
    """Fetch source safely, compare checksum against latest SourceVersion, and flag changes."""
    res = fetch_official_url_safely(source.source_url)
    if not res.get("ok"):
        return {"source_id": source.id, "updated": False, "error": res.get("error")}

    checksum = res["checksum"]
    latest = (
        db.query(SourceVersion)
        .filter(SourceVersion.source_id == source.id)
        .order_by(SourceVersion.version_number.desc())
        .first()
    )
    next_ver = (latest.version_number + 1) if latest else 1
    changed = latest is not None and latest.content_checksum != checksum

    if latest is None or changed:
        diff_msg = (
            f"Content checksum changed from {latest.content_checksum[:12]} to {checksum[:12]}"
            if changed
            else "Initial baseline snapshot captured."
        )
        db.add(
            SourceVersion(
                source_id=source.id,
                version_number=next_ver,
                content_checksum=checksum,
                excerpt_snapshot=res["excerpt"][:800],
                diff_summary=diff_msg,
            )
        )
        if changed:
            source.verification_status = "REVIEW_REQUIRED"
            db.add(
                SourceReviewTask(
                    source_id=source.id,
                    reason=diff_msg,
                    status="OPEN",
                )
            )
    source.retrieved_at = datetime.now(timezone.utc)
    db.commit()
    return {"source_id": source.id, "changed": changed, "version": next_ver, "checksum": checksum}


def clear_research_cache() -> None:
    _research_cache.clear()
