from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    LargeBinary,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from app.db.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(String(255), nullable=True)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(150), nullable=False)
    password_hash = Column(String(255), nullable=False)
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_demo = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    role = relationship("Role")
    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    preferences = relationship("UserPreference", back_populates="user", uselist=False, cascade="all, delete-orphan")


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    age = Column(Integer, nullable=True)
    age_range = Column(String(40), nullable=True)
    gender = Column(String(30), nullable=True)
    social_category = Column(String(40), nullable=True)
    state = Column(String(80), nullable=True)
    district = Column(String(80), nullable=True)
    residence_type = Column(String(20), nullable=True)  # rural | urban
    education_level = Column(String(80), nullable=True)
    employment_status = Column(String(80), nullable=True)
    occupation = Column(String(120), nullable=True)
    is_student = Column(Boolean, default=False, nullable=False)
    is_farmer = Column(Boolean, default=False, nullable=False)
    owns_business = Column(Boolean, default=False, nullable=False)
    enterprise_type = Column(String(60), nullable=True)  # manufacturing | service | trading | artisan | none
    annual_income_range = Column(String(60), nullable=True)
    annual_income_inr = Column(Integer, nullable=True)
    is_taxpayer = Column(Boolean, nullable=True)
    has_landholding = Column(Boolean, nullable=True)
    disability_status = Column(Boolean, default=False, nullable=False)
    additional_attributes = Column(JSON, default=dict, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="profile")


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    language = Column(String(10), default="en", nullable=False)  # en | hi | mr
    theme = Column(String(15), default="light", nullable=False)  # light | dark
    email_notifications = Column(Boolean, default=False, nullable=False)
    in_app_notifications = Column(Boolean, default=True, nullable=False)
    save_chat_history = Column(Boolean, default=True, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="preferences")


class SchemeCategory(Base):
    __tablename__ = "scheme_categories"

    id = Column(Integer, primary_key=True)
    slug = Column(String(60), unique=True, nullable=False, index=True)
    name = Column(String(120), nullable=False)
    name_hi = Column(String(120), nullable=True)
    name_mr = Column(String(120), nullable=True)
    description = Column(Text, nullable=True)
    icon_name = Column(String(50), nullable=True)


class GovernmentScheme(Base):
    __tablename__ = "government_schemes"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(120), unique=True, nullable=False, index=True)
    official_name = Column(String(255), nullable=False, index=True)
    short_name = Column(String(100), nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("scheme_categories.id"), nullable=False, index=True)
    jurisdiction = Column(String(30), nullable=False, index=True)  # central | state
    state_name = Column(String(80), nullable=True, index=True)
    responsible_authority = Column(String(255), nullable=False)
    short_description = Column(Text, nullable=False)
    detailed_description = Column(Text, nullable=False)
    intended_beneficiaries = Column(JSON, default=list, nullable=False)
    benefit_summary = Column(Text, nullable=False)
    financial_limit_display = Column(String(255), nullable=True)
    is_loan_scheme = Column(Boolean, default=False, nullable=False)
    is_subsidy_scheme = Column(Boolean, default=False, nullable=False)
    official_application_url = Column(String(500), nullable=True)
    official_info_url = Column(String(500), nullable=True)
    verification_status = Column(String(30), default="UNVERIFIED", nullable=False, index=True)
    last_verified_at = Column(DateTime(timezone=True), nullable=True)
    exclusions = Column(JSON, default=list, nullable=False)
    uncertainty_notes = Column(Text, nullable=True)
    faqs = Column(JSON, default=list, nullable=False)
    translations = Column(JSON, default=dict, nullable=False)  # {"hi": {...}, "mr": {...}}
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    category = relationship("SchemeCategory")
    sources = relationship("SchemeSource", back_populates="scheme", cascade="all, delete-orphan")
    eligibility_rules = relationship("SchemeEligibilityRule", back_populates="scheme", cascade="all, delete-orphan")
    required_documents = relationship("SchemeDocument", back_populates="scheme", cascade="all, delete-orphan")
    benefits = relationship("SchemeBenefit", back_populates="scheme", cascade="all, delete-orphan")
    application_steps = relationship("SchemeApplicationStep", back_populates="scheme", cascade="all, delete-orphan")


