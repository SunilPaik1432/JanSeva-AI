"""Phase 3 Knowledge Graph, Citizen Service Seeding, Policy Archive & Conflict Detection."""
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from app.models import (
    CitizenService,
    GovernmentScheme,
    KnowledgeEntity,
    KnowledgeRelation,
    PolicyArchiveRecord,
)
from app.services.scheme_seed_data_p3 import (
    ALL_INDIA_STATES_UTS,
    CITIZEN_SERVICES_DATA,
)


def _get_or_create_entity(
    db: Session,
    entity_key: str,
    entity_type: str,
    name: str,
    jurisdiction: Optional[str] = None,
    verification_status: str = "VERIFIED",
    source_url: Optional[str] = None,
    metadata_json: Optional[Dict[str, Any]] = None,
) -> KnowledgeEntity:
    ent = db.query(KnowledgeEntity).filter(KnowledgeEntity.entity_key == entity_key).first()
    if ent:
        return ent
    ent = KnowledgeEntity(
        entity_key=entity_key,
        entity_type=entity_type,
        name=name[:240],
        jurisdiction=jurisdiction,
        verification_status=verification_status,
        source_url=source_url,
        metadata_json=metadata_json or {},
    )
    db.add(ent)
    db.flush()
    return ent


def _ensure_relation(
    db: Session,
    src_id: int,
    tgt_id: int,
    relation_type: str,
    evidence_url: Optional[str] = None,
    is_inferred: bool = False,
) -> None:
    existing = (
        db.query(KnowledgeRelation)
        .filter(
            KnowledgeRelation.source_entity_id == src_id,
            KnowledgeRelation.target_entity_id == tgt_id,
            KnowledgeRelation.relation_type == relation_type,
        )
        .first()
    )
    if not existing:
        db.add(
            KnowledgeRelation(
                source_entity_id=src_id,
                target_entity_id=tgt_id,
                relation_type=relation_type,
                is_inferred=is_inferred,
                evidence_url=evidence_url,
                metadata_json={},
            )
        )


def seed_phase3_defaults(db: Session) -> None:
    """Idempotently populate Citizen Services, Policy Archive snapshots, and Knowledge Graph."""
    for svc in CITIZEN_SERVICES_DATA:
        if not db.query(CitizenService).filter(CitizenService.slug == svc["slug"]).first():
            db.add(CitizenService(**svc))

    if db.query(PolicyArchiveRecord).count() == 0:
        archives = [
            PolicyArchiveRecord(
                scheme_slug="pm-svanidhi",
                official_name="PM SVANidhi Street Vendor Working Capital Scheme",
                effective_date="2020-07 / Restructured up to 2030-03-31",
                source_url="https://pmsvanidhi.mohua.gov.in",
                version_label="Tranche Restructuring v2",
                summary="Original ₹10,000 / ₹20,000 / ₹50,000 progressive tranches updated under restructured guidelines to ₹15,000 (1st), ₹25,000 (2nd), and ₹50,000 (3rd), extended until March 31, 2030.",
                superseded_by="Restructured PM SVANidhi Guidelines",
                verification_status="VERIFIED",
            ),
            PolicyArchiveRecord(
                scheme_slug="atal-pension-yojana",
                official_name="Atal Pension Yojana (APY)",
                effective_date="2022-10-01",
                source_url="https://www.myscheme.gov.in",
                version_label="Income Taxpayer Exclusion Update",
                summary="Effective October 1, 2022, new enrolments to Atal Pension Yojana prohibit individuals who are or have been income tax payers.",
                superseded_by="PFRDA Tax-Payer Exclusion Notification",
                verification_status="VERIFIED",
            ),
        ]
        for a in archives:
            db.add(a)

    # Deterministic Source-Linked Knowledge Graph construction
    schemes = db.query(GovernmentScheme).all()
    for s in schemes:
        src_url = s.official_info_url or s.official_application_url
        scheme_ent = _get_or_create_entity(
            db,
            entity_key=f"scheme:{s.slug}",
            entity_type="scheme",
            name=s.short_name,
            jurisdiction=s.jurisdiction,
            verification_status=s.verification_status,
            source_url=src_url,
            metadata_json={"slug": s.slug, "official_name": s.official_name, "limit": s.financial_limit_display},
        )
        # Department / Authority
        auth_key = f"authority:{s.responsible_authority[:80].lower().replace(' ', '_')}"
        auth_ent = _get_or_create_entity(
            db, auth_key, "department", s.responsible_authority, s.jurisdiction, s.verification_status, src_url
        )
        _ensure_relation(db, scheme_ent.id, auth_ent.id, "SCHEME_ADMINISTERED_BY_DEPARTMENT", evidence_url=src_url)

        # State / Central jurisdiction
        state_label = s.state_name or "All India (Central)"
        st_ent = _get_or_create_entity(
            db, f"state:{state_label.lower().replace(' ', '_')}", "state", state_label, s.jurisdiction, "VERIFIED", src_url
        )
        _ensure_relation(db, scheme_ent.id, st_ent.id, "SCHEME_APPLIES_TO_STATE", evidence_url=src_url)

        # Required Documents
        for d in s.required_documents[:6]:
            doc_key = f"doc:{d.category.lower()}:{d.document_name[:50].lower().replace(' ', '_')}"
            doc_ent = _get_or_create_entity(
                db, doc_key, "document", d.document_name, None, s.verification_status, src_url, {"category": d.category}
            )
            _ensure_relation(db, scheme_ent.id, doc_ent.id, "SCHEME_REQUIRES_DOCUMENT", evidence_url=src_url)

    db.commit()


