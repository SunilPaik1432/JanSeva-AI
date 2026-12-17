from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field

SUPPORTED_LANGUAGE_PATTERN = "^(en|hi|mr|gu|te|ta|kn|bn|pa|ml|or|as|brx|doi|ks|kok|mai|mni|ne|sa|sat|sd|ur)$"


class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=150)
    password: str = Field(min_length=8, max_length=128)
    language: str = Field(default="en", pattern=SUPPORTED_LANGUAGE_PATTERN)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    age: Optional[int] = Field(default=None, ge=1, le=110)
    age_range: Optional[str] = None
    gender: Optional[str] = None
    social_category: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    residence_type: Optional[str] = Field(default=None, pattern="^(rural|urban)$")
    education_level: Optional[str] = None
    employment_status: Optional[str] = None
    occupation: Optional[str] = None
    is_student: Optional[bool] = None
    is_farmer: Optional[bool] = None
    owns_business: Optional[bool] = None
    enterprise_type: Optional[str] = None
    annual_income_range: Optional[str] = None
    annual_income_inr: Optional[int] = Field(default=None, ge=0)
    is_taxpayer: Optional[bool] = None
    has_landholding: Optional[bool] = None
    disability_status: Optional[bool] = None
    additional_attributes: Optional[Dict[str, Any]] = None


class UserPreferenceUpdate(BaseModel):
    language: Optional[str] = Field(default=None, pattern=SUPPORTED_LANGUAGE_PATTERN)
    theme: Optional[str] = Field(default=None, pattern="^(light|dark)$")
    email_notifications: Optional[bool] = None
    in_app_notifications: Optional[bool] = None
    save_chat_history: Optional[bool] = None


class EligibilityEvaluateRequest(BaseModel):
    title: Optional[str] = "Eligibility Screening"
    scheme_ids: Optional[List[int]] = None
    save_assessment: bool = True
    profile: Dict[str, Any] = Field(default_factory=dict)


class SchemeCompareRequest(BaseModel):
    scheme_ids: List[int] = Field(min_length=2, max_length=4)
    title: Optional[str] = "Scheme Comparison"


class SaveSchemeRequest(BaseModel):
    scheme_id: int
    notes: Optional[str] = None


class ChatSessionCreate(BaseModel):
    title: Optional[str] = "New Consultation"
    language: str = Field(default="en", pattern=SUPPORTED_LANGUAGE_PATTERN)