class SchemeSource(Base):
    __tablename__ = "scheme_sources"

    id = Column(Integer, primary_key=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    source_title = Column(String(255), nullable=False)
    source_url = Column(String(500), nullable=False)
    authority = Column(String(255), nullable=False)
    supported_fields = Column(JSON, default=list, nullable=False)
    excerpt = Column(Text, nullable=True)
    publication_or_update_date = Column(String(60), nullable=True)
    retrieved_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    verification_status = Column(String(30), default="UNVERIFIED", nullable=False)
    last_reviewed_at = Column(DateTime(timezone=True), nullable=True)
    review_notes = Column(Text, nullable=True)
    is_stale = Column(Boolean, default=False, nullable=False)

    scheme = relationship("GovernmentScheme", back_populates="sources")


class SourceVerificationRecord(Base):
    __tablename__ = "source_verification_records"

    id = Column(Integer, primary_key=True)
    source_id = Column(Integer, ForeignKey("scheme_sources.id", ondelete="CASCADE"), nullable=False, index=True)
    reviewer_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    previous_status = Column(String(30), nullable=False)
    new_status = Column(String(30), nullable=False)
    notes = Column(Text, nullable=True)
    http_status_code = Column(Integer, nullable=True)
    checked_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class SchemeEligibilityRule(Base):
    __tablename__ = "scheme_eligibility_rules"

    id = Column(Integer, primary_key=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    rule_key = Column(String(100), nullable=False)
    attribute_name = Column(String(100), nullable=False)
    operator = Column(String(40), nullable=False)
    expected_value = Column(JSON, nullable=True)
    description = Column(String(500), nullable=False)
    is_mandatory = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    source_id = Column(Integer, ForeignKey("scheme_sources.id"), nullable=True)

    scheme = relationship("GovernmentScheme", back_populates="eligibility_rules")


class SchemeDocument(Base):
    __tablename__ = "scheme_documents"

    id = Column(Integer, primary_key=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    document_name = Column(String(200), nullable=False)
    category = Column(String(60), nullable=False)  # identity | address | education | business | income | agriculture | other
    is_mandatory = Column(Boolean, default=True, nullable=False)
    notes = Column(String(500), nullable=True)
    is_sensitive_identifier = Column(Boolean, default=False, nullable=False)

    scheme = relationship("GovernmentScheme", back_populates="required_documents")


class SchemeBenefit(Base):
    __tablename__ = "scheme_benefits"

    id = Column(Integer, primary_key=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    benefit_type = Column(String(60), nullable=False)  # loan | subsidy | direct_transfer | insurance | scholarship | registration | training | pension
    amount_or_limit = Column(String(200), nullable=True)
    details = Column(Text, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)

    scheme = relationship("GovernmentScheme", back_populates="benefits")


class SchemeApplicationStep(Base):
    __tablename__ = "scheme_application_steps"

    id = Column(Integer, primary_key=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    step_number = Column(Integer, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    portal_url = Column(String(500), nullable=True)

    scheme = relationship("GovernmentScheme", back_populates="application_steps")


class SavedScheme(Base):
    __tablename__ = "saved_schemes"
    __table_args__ = (UniqueConstraint("user_id", "scheme_id", name="uq_saved_user_scheme"),)

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    scheme = relationship("GovernmentScheme")


class SchemeComparison(Base):
    __tablename__ = "scheme_comparisons"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    scheme_ids = Column(JSON, default=list, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class EligibilityAssessment(Base):
    __tablename__ = "eligibility_assessments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    profile_snapshot = Column(JSON, default=dict, nullable=False)
    results_summary = Column(JSON, default=list, nullable=False)
    likely_eligible_count = Column(Integer, default=0, nullable=False)
    potentially_eligible_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    answers = relationship("AssessmentAnswer", back_populates="assessment", cascade="all, delete-orphan")


class AssessmentAnswer(Base):
    __tablename__ = "assessment_answers"

    id = Column(Integer, primary_key=True)
    assessment_id = Column(Integer, ForeignKey("eligibility_assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    question_key = Column(String(100), nullable=False)
    answer_value = Column(JSON, nullable=True)

    assessment = relationship("EligibilityAssessment", back_populates="answers")


class DocumentChecklist(Base):
    __tablename__ = "document_checklists"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="SET NULL"), nullable=True, index=True)
    title = Column(String(200), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    items = relationship("DocumentChecklistItem", back_populates="checklist", cascade="all, delete-orphan")
    scheme = relationship("GovernmentScheme")


class DocumentChecklistItem(Base):
    __tablename__ = "document_checklist_items"

    id = Column(Integer, primary_key=True)
    checklist_id = Column(Integer, ForeignKey("document_checklists.id", ondelete="CASCADE"), nullable=False, index=True)
    document_name = Column(String(200), nullable=False)
    category = Column(String(60), default="other", nullable=False)
    status = Column(String(30), default="PENDING", nullable=False)  # AVAILABLE | PENDING | NOT_APPLICABLE
    is_mandatory = Column(Boolean, default=True, nullable=False)
    notes = Column(Text, nullable=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    checklist = relationship("DocumentChecklist", back_populates="items")


class UploadedDocument(Base):
    __tablename__ = "uploaded_documents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False)
    mime_type = Column(String(100), nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    document_category = Column(String(60), default="other", nullable=False)
    is_synthetic_sample = Column(Boolean, default=False, nullable=False)
    uploaded_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    extraction = relationship("DocumentExtraction", back_populates="document", uselist=False, cascade="all, delete-orphan")


class DocumentExtraction(Base):
    __tablename__ = "document_extractions"

    id = Column(Integer, primary_key=True)
    document_id = Column(Integer, ForeignKey("uploaded_documents.id", ondelete="CASCADE"), unique=True, nullable=False)
    extraction_method = Column(String(60), nullable=False)
    extracted_text_redacted = Column(Text, nullable=False)
    detected_fields = Column(JSON, default=dict, nullable=False)
    redaction_applied = Column(Boolean, default=True, nullable=False)
    ocr_available = Column(Boolean, default=False, nullable=False)
    user_confirmed = Column(Boolean, default=False, nullable=False)
    notes = Column(Text, nullable=True)
    extracted_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    document = relationship("UploadedDocument", back_populates="extraction")


class ApplicationRecord(Base):
    __tablename__ = "application_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="SET NULL"), nullable=True, index=True)
    checklist_id = Column(Integer, ForeignKey("document_checklists.id", ondelete="SET NULL"), nullable=True)
    scheme_name_snapshot = Column(String(255), nullable=False)
    reference_number = Column(String(120), nullable=True)
    status = Column(String(50), default="PLANNING", nullable=False, index=True)
    target_date = Column(String(30), nullable=True)
    notes = Column(Text, nullable=True)
    is_user_managed = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    history = relationship("ApplicationStatusHistory", back_populates="application", cascade="all, delete-orphan")
    scheme = relationship("GovernmentScheme")


class ApplicationStatusHistory(Base):
    __tablename__ = "application_status_history"

    id = Column(Integer, primary_key=True)
    application_id = Column(Integer, ForeignKey("application_records.id", ondelete="CASCADE"), nullable=False, index=True)
    previous_status = Column(String(50), nullable=True)
    new_status = Column(String(50), nullable=False)
    note = Column(Text, nullable=True)
    changed_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    application = relationship("ApplicationRecord", back_populates="history")


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), default="New Consultation", nullable=False)
    language = Column(String(10), default="en", nullable=False)
    is_demo_example = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(20), nullable=False)  # user | assistant | system
    content = Column(Text, nullable=False)
    language = Column(String(10), default="en", nullable=False)
    citations = Column(JSON, default=list, nullable=False)
    tool_events = Column(JSON, default=list, nullable=False)
    model_used = Column(String(80), nullable=True)
    fallback_used = Column(Boolean, default=False, nullable=False)
    latency_ms = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    session = relationship("ChatSession", back_populates="messages")


class KnowledgeDocument(Base):
    __tablename__ = "knowledge_documents"

    id = Column(Integer, primary_key=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="CASCADE"), nullable=True, index=True)
    title = Column(String(255), nullable=False)
    source_url = Column(String(500), nullable=False)
    language = Column(String(10), default="en", nullable=False)
    verification_status = Column(String(30), default="UNVERIFIED", nullable=False)
    retrieved_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    raw_content = Column(Text, nullable=False)

    chunks = relationship("KnowledgeChunk", back_populates="document", cascade="all, delete-orphan")


class KnowledgeChunk(Base):
    __tablename__ = "knowledge_chunks"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("knowledge_documents.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="CASCADE"), nullable=True, index=True)
    chunk_index = Column(Integer, nullable=False)
    chunk_text = Column(Text, nullable=False)
    source_url = Column(String(500), nullable=False)
    verification_status = Column(String(30), default="UNVERIFIED", nullable=False)
    language = Column(String(10), default="en", nullable=False)
    retrieved_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    embedding_json = Column(JSON, nullable=True)  # Stored locally for cosine similarity fallback
    chunk_metadata = Column(JSON, default=dict, nullable=False)

    document = relationship("KnowledgeDocument", back_populates="chunks")


class GeneratedReport(Base):
    __tablename__ = "generated_reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    report_type = Column(String(60), nullable=False)
    title = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    language = Column(String(10), default="en", nullable=False)
    summary_data = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    category = Column(String(50), default="info", nullable=False)
    related_url = Column(String(255), nullable=True)
    is_read = Column(Boolean, default=False, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class AgentRun(Base):
    __tablename__ = "agent_runs"

    id = Column(Integer, primary_key=True, index=True)
    run_uuid = Column(String(64), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id", ondelete="SET NULL"), nullable=True)
    routed_workflow = Column(String(80), nullable=False)
    model_identifier = Column(String(100), nullable=True)
    fallback_activated = Column(Boolean, default=False, nullable=False)
    status = Column(String(30), default="SUCCESS", nullable=False)
    total_duration_ms = Column(Integer, default=0, nullable=False)
    model_duration_ms = Column(Integer, default=0, nullable=False)
    retrieved_source_ids = Column(JSON, default=list, nullable=False)
    prompt_tokens = Column(Integer, nullable=True)
    completion_tokens = Column(Integer, nullable=True)
    error_details = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    tool_calls = relationship("AgentToolCall", back_populates="agent_run", cascade="all, delete-orphan")


class AgentToolCall(Base):
    __tablename__ = "agent_tool_calls"

    id = Column(Integer, primary_key=True)
    agent_run_id = Column(Integer, ForeignKey("agent_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    tool_name = Column(String(100), nullable=False)
    status = Column(String(30), nullable=False)
    duration_ms = Column(Integer, default=0, nullable=False)
    arguments_summary = Column(JSON, default=dict, nullable=False)
    result_summary = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    agent_run = relationship("AgentRun", back_populates="tool_calls")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    action = Column(String(100), nullable=False, index=True)
    resource_type = Column(String(80), nullable=False)
    resource_id = Column(String(80), nullable=True)
    details = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class SystemSetting(Base):
    __tablename__ = "system_settings"

    id = Column(Integer, primary_key=True)
    key = Column(String(100), unique=True, nullable=False, index=True)
    value = Column(JSON, nullable=True)
    description = Column(String(255), nullable=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


# ================= PHASE 2 EXPANSION MODELS =================

class FamilyProfile(Base):
    __tablename__ = "family_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    display_name = Column(String(120), nullable=False)
    relationship_label = Column(String(60), nullable=False)  # self | student | senior | farmer | business | custom
    age_range = Column(String(40), nullable=True)
    age = Column(Integer, nullable=True)
    gender = Column(String(30), nullable=True)
    social_category = Column(String(40), nullable=True)
    state = Column(String(80), nullable=True)
    district = Column(String(80), nullable=True)
    residence_type = Column(String(20), nullable=True)
    education_level = Column(String(80), nullable=True)
    occupation = Column(String(120), nullable=True)
    is_student = Column(Boolean, default=False, nullable=False)
    is_farmer = Column(Boolean, default=False, nullable=False)
    owns_business = Column(Boolean, default=False, nullable=False)
    enterprise_type = Column(String(60), nullable=True)
    annual_income_inr = Column(Integer, nullable=True)
    is_taxpayer = Column(Boolean, nullable=True)
    has_landholding = Column(Boolean, nullable=True)
    disability_status = Column(Boolean, default=False, nullable=False)
    permission_confirmed = Column(Boolean, default=True, nullable=False)
    is_active_profile = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class CitizenJourney(Base):
    __tablename__ = "citizen_journeys"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    family_profile_id = Column(Integer, ForeignKey("family_profiles.id", ondelete="SET NULL"), nullable=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="SET NULL"), nullable=True)
    checklist_id = Column(Integer, ForeignKey("document_checklists.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(220), nullable=False)
    current_stage = Column(Integer, default=1, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    steps = relationship("JourneyStep", back_populates="journey", cascade="all, delete-orphan")
    scheme = relationship("GovernmentScheme")


class JourneyStep(Base):
    __tablename__ = "journey_steps"

    id = Column(Integer, primary_key=True)
    journey_id = Column(Integer, ForeignKey("citizen_journeys.id", ondelete="CASCADE"), nullable=False, index=True)
    stage_number = Column(Integer, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(30), default="PENDING", nullable=False)  # PENDING | IN_PROGRESS | COMPLETED
    notes = Column(Text, nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    journey = relationship("CitizenJourney", back_populates="steps")


class CalendarEvent(Base):
    __tablename__ = "calendar_events"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(200), nullable=False)
    event_date = Column(String(30), nullable=False, index=True)
    deadline_type = Column(String(50), default="USER_CREATED_REMINDER", nullable=False)
    category = Column(String(60), default="reminder", nullable=False)
    description = Column(Text, nullable=True)
    is_acknowledged = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class GovernmentOffice(Base):
    __tablename__ = "government_offices"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(220), nullable=False)
    service_category = Column(String(80), nullable=False, index=True)
    state = Column(String(80), nullable=False, index=True)
    district = Column(String(80), nullable=True, index=True)
    address = Column(Text, nullable=True)
    contact_number = Column(String(80), nullable=True)
    official_website = Column(String(500), nullable=False)
    source_url = Column(String(500), nullable=False)
    verification_status = Column(String(30), default="VERIFIED", nullable=False)
    last_verified_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class SourceVersion(Base):
    __tablename__ = "source_versions"

    id = Column(Integer, primary_key=True)
    source_id = Column(Integer, ForeignKey("scheme_sources.id", ondelete="CASCADE"), nullable=False, index=True)
    version_number = Column(Integer, nullable=False)
    content_checksum = Column(String(64), nullable=False)
    excerpt_snapshot = Column(Text, nullable=True)
    diff_summary = Column(Text, nullable=True)
    captured_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class SourceReviewTask(Base):
    __tablename__ = "source_review_tasks"

    id = Column(Integer, primary_key=True)
    source_id = Column(Integer, ForeignKey("scheme_sources.id", ondelete="CASCADE"), nullable=False, index=True)
    reason = Column(String(255), nullable=False)
    status = Column(String(30), default="OPEN", nullable=False)  # OPEN | APPROVED | DISMISSED
    reviewer_notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    resolved_at = Column(DateTime(timezone=True), nullable=True)


class ResearchSession(Base):
    __tablename__ = "research_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(220), nullable=False)
    query = Column(Text, nullable=False)
    mode = Column(String(40), default="curated", nullable=False)  # curated | live_official | hybrid
    summary = Column(Text, nullable=True)
    conflict_notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    findings = relationship("ResearchFinding", back_populates="session", cascade="all, delete-orphan")
    sources = relationship("ResearchSource", back_populates="session", cascade="all, delete-orphan")


class ResearchFinding(Base):
    __tablename__ = "research_findings"

    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey("research_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    heading = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    source_url = Column(String(500), nullable=True)
    is_live = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    session = relationship("ResearchSession", back_populates="findings")


class ResearchSource(Base):
    __tablename__ = "research_sources"

    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey("research_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    url = Column(String(500), nullable=False)
    authority = Column(String(200), nullable=True)
    reliability_status = Column(String(40), default="CURATED", nullable=False)
    is_live_fetched = Column(Boolean, default=False, nullable=False)
    retrieved_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    excerpt = Column(Text, nullable=True)

    session = relationship("ResearchSession", back_populates="sources")


class FormDraft(Base):
    __tablename__ = "form_drafts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="SET NULL"), nullable=True)
    document_id = Column(Integer, ForeignKey("uploaded_documents.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(220), nullable=False)
    fields_json = Column(JSON, default=list, nullable=False)
    missing_fields = Column(JSON, default=list, nullable=False)
    warnings = Column(JSON, default=list, nullable=False)
    user_reviewed = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class DocumentValidationResult(Base):
    __tablename__ = "document_validation_results"

    id = Column(Integer, primary_key=True)
    document_id = Column(Integer, ForeignKey("uploaded_documents.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    predicted_category = Column(String(80), nullable=False)
    visible_indicators = Column(JSON, default=list, nullable=False)
    validation_status = Column(String(50), nullable=False)  # CHECK_PASSED | MISSING_INFORMATION | POTENTIAL_INCONSISTENCY | LOW_EXTRACTION_QUALITY | MANUAL_REVIEW_REQUIRED
    findings = Column(JSON, default=list, nullable=False)
    issue_date = Column(String(30), nullable=True)
    expiry_date = Column(String(30), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class BusinessProject(Base):
    __tablename__ = "business_projects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    business_name = Column(String(200), nullable=False)
    category = Column(String(80), nullable=False)
    proposed_location = Column(String(160), nullable=False)
    description = Column(Text, nullable=False)
    products_services = Column(Text, nullable=False)
    is_existing_business = Column(Boolean, default=False, nullable=False)
    own_contribution_inr = Column(Float, default=0, nullable=False)
    monthly_revenue_assumption_inr = Column(Float, default=0, nullable=False)
    monthly_operating_expense_inr = Column(Float, default=0, nullable=False)
    recommended_scheme_slug = Column(String(120), nullable=True)
    readiness_completed_keys = Column(JSON, default=list, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    expenses = relationship("BusinessExpense", back_populates="project", cascade="all, delete-orphan")


class BusinessExpense(Base):
    __tablename__ = "business_expenses"

    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey("business_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    category = Column(String(60), nullable=False)
    item_name = Column(String(200), nullable=False)
    amount_inr = Column(Float, nullable=False)
    is_working_capital = Column(Boolean, default=False, nullable=False)

    project = relationship("BusinessProject", back_populates="expenses")


class ProjectReportDraft(Base):
    __tablename__ = "project_report_drafts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("business_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(220), nullable=False)
    sections_json = Column(JSON, default=list, nullable=False)
    financial_summary = Column(JSON, default=dict, nullable=False)
    pdf_path = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class DocumentBundle(Base):
    __tablename__ = "document_bundles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(200), nullable=False)
    selected_document_ids = Column(JSON, default=list, nullable=False)
    zip_path = Column(String(500), nullable=False)
    manifest_json = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class BackgroundJob(Base):
    __tablename__ = "background_jobs"

    id = Column(Integer, primary_key=True, index=True)
    job_uuid = Column(String(64), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_type = Column(String(80), nullable=False)
    status = Column(String(30), default="QUEUED", nullable=False)  # QUEUED | RUNNING | COMPLETED | FAILED | CANCELLED
    retry_count = Column(Integer, default=0, nullable=False)
    payload_summary = Column(JSON, default=dict, nullable=False)
    result_summary = Column(JSON, default=dict, nullable=True)
    error_summary = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    finished_at = Column(DateTime(timezone=True), nullable=True)


class PromptVersion(Base):
    __tablename__ = "prompt_versions"

    id = Column(Integer, primary_key=True)
    prompt_key = Column(String(100), nullable=False, index=True)
    version = Column(String(30), nullable=False)
    purpose = Column(String(255), nullable=False)
    model_target = Column(String(80), nullable=False)
    expected_schema_note = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class EvaluationRun(Base):
    __tablename__ = "evaluation_runs"

    id = Column(Integer, primary_key=True, index=True)
    run_uuid = Column(String(64), unique=True, nullable=False)
    mode = Column(String(40), nullable=False)  # deterministic | mocked_llm | live_ollama
    total_cases = Column(Integer, default=0, nullable=False)
    passed_cases = Column(Integer, default=0, nullable=False)
    results_json = Column(JSON, default=list, nullable=False)
    duration_ms = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class UserFeedback(Base):
    __tablename__ = "user_feedback"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    category = Column(String(80), nullable=False)
    related_record = Column(String(200), nullable=True)
    description = Column(Text, nullable=False)
    status = Column(String(30), default="OPEN", nullable=False)  # OPEN | IN_REVIEW | RESOLVED | DISMISSED
    admin_notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


Index("ix_schemes_cat_jurisdiction", GovernmentScheme.category_id, GovernmentScheme.jurisdiction)
Index("ix_chunks_scheme_lang", KnowledgeChunk.scheme_id, KnowledgeChunk.language)


# ==============================================================================
# PHASE 3 ECOSYSTEM MODELS (KNOWLEDGE GRAPH, AI STUDIO, BUSINESS PRO, SECURITY, DEV)
# ==============================================================================


class KnowledgeEntity(Base):
    __tablename__ = "knowledge_entities"

    id = Column(Integer, primary_key=True, index=True)
    entity_key = Column(String(180), unique=True, nullable=False, index=True)
    entity_type = Column(String(50), nullable=False, index=True)  # scheme|ministry|state|service|document|source|benefit
    name = Column(String(240), nullable=False)
    jurisdiction = Column(String(80), nullable=True)
    metadata_json = Column(JSON, default=dict, nullable=False)
    verification_status = Column(String(30), default="VERIFIED", nullable=False)
    source_url = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class KnowledgeRelation(Base):
    __tablename__ = "knowledge_relations"

    id = Column(Integer, primary_key=True, index=True)
    source_entity_id = Column(Integer, ForeignKey("knowledge_entities.id", ondelete="CASCADE"), nullable=False, index=True)
    target_entity_id = Column(Integer, ForeignKey("knowledge_entities.id", ondelete="CASCADE"), nullable=False, index=True)
    relation_type = Column(String(80), nullable=False, index=True)
    is_inferred = Column(Boolean, default=False, nullable=False)
    evidence_url = Column(String(500), nullable=True)
    metadata_json = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class CitizenService(Base):
    __tablename__ = "citizen_services"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(140), unique=True, nullable=False, index=True)
    name = Column(String(220), nullable=False)
    category = Column(String(80), nullable=False, index=True)
    state = Column(String(80), nullable=False, index=True)
    official_portal = Column(String(500), nullable=False)
    official_fee_display = Column(String(160), nullable=True)
    processing_time_display = Column(String(160), nullable=True)
    required_documents = Column(JSON, default=list, nullable=False)
    steps = Column(JSON, default=list, nullable=False)
    source_url = Column(String(500), nullable=False)
    verification_status = Column(String(30), default="VERIFIED", nullable=False)
    retrieved_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class UserReadinessAssessment(Base):
    __tablename__ = "user_readiness_assessments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    total_score = Column(Integer, nullable=False)
    dimension_scores = Column(JSON, default=dict, nullable=False)
    action_items = Column(JSON, default=list, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class ApprovalRequest(Base):
    __tablename__ = "approval_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    action_type = Column(String(80), nullable=False)
    target_summary = Column(String(255), nullable=False)
    payload_json = Column(JSON, default=dict, nullable=False)
    status = Column(String(30), default="PENDING", nullable=False)  # PENDING | APPROVED | REJECTED
    decision_notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    decided_at = Column(DateTime(timezone=True), nullable=True)


class AIWorkflow(Base):
    __tablename__ = "ai_workflows"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(180), nullable=False)
    description = Column(Text, nullable=True)
    nodes_json = Column(JSON, default=list, nullable=False)
    edges_json = Column(JSON, default=list, nullable=False)
    last_run_result = Column(JSON, default=dict, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class FactCheckLog(Base):
    __tablename__ = "fact_check_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    claim_text = Column(Text, nullable=False)
    verdict = Column(String(50), nullable=False)  # SUPPORTED | PARTIALLY_SUPPORTED | CONTRADICTED | INSUFFICIENT_EVIDENCE
    citations = Column(JSON, default=list, nullable=False)
    explanation = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class PolicyArchiveRecord(Base):
    __tablename__ = "policy_archive_records"

    id = Column(Integer, primary_key=True, index=True)
    scheme_slug = Column(String(140), nullable=False, index=True)
    official_name = Column(String(240), nullable=False)
    effective_date = Column(String(40), nullable=True)
    source_url = Column(String(500), nullable=False)
    version_label = Column(String(60), nullable=False)
    summary = Column(Text, nullable=False)
    superseded_by = Column(String(140), nullable=True)
    verification_status = Column(String(30), default="VERIFIED", nullable=False)
    archived_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class BusinessLedgerEntry(Base):
    __tablename__ = "business_ledger_entries"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("business_projects.id", ondelete="SET NULL"), nullable=True)
    entry_type = Column(String(40), nullable=False)  # REVENUE | EXPENSE | INVENTORY | CUSTOMER_RECEIVABLE
    category = Column(String(80), nullable=False)
    party_or_item = Column(String(200), nullable=False)
    amount_inr = Column(Float, nullable=False)
    quantity = Column(Float, default=1.0, nullable=False)
    entry_date = Column(String(20), nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class DigitalForm(Base):
    __tablename__ = "digital_forms"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    schema_json = Column(JSON, default=list, nullable=False)
    submission_json = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class SecuritySession(Base):
    __tablename__ = "security_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    session_jti = Column(String(80), unique=True, nullable=False, index=True)
    user_agent = Column(String(240), nullable=True)
    ip_address = Column(String(64), nullable=True)
    is_revoked = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    last_seen_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class SecurityIncident(Base):
    __tablename__ = "security_incidents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    category = Column(String(60), nullable=False)
    severity = Column(String(20), default="MEDIUM", nullable=False)
    description = Column(Text, nullable=False)
    status = Column(String(30), default="OPEN", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class UserTwoFactor(Base):
    __tablename__ = "user_two_factor"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    totp_secret_encrypted = Column(Text, nullable=False)
    is_enabled = Column(Boolean, default=False, nullable=False)
    backup_codes_hash = Column(JSON, default=list, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class APIKey(Base):
    __tablename__ = "api_keys"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(140), nullable=False)
    key_prefix = Column(String(24), nullable=False)
    key_hash = Column(String(128), unique=True, nullable=False, index=True)
    scopes = Column(JSON, default=list, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    last_used_at = Column(DateTime(timezone=True), nullable=True)


class WebhookSubscription(Base):
    __tablename__ = "webhook_subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(140), nullable=False)
    target_url = Column(String(500), nullable=False)
    event_types = Column(JSON, default=list, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    last_status_code = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class CitizenCommunication(Base):
    __tablename__ = "citizen_communications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    comm_type = Column(String(40), nullable=False)  # RTI | GRIEVANCE | FEEDBACK | LETTER
    authority_name = Column(String(200), nullable=False)
    subject = Column(String(240), nullable=False)
    body_text = Column(Text, nullable=False)
    language = Column(String(10), default="en", nullable=False)
    status = Column(String(30), default="DRAFT", nullable=False)
    reference_number = Column(String(80), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# ==============================================================================
# PHASE 4 ENTERPRISE MODELS (ERP, DOMAIN LEDGERS & WORKSPACE PRODUCTIVITY)
# ==============================================================================


class ErpProduct(Base):
    __tablename__ = "erp_products"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    sku = Column(String(80), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    category = Column(String(80), nullable=False)
    quantity = Column(Float, default=0.0, nullable=False)
    purchase_price_inr = Column(Float, default=0.0, nullable=False)
    selling_price_inr = Column(Float, default=0.0, nullable=False)
    reorder_threshold = Column(Float, default=5.0, nullable=False)
    supplier_name = Column(String(160), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class ErpParty(Base):
    __tablename__ = "erp_parties"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    party_type = Column(String(30), nullable=False)  # CUSTOMER | SUPPLIER
    name = Column(String(200), nullable=False)
    contact_info = Column(String(200), nullable=True)
    balance_inr = Column(Float, default=0.0, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class ErpTransaction(Base):
    __tablename__ = "erp_transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    tx_type = Column(String(30), nullable=False)  # SALE | PURCHASE | EXPENSE | REVERSAL
    product_id = Column(Integer, ForeignKey("erp_products.id", ondelete="SET NULL"), nullable=True)
    party_id = Column(Integer, ForeignKey("erp_parties.id", ondelete="SET NULL"), nullable=True)
    quantity = Column(Float, default=1.0, nullable=False)
    unit_price_inr = Column(Float, default=0.0, nullable=False)
    tax_percent = Column(Float, default=0.0, nullable=False)
    total_inr = Column(Float, default=0.0, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class ErpEmployee(Base):
    __tablename__ = "erp_employees"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(180), nullable=False)
    role_title = Column(String(120), nullable=False)
    joining_date = Column(String(20), nullable=False)
    monthly_salary_inr = Column(Float, default=0.0, nullable=False)
    attendance_days = Column(Integer, default=26, nullable=False)
    leave_days = Column(Integer, default=0, nullable=False)
    is_synthetic_demo = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class ErpAsset(Base):
    __tablename__ = "erp_assets"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    asset_name = Column(String(200), nullable=False)
    purchase_date = Column(String(20), nullable=False)
    purchase_cost_inr = Column(Float, nullable=False)
    useful_life_years = Column(Integer, default=5, nullable=False)
    residual_value_inr = Column(Float, default=0.0, nullable=False)
    depreciation_method = Column(String(20), default="SLM", nullable=False)  # SLM | WDV
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class DomainEntry(Base):
    __tablename__ = "domain_entries"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    domain_type = Column(String(40), nullable=False, index=True)  # FARM_EXPENSE | FARM_INCOME | UTILITY_BILL | PROPERTY_NOTE | BANK_TX
    title = Column(String(200), nullable=False)
    category = Column(String(80), nullable=False)
    amount_inr = Column(Float, default=0.0, nullable=False)
    entry_date = Column(String(20), nullable=False)
    metadata_json = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class WorkspaceNoteTask(Base):
    __tablename__ = "workspace_notes_tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    item_type = Column(String(20), nullable=False)  # TASK | NOTE
    title = Column(String(200), nullable=False)
    body = Column(Text, nullable=True)
    status = Column(String(20), default="TODO", nullable=False)  # TODO | IN_PROGRESS | DONE
    priority = Column(String(20), default="MEDIUM", nullable=False)
    due_date = Column(String(20), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class WorkspaceDocument(Base):
    __tablename__ = "workspace_documents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    doc_kind = Column(String(30), default="WORD_DOC", nullable=False)  # WORD_DOC | SPREADSHEET
    title = Column(String(220), nullable=False)
    content_json = Column(JSON, default=dict, nullable=False)
    version = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class DocumentShare(Base):
    __tablename__ = "document_shares"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    recipient_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    target_email = Column(String(200), nullable=False, index=True)
    resource_type = Column(String(40), nullable=False)  # WORKSPACE_DOC | CHECKLIST
    resource_id = Column(Integer, nullable=False)
    permission = Column(String(20), default="READ_ONLY", nullable=False)  # READ_ONLY | EDIT
    expires_at = Column(DateTime(timezone=True), nullable=True)
    is_revoked = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# ==============================================================================
# v6 PLATFORM MODELS (DASHBOARD CUSTOMIZATION & STORAGE ABSTRACTION)
# ==============================================================================


class DashboardProfile(Base):
    __tablename__ = "dashboard_profiles"
    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_dashboard_profile_user_name"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(80), nullable=False)
    role_preset = Column(String(40), default="citizen", nullable=False)
    layout_json = Column(JSON, default=dict, nullable=False)
    is_active = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class DashboardFavorite(Base):
    __tablename__ = "dashboard_favorites"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    label = Column(String(120), nullable=False)
    href = Column(String(300), nullable=False)
    category = Column(String(40), default="GENERAL", nullable=False)
    sort_order = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class CitizenReminder(Base):
    __tablename__ = "citizen_reminders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    notes = Column(Text, nullable=True)
    due_date = Column(String(30), nullable=False)
    channel = Column(String(20), default="IN_APP", nullable=False)
    status = Column(String(20), default="OPEN", nullable=False)
    related_href = Column(String(300), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)


class StoredObject(Base):
    __tablename__ = "stored_objects"
    __table_args__ = (
        UniqueConstraint("user_id", "object_key", name="uq_stored_object_user_key"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    object_key = Column(String(300), nullable=False)
    filename = Column(String(255), nullable=False)
    mime_type = Column(String(120), nullable=False)
    size_bytes = Column(Integer, nullable=False)
    backend = Column(String(20), nullable=False)
    sha256 = Column(String(64), nullable=False)
    storage_path = Column(String(600), nullable=True)
    data = Column(LargeBinary, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

# ==============================================================================
# v6.0.0-rc2 ADVANCED AI, MEMORY, WORKFLOW REPLAY & DOCUMENT VERSIONING
# ==============================================================================


class AIMemory(Base):
    __tablename__ = "ai_memories"
    __table_args__ = (
        UniqueConstraint("user_id", "memory_key", name="uq_ai_memory_user_key"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    memory_key = Column(String(80), nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String(40), default="preference", nullable=False)
    source = Column(String(40), default="user", nullable=False)
    is_enabled = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class WorkflowRun(Base):
    __tablename__ = "workflow_runs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    workflow_id = Column(Integer, ForeignKey("ai_workflows.id", ondelete="CASCADE"), nullable=False, index=True)
    run_uuid = Column(String(64), unique=True, nullable=False, index=True)
    query = Column(Text, nullable=False)
    status = Column(String(30), default="COMPLETED", nullable=False)
    trace_json = Column(JSON, default=list, nullable=False)
    output_json = Column(JSON, default=dict, nullable=False)
    replay_of_run_id = Column(Integer, ForeignKey("workflow_runs.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class DocumentVersion(Base):
    __tablename__ = "document_versions"
    __table_args__ = (
        UniqueConstraint("document_id", "version_number", name="uq_document_version_number"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    document_id = Column(Integer, ForeignKey("workspace_documents.id", ondelete="CASCADE"), nullable=False, index=True)
    version_number = Column(Integer, nullable=False)
    title = Column(String(220), nullable=False)
    doc_kind = Column(String(30), nullable=False)
    content_json = Column(JSON, default=dict, nullable=False)
    sha256 = Column(String(64), nullable=False)
    change_summary = Column(String(240), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
