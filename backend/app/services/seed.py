from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.models import (
    ApplicationRecord,
    ApplicationStatusHistory,
    ChatMessage,
    ChatSession,
    DocumentChecklist,
    DocumentChecklistItem,
    EligibilityAssessment,
    GovernmentScheme,
    Notification,
    Role,
    SavedScheme,
    SchemeApplicationStep,
    SchemeBenefit,
    SchemeCategory,
    SchemeDocument,
    SchemeEligibilityRule,
    SchemeSource,
    SystemSetting,
    User,
    UserPreference,
    UserProfile,
)
from app.retrieval.rag import ingest_scheme_knowledge
from app.security.auth import hash_password
from app.services.eligibility import evaluate_all_schemes
from app.services.phase2_services import seed_phase2_defaults
from app.services.phase3_knowledge import seed_phase3_defaults
from app.services.scheme_seed_data import CATEGORIES, SCHEMES_DATA

settings = get_settings()


def seed_database(db: Session, compute_embeddings: bool = False) -> None:
    """Idempotently populate roles, schemes, synthetic demo citizen, admin, and knowledge chunks."""
    # 1. Roles
    citizen_role = db.query(Role).filter(Role.name == "citizen").first()
    if not citizen_role:
        citizen_role = Role(name="citizen", description="Standard citizen user")
        db.add(citizen_role)

    admin_role = db.query(Role).filter(Role.name == "admin").first()
    if not admin_role:
        admin_role = Role(name="admin", description="Platform administrator")
        db.add(admin_role)
    db.flush()

    # 2. Users (Synthetic demo citizen + env-configured admin)
    demo_user = db.query(User).filter(User.email == settings.DEMO_USER_EMAIL).first()
    if settings.APP_ENV.lower() == "production":
        demo_user = None
    elif not demo_user:
        demo_user = User(
            email=settings.DEMO_USER_EMAIL,
            full_name="Aarav Deshmukh (Demo Citizen)",
            password_hash=hash_password(settings.DEMO_USER_PASSWORD),
            role_id=citizen_role.id,
            is_active=True,
            is_demo=True,
        )
        db.add(demo_user)
        db.flush()
        db.add(
            UserProfile(
                user_id=demo_user.id,
                age=27,
                age_range="25-34",
                gender="Male",
                social_category="OBC",
                state="Maharashtra",
                district="Pune",
                residence_type="urban",
                education_level="Graduate",
                employment_status="Self-Employed",
                occupation="Small Bakery & Food Processing Unit",
                is_student=False,
                is_farmer=False,
                owns_business=True,
                enterprise_type="manufacturing",
                annual_income_range="Below ₹3,00,000",
                annual_income_inr=240000,
                is_taxpayer=False,
                has_landholding=False,
                disability_status=False,
            )
        )
        db.add(UserPreference(user_id=demo_user.id, language="en", theme="light"))

    admin_user = db.query(User).filter(User.email == settings.ADMIN_USER_EMAIL).first()
    if not admin_user and settings.APP_ENV.lower() != "production":
        admin_user = User(
            email=settings.ADMIN_USER_EMAIL,
            full_name="JanSeva Administrator",
            password_hash=hash_password(settings.ADMIN_USER_PASSWORD),
            role_id=admin_role.id,
            is_active=True,
            is_demo=False,
        )
        db.add(admin_user)
        db.flush()
        db.add(UserProfile(user_id=admin_user.id, state="Maharashtra"))
        db.add(UserPreference(user_id=admin_user.id, language="en", theme="light"))

    db.flush()

    # 3. Scheme Categories
    cat_map = {}
    for cat in CATEGORIES:
        existing_cat = db.query(SchemeCategory).filter(SchemeCategory.slug == cat["slug"]).first()
        if not existing_cat:
            existing_cat = SchemeCategory(**cat)
            db.add(existing_cat)
            db.flush()
        cat_map[cat["slug"]] = existing_cat.id

    # 4. Government Schemes
    now_utc = datetime.now(timezone.utc)
    scheme_map = {}
    for sdata in SCHEMES_DATA:
        existing_scheme = db.query(GovernmentScheme).filter(GovernmentScheme.slug == sdata["slug"]).first()
        if existing_scheme:
            scheme_map[sdata["slug"]] = existing_scheme
            continue

        scheme = GovernmentScheme(
            slug=sdata["slug"],
            official_name=sdata["official_name"],
            short_name=sdata["short_name"],
            category_id=cat_map[sdata["category_slug"]],
            jurisdiction=sdata["jurisdiction"],
            state_name=sdata.get("state_name"),
            responsible_authority=sdata["responsible_authority"],
            short_description=sdata["short_description"],
            detailed_description=sdata["detailed_description"],
            intended_beneficiaries=sdata.get("intended_beneficiaries", []),
            benefit_summary=sdata["benefit_summary"],
            financial_limit_display=sdata.get("financial_limit_display"),
            is_loan_scheme=sdata.get("is_loan_scheme", False),
            is_subsidy_scheme=sdata.get("is_subsidy_scheme", False),
            official_application_url=sdata.get("official_application_url"),
            official_info_url=sdata.get("official_info_url"),
            verification_status=sdata.get("verification_status", "UNVERIFIED"),
            last_verified_at=now_utc if sdata.get("verification_status") == "VERIFIED" else None,
            exclusions=sdata.get("exclusions", []),
            uncertainty_notes=sdata.get("uncertainty_notes"),
            faqs=sdata.get("faqs", []),
            translations=sdata.get("translations", {}),
        )
        db.add(scheme)
        db.flush()

        first_source_id = None
        for src in sdata.get("sources", []):
            ss = SchemeSource(
                scheme_id=scheme.id,
                source_title=src["source_title"],
                source_url=src["source_url"],
                authority=src["authority"],
                supported_fields=src.get("supported_fields", []),
                excerpt=src.get("excerpt"),
                retrieved_at=now_utc,
                verification_status=src.get("verification_status", "UNVERIFIED"),
                last_reviewed_at=now_utc if src.get("verification_status") == "VERIFIED" else None,
            )
            db.add(ss)
            db.flush()
            if first_source_id is None:
                first_source_id = ss.id

        for rule in sdata.get("rules", []):
            db.add(
                SchemeEligibilityRule(
                    scheme_id=scheme.id,
                    rule_key=rule["rule_key"],
                    attribute_name=rule["attribute_name"],
                    operator=rule["operator"],
                    expected_value=rule["expected_value"],
                    description=rule["description"],
                    is_mandatory=rule.get("is_mandatory", True),
                    is_verified=rule.get("is_verified", False),
                    source_id=first_source_id,
                )
            )

        for doc in sdata.get("documents", []):
            db.add(SchemeDocument(scheme_id=scheme.id, **doc))

        for ben in sdata.get("benefits", []):
            db.add(SchemeBenefit(scheme_id=scheme.id, **ben))

        for step in sdata.get("steps", []):
            db.add(SchemeApplicationStep(scheme_id=scheme.id, **step))

        scheme_map[sdata["slug"]] = scheme

    db.flush()

    # 5. Synthetic Demo Workspace Data (clearly labeled synthetic demo records)
    if demo_user and db.query(SavedScheme).filter(SavedScheme.user_id == demo_user.id).count() == 0:
        mudra = scheme_map.get("pm-mudra-yojana")
        pmegp = scheme_map.get("pmegp-kvic")
        udyam = scheme_map.get("udyam-registration")
        if mudra:
            db.add(SavedScheme(user_id=demo_user.id, scheme_id=mudra.id, notes="Exploring Kishore tier for bakery equipment."))
        if pmegp:
            db.add(SavedScheme(user_id=demo_user.id, scheme_id=pmegp.id, notes="Compare 25% urban special-category subsidy."))
        if udyam:
            db.add(SavedScheme(user_id=demo_user.id, scheme_id=udyam.id, notes="Free MSME registration prerequisite."))

        # Synthetic Eligibility Assessment
        demo_profile = {
            "age": 27,
            "state": "Maharashtra",
            "residence_type": "urban",
            "owns_business": True,
            "enterprise_type": "manufacturing",
            "is_student": False,
            "is_farmer": False,
            "is_taxpayer": False,
            "annual_income_inr": 240000,
        }
        eval_results = evaluate_all_schemes(db, demo_profile)
        likely_cnt = sum(1 for r in eval_results if r["status"] == "LIKELY_ELIGIBLE")
        pot_cnt = sum(1 for r in eval_results if r["status"] == "POTENTIALLY_ELIGIBLE")
        db.add(
            EligibilityAssessment(
                user_id=demo_user.id,
                title="Demo Assessment — Pune Micro-Enterprise Profile",
                profile_snapshot=demo_profile,
                results_summary=eval_results[:6],
                likely_eligible_count=likely_cnt,
                potentially_eligible_count=pot_cnt,
            )
        )

        # Synthetic Document Checklist
        if pmegp:
            chk = DocumentChecklist(
                user_id=demo_user.id,
                scheme_id=pmegp.id,
                title="PMEGP Preparation Checklist (Synthetic Demo)",
            )
            db.add(chk)
            db.flush()
            for idx, d in enumerate(pmegp.required_documents):
                db.add(
                    DocumentChecklistItem(
                        checklist_id=chk.id,
                        document_name=d.document_name,
                        category=d.category,
                        status="AVAILABLE" if idx == 0 else "PENDING",
                        is_mandatory=d.is_mandatory,
                        notes=d.notes,
                    )
                )

            app_rec = ApplicationRecord(
                user_id=demo_user.id,
                scheme_id=pmegp.id,
                checklist_id=chk.id,
                scheme_name_snapshot=pmegp.official_name,
                reference_number="DEMO-REF-PMEGP-001",
                status="DOCUMENTS_PENDING",
                target_date="2026-12-30",
                notes="Synthetic demo application tracker entry — preparing Detailed Project Report.",
                is_user_managed=True,
            )
            db.add(app_rec)
            db.flush()
            db.add(
                ApplicationStatusHistory(
                    application_id=app_rec.id,
                    previous_status=None,
                    new_status="PLANNING",
                    note="Initial demo tracker created.",
                )
            )
            db.add(
                ApplicationStatusHistory(
                    application_id=app_rec.id,
                    previous_status="PLANNING",
                    new_status="DOCUMENTS_PENDING",
                    note="Gathering DPR and category certificates.",
                )
            )

        # Synthetic Example Chat Session
        chat_sess = ChatSession(
            user_id=demo_user.id,
            title="Example: MSME Loan Options (Demo)",
            language="en",
            is_demo_example=True,
        )
        db.add(chat_sess)
        db.flush()
        db.add(
            ChatMessage(
                session_id=chat_sess.id,
                role="user",
                content="What government schemes are available for small businesses?",
                language="en",
            )
        )
        db.add(
            ChatMessage(
                session_id=chat_sess.id,
                role="assistant",
                content=(
                    "**[Example Demo Record]** Based on verified records in JanSeva AI:\n\n"
                    "1. **Pradhan Mantri MUDRA Yojana (PMMY)** — Collateral-free loans up to ₹20 lakh across Shishu, Kishore, Tarun, and Tarun Plus tiers via JanSamarth (https://www.jansamarth.in).\n"
                    "2. **PMEGP** — Credit-linked margin money subsidy (15% to 35%) for new manufacturing (up to ₹50 lakh) and service units (up to ₹20 lakh) via https://pmegp.msme.gov.in.\n"
                    "3. **Udyam Registration** — 100% free official MSME registration at https://udyamregistration.gov.in.\n\n"
                    "*Disclaimer: JanSeva AI is an independent informational platform; final eligibility and sanction depend on the official portal and bank appraisal.*"
                ),
                language="en",
                citations=[
                    {"title": "JanSamarth Official Portal", "url": "https://www.jansamarth.in", "verification_status": "VERIFIED"},
                    {"title": "PMEGP Portal", "url": "https://pmegp.msme.gov.in", "verification_status": "VERIFIED"},
                ],
                model_used="seeded_example",
                fallback_used=False,
            )
        )

        # Notifications
        db.add(
            Notification(
                user_id=demo_user.id,
                title="Checklist items pending",
                message="You have pending documents in your PMEGP Preparation Checklist.",
                category="checklist",
                related_url="/documents",
                is_read=False,
            )
        )
        db.add(
            Notification(
                user_id=demo_user.id,
                title="Unverified example scheme flagged",
                message="Regional MSME Grant (Unverified Example) requires official source confirmation before relying on it.",
                category="source_warning",
                related_url="/schemes/state-innovation-grant-example",
                is_read=False,
            )
        )

    # 6. System Settings
    if not db.query(SystemSetting).filter(SystemSetting.key == "platform_disclaimer").first():
        db.add(
            SystemSetting(
                key="platform_disclaimer",
                value={
                    "text": "JanSeva AI is an independent informational platform, not an official Government of India service. Final eligibility and approvals are determined by the respective government authorities."
                },
                description="Mandatory independent platform disclaimer",
            )
        )

    db.commit()

    # 7. Ingest knowledge chunks for RAG & Phase 2 defaults
    ingest_scheme_knowledge(db, compute_embeddings=compute_embeddings)
    seed_phase2_defaults(db)
    seed_phase3_defaults(db)