class ChatSessionRename(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class ChatMessageRequest(BaseModel):
    allow_hosted: bool = False
    session_id: Optional[int] = None
    message: str = Field(min_length=1, max_length=3000)
    language: str = Field(default="en", pattern=SUPPORTED_LANGUAGE_PATTERN)
    include_profile_context: bool = False
    page_context: Optional[str] = Field(default=None, max_length=200)


class ChecklistCreateRequest(BaseModel):
    scheme_id: Optional[int] = None
    title: Optional[str] = None
    custom_items: Optional[List[Dict[str, Any]]] = None


class ChecklistItemUpdate(BaseModel):
    status: str = Field(pattern="^(AVAILABLE|PENDING|NOT_APPLICABLE)$")
    notes: Optional[str] = Field(default=None, max_length=500)


class ApplicationCreateRequest(BaseModel):
    scheme_id: Optional[int] = None
    scheme_name: Optional[str] = Field(default=None, max_length=255)
    checklist_id: Optional[int] = None
    reference_number: Optional[str] = Field(default=None, max_length=120)
    status: str = Field(
        default="PLANNING",
        pattern="^(PLANNING|DOCUMENTS_PENDING|READY_TO_APPLY|SUBMITTED_BY_USER|UNDER_REVIEW|ADDITIONAL_INFORMATION_REQUIRED|APPROVED_BY_AUTHORITY|REJECTED_BY_AUTHORITY|CLOSED)$",
    )
    target_date: Optional[str] = Field(default=None, max_length=30)
    notes: Optional[str] = Field(default=None, max_length=2000)


class ApplicationUpdateRequest(BaseModel):
    status: Optional[str] = Field(
        default=None,
        pattern="^(PLANNING|DOCUMENTS_PENDING|READY_TO_APPLY|SUBMITTED_BY_USER|UNDER_REVIEW|ADDITIONAL_INFORMATION_REQUIRED|APPROVED_BY_AUTHORITY|REJECTED_BY_AUTHORITY|CLOSED)$",
    )
    reference_number: Optional[str] = Field(default=None, max_length=120)
    target_date: Optional[str] = Field(default=None, max_length=30)
    notes: Optional[str] = Field(default=None, max_length=2000)
    history_note: Optional[str] = Field(default=None, max_length=500)


class FraudAnalyzeRequest(BaseModel):
    text: str = Field(min_length=3, max_length=4000)
    url: Optional[str] = Field(default=None, max_length=1000)
    use_ai_explanation: bool = False


class ReportGenerateRequest(BaseModel):
    report_type: str = Field(
        pattern="^(eligibility_summary|scheme_comparison|document_checklist|application_preparation|citizen_guidance)$"
    )
    title: Optional[str] = None
    language: str = Field(default="en", pattern=SUPPORTED_LANGUAGE_PATTERN)
    assessment_id: Optional[int] = None
    scheme_ids: Optional[List[int]] = None
    checklist_id: Optional[int] = None
    application_id: Optional[int] = None


class AdminSchemeCreate(BaseModel):
    slug: str = Field(min_length=2, max_length=120)
    official_name: str = Field(min_length=3, max_length=255)
    short_name: str = Field(min_length=2, max_length=100)
    category_id: int
    jurisdiction: str = Field(pattern="^(central|state)$")
    state_name: Optional[str] = None
    responsible_authority: str
    short_description: str
    detailed_description: str
    intended_beneficiaries: List[str] = Field(default_factory=list)
    benefit_summary: str
    financial_limit_display: Optional[str] = None
    is_loan_scheme: bool = False
    is_subsidy_scheme: bool = False
    official_application_url: Optional[str] = None
    official_info_url: Optional[str] = None
    verification_status: str = Field(
        default="UNVERIFIED",
        pattern="^(VERIFIED|PARTIALLY_VERIFIED|UNVERIFIED|STALE|UNAVAILABLE)$",
    )
    exclusions: List[str] = Field(default_factory=list)
    uncertainty_notes: Optional[str] = None


class AdminSourceCreate(BaseModel):
    scheme_id: int
    source_title: str
    source_url: str
    authority: str
    supported_fields: List[str] = Field(default_factory=list)
    excerpt: Optional[str] = None
    verification_status: str = Field(
        default="UNVERIFIED",
        pattern="^(VERIFIED|PARTIALLY_VERIFIED|UNVERIFIED|STALE|UNAVAILABLE)$",
    )
    review_notes: Optional[str] = None


class AdminSourceStatusUpdate(BaseModel):
    verification_status: str = Field(pattern="^(VERIFIED|PARTIALLY_VERIFIED|UNVERIFIED|STALE|UNAVAILABLE)$")
    review_notes: Optional[str] = None
    is_stale: Optional[bool] = None


class AdminRuleCreate(BaseModel):
    scheme_id: int
    rule_key: str
    attribute_name: str
    operator: str = Field(
        pattern="^(equals|not_equals|greater_than|greater_than_or_equal|less_than|less_than_or_equal|in|not_in|exists)$"
    )
    expected_value: Any = None
    description: str
    is_mandatory: bool = True
    is_verified: bool = False
    source_id: Optional[int] = None


class EmiCalculatorRequest(BaseModel):
    principal_inr: float = Field(gt=0, le=100_000_000)
    annual_interest_rate_percent: float = Field(ge=0, le=60)
    tenure_months: int = Field(ge=1, le=360)
    subsidy_inr: float = Field(default=0, ge=0)