def query_knowledge_graph(
    db: Session,
    q: str = "",
    entity_type: Optional[str] = None,
    limit: int = 80,
) -> Dict[str, Any]:
    qry = db.query(KnowledgeEntity)
    if entity_type:
        qry = qry.filter(KnowledgeEntity.entity_type == entity_type)
    if q.strip():
        like = f"%{q.strip()}%"
        qry = qry.filter(KnowledgeEntity.name.ilike(like) | KnowledgeEntity.entity_key.ilike(like))
    entities = qry.limit(limit).all()
    entity_ids = {e.id for e in entities}

    rels_query = db.query(KnowledgeRelation)
    if entity_ids:
        rels = rels_query.filter(
            KnowledgeRelation.source_entity_id.in_(entity_ids) | KnowledgeRelation.target_entity_id.in_(entity_ids)
        ).limit(200).all()
    else:
        rels = []

    neighbor_ids = set()
    for r in rels:
        neighbor_ids.add(r.source_entity_id)
        neighbor_ids.add(r.target_entity_id)
    missing_ids = neighbor_ids - entity_ids
    if missing_ids:
        extra_ents = db.query(KnowledgeEntity).filter(KnowledgeEntity.id.in_(list(missing_ids))).all()
        entities.extend(extra_ents)

    return {
        "nodes": [
            {
                "id": e.id,
                "entity_key": e.entity_key,
                "entity_type": e.entity_type,
                "name": e.name,
                "jurisdiction": e.jurisdiction,
                "verification_status": e.verification_status,
                "source_url": e.source_url,
                "metadata": e.metadata_json,
            }
            for e in entities
        ],
        "edges": [
            {
                "id": r.id,
                "source": r.source_entity_id,
                "target": r.target_entity_id,
                "relation_type": r.relation_type,
                "is_inferred": r.is_inferred,
                "evidence_url": r.evidence_url,
            }
            for r in rels
        ],
        "disclaimer": "All knowledge graph links above derive strictly from cataloged source records (is_inferred=false).",
    }


def analyze_scheme_dependencies_and_conflicts(db: Session, scheme_ids: List[int]) -> Dict[str, Any]:
    schemes = db.query(GovernmentScheme).filter(GovernmentScheme.id.in_(scheme_ids)).all()
    doc_overlap: Dict[str, List[str]] = {}
    notes: List[Dict[str, Any]] = []

    for s in schemes:
        for d in s.required_documents:
            doc_overlap.setdefault(d.category, []).append(f"{s.short_name}: {d.document_name}")
        if s.verification_status != "VERIFIED":
            notes.append({
                "severity": "WARNING",
                "type": "UNVERIFIED_RECORD",
                "scheme": s.short_name,
                "message": f"{s.short_name} is marked {s.verification_status}. Confirm rules on official portal before relying.",
            })
        for exc in (s.exclusions or []):
            notes.append({
                "severity": "INFO",
                "type": "OFFICIAL_EXCLUSION",
                "scheme": s.short_name,
                "message": exc,
            })

    # Detect explicit mutual-exclusivity / registration dependency hints strictly grounded in rules
    slugs = {s.slug for s in schemes}
    if "pmegp-kvic" in slugs and "maharashtra-cmegp" in slugs:
        notes.append({
            "severity": "CAUTION",
            "type": "POTENTIAL_DUPLICATE_SUBSIDY",
            "scheme": "PMEGP & Maharashtra CMEGP",
            "message": "Government subsidy programmes for new micro-enterprises generally disallow claiming two central/state capital subsidies for the same project unit. Confirm non-duplication with DIC/KVIC.",
        })
    if "cgtmse-credit-guarantee" in slugs and "udyam-registration" not in slugs:
        notes.append({
            "severity": "DEPENDENCY",
            "type": "PREREQUISITE_REGISTRATION",
            "scheme": "CGTMSE Guarantee",
            "message": "Requires valid Udyam Registration before bank/MLI guarantee coverage.",
        })

    return {
        "schemes_analyzed": [{"id": s.id, "slug": s.slug, "short_name": s.short_name} for s in schemes],
        "shared_document_categories": doc_overlap,
        "findings": notes,
        "states_directory_count": len(ALL_INDIA_STATES_UTS),
    }
