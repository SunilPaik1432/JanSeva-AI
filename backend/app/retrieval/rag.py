import math
import re
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from app.models import GovernmentScheme, KnowledgeChunk, KnowledgeDocument
from app.security.auth import sanitize_untrusted_text
from app.services.ollama_client import embed_text

NO_EVIDENCE_MESSAGE = (
    "I could not verify this information from the available official sources. "
    "Please confirm it through the relevant government portal."
)


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip())


def chunk_text(text: str, chunk_size: int = 550, overlap: int = 80) -> List[str]:
    clean = normalize_text(text)
    if not clean:
        return []
    words = clean.split(" ")
    chunks: List[str] = []
    step = max(20, chunk_size // 6 - overlap // 6)
    window = max(40, chunk_size // 6)
    for idx in range(0, len(words), step):
        piece = " ".join(words[idx : idx + window]).strip()
        if piece:
            chunks.append(piece)
        if idx + window >= len(words):
            break
    return chunks


def _tokenize(text: str) -> List[str]:
    return [w for w in re.findall(r"[a-zA-Z0-9\u0900-\u097F]+", (text or "").lower()) if len(w) > 1]


def _cosine_similarity(a: List[float], b: List[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def ingest_scheme_knowledge(db: Session, compute_embeddings: bool = False) -> int:
    """Create or refresh knowledge documents & chunks from database schemes."""
    schemes = db.query(GovernmentScheme).filter(GovernmentScheme.is_active.is_(True)).all()
    created_chunks = 0
    for scheme in schemes:
        existing = db.query(KnowledgeDocument).filter(KnowledgeDocument.scheme_id == scheme.id).first()
        if existing:
            continue

        primary_url = scheme.official_info_url or scheme.official_application_url or "https://www.myscheme.gov.in"
        rules_text = "; ".join(r.description for r in scheme.eligibility_rules)
        docs_text = "; ".join(d.document_name for d in scheme.required_documents)
        steps_text = "; ".join(f"Step {s.step_number}: {s.title} - {s.description}" for s in scheme.application_steps)
        exclusions_text = "; ".join(scheme.exclusions or [])

        full_text = (
            f"Scheme: {scheme.official_name} ({scheme.short_name}). "
            f"Jurisdiction: {scheme.jurisdiction} {scheme.state_name or 'India'}. "
            f"Authority: {scheme.responsible_authority}. "
            f"Verification Status: {scheme.verification_status}. "
            f"Overview: {scheme.detailed_description} "
            f"Benefits: {scheme.benefit_summary} Limit: {scheme.financial_limit_display or 'See official portal'}. "
            f"Eligibility Rules: {rules_text}. "
            f"Exclusions: {exclusions_text}. "
            f"Required Documents: {docs_text}. "
            f"Application Steps: {steps_text}. "
            f"Official Portal: {scheme.official_application_url or primary_url}."
        )

        kdoc = KnowledgeDocument(
            scheme_id=scheme.id,
            title=scheme.official_name,
            source_url=primary_url,
            language="en",
            verification_status=scheme.verification_status,
            raw_content=full_text,
        )
        db.add(kdoc)
        db.flush()

        for idx, piece in enumerate(chunk_text(full_text)):
            emb = embed_text(piece) if compute_embeddings else None
            db.add(
                KnowledgeChunk(
                    document_id=kdoc.id,
                    scheme_id=scheme.id,
                    chunk_index=idx,
                    chunk_text=piece,
                    source_url=primary_url,
                    verification_status=scheme.verification_status,
                    language="en",
                    embedding_json=emb,
                    chunk_metadata={
                        "short_name": scheme.short_name,
                        "slug": scheme.slug,
                        "jurisdiction": scheme.jurisdiction,
                        "state_name": scheme.state_name,
                    },
                )
            )
            created_chunks += 1
    db.commit()
    return created_chunks


def hybrid_retrieve(
    db: Session,
    query: str,
    top_k: int = 5,
    language: str = "en",
    use_semantic: bool = True,
) -> List[Dict[str, Any]]:
    """Hybrid keyword + optional local vector similarity retrieval with deduplication."""
    q_tokens = set(_tokenize(query))
    if not q_tokens:
        return []

    # A named programme should outrank generic terms such as savings or loan.
    acronyms = {token.lower() for token in re.findall(r"\b[A-Z]{3,12}\b", query)}
    chunks = db.query(KnowledgeChunk).all()
    if not chunks:
        return []

    q_vec: Optional[List[float]] = None
    if use_semantic and any(c.embedding_json for c in chunks):
        q_vec = embed_text(query)

    scored: List[Tuple[float, KnowledgeChunk]] = []
    for chunk in chunks:
        c_tokens = set(_tokenize(chunk.chunk_text))
        overlap = len(q_tokens & c_tokens)
        kw_score = overlap / max(1, math.sqrt(len(q_tokens) * max(1, len(c_tokens))))

        # Boost exact scheme short_name / slug keyword hits
        short_name = (chunk.chunk_metadata or {}).get("short_name", "").lower()
        for t in q_tokens:
            if len(t) >= 3 and t in short_name:
                kw_score += 0.35

        if acronyms.intersection(c_tokens):
            kw_score += 0.75

        vec_score = 0.0
        if q_vec and chunk.embedding_json:
            vec_score = max(0.0, _cosine_similarity(q_vec, chunk.embedding_json))

        combined = (0.65 * kw_score + 0.35 * vec_score) if q_vec else kw_score
        if combined > 0.05:
            scored.append((combined, chunk))

    scored.sort(key=lambda pair: pair[0], reverse=True)

    # Deduplicate per scheme_id (at most 2 chunks per scheme)
    results: List[Dict[str, Any]] = []
    seen_scheme_counts: Dict[Optional[int], int] = {}
    for score, chunk in scored:
        cnt = seen_scheme_counts.get(chunk.scheme_id, 0)
        if cnt >= 2:
            continue
        seen_scheme_counts[chunk.scheme_id] = cnt + 1
        results.append({
            "chunk_id": chunk.id,
            "document_id": chunk.document_id,
            "scheme_id": chunk.scheme_id,
            "short_name": (chunk.chunk_metadata or {}).get("short_name", "Government Scheme"),
            "source_url": chunk.source_url,
            "verification_status": chunk.verification_status,
            "retrieved_at": chunk.retrieved_at.isoformat() if chunk.retrieved_at else None,
            "language": chunk.language,
            "score": round(score, 4),
            "text": sanitize_untrusted_text(chunk.chunk_text, max_len=800),
        })
        if len(results) >= top_k:
            break

    return results
