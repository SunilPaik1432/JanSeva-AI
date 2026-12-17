from typing import Any, Dict
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.config import get_settings
from app.db.session import get_db
from app.models import Role, User, UserPreference, UserProfile
from app.schemas.all import (
    ChangePasswordRequest,
    LoginRequest,
    RegisterRequest,
    UserPreferenceUpdate,
    UserProfileUpdate,
)
from app.security.auth import (
    create_access_token,
    get_current_user,
    hash_password,
    log_audit_event,
    verify_password,
)
from app.security.rate_limit import enforce_rate_limit
from app.services.ollama_client import check_ollama_health

router = APIRouter(tags=["auth-and-health"])
settings = get_settings()


def _serialize_user(user: User) -> Dict[str, Any]:
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role.name if user.role else "citizen",
        "is_demo": user.is_demo,
        "profile": {
            "age": user.profile.age if user.profile else None,
            "age_range": user.profile.age_range if user.profile else None,
            "gender": user.profile.gender if user.profile else None,
            "social_category": user.profile.social_category if user.profile else None,
            "state": user.profile.state if user.profile else None,
            "district": user.profile.district if user.profile else None,
            "residence_type": user.profile.residence_type if user.profile else None,
            "education_level": user.profile.education_level if user.profile else None,
            "employment_status": user.profile.employment_status if user.profile else None,
            "occupation": user.profile.occupation if user.profile else None,
            "is_student": user.profile.is_student if user.profile else False,
            "is_farmer": user.profile.is_farmer if user.profile else False,
            "owns_business": user.profile.owns_business if user.profile else False,
            "enterprise_type": user.profile.enterprise_type if user.profile else None,
            "annual_income_range": user.profile.annual_income_range if user.profile else None,
            "annual_income_inr": user.profile.annual_income_inr if user.profile else None,
            "is_taxpayer": user.profile.is_taxpayer if user.profile else None,
            "has_landholding": user.profile.has_landholding if user.profile else None,
            "disability_status": user.profile.disability_status if user.profile else False,
        },
        "preferences": {
            "language": user.preferences.language if user.preferences else "en",
            "theme": user.preferences.theme if user.preferences else "light",
            "email_notifications": user.preferences.email_notifications if user.preferences else False,
            "in_app_notifications": user.preferences.in_app_notifications if user.preferences else True,
            "save_chat_history": user.preferences.save_chat_history if user.preferences else True,
        },
    }


def _set_auth_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=settings.SESSION_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        secure=settings.SESSION_COOKIE_SECURE,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        path="/",
    )


@router.get("/api/health")
def health_check(db: Session = Depends(get_db)):
    db_ok = False
    try:
        db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False

    ollama = check_ollama_health()
    return {
        "status": "ok" if db_ok else "degraded",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "database": {
            "connected": db_ok,
            "dialect": db.bind.dialect.name if db.bind else "unknown",
        },
        "ollama": ollama,
        "disclaimer": "JanSeva AI is an independent informational platform, not an official Government of India service.",
    }


@router.get("/ready", include_in_schema=False)
def readiness(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        raise HTTPException(status_code=503, detail="Database unavailable") from None
    return {"status": "ready"}


@router.get("/health", include_in_schema=False)
def health_alias(db: Session = Depends(get_db)):
    """Platform-friendly alias for load balancers and free-tier health probes."""
    return health_check(db=db)


@router.post("/api/auth/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    enforce_rate_limit(request, "auth_register", settings.RATE_LIMIT_AUTH_PER_MIN)
    normalized_email = payload.email.strip().lower()
    if db.query(User).filter(User.email == normalized_email).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered")

    citizen_role = db.query(Role).filter(Role.name == "citizen").first()
    if not citizen_role:
        citizen_role = Role(name="citizen", description="Standard citizen user")
        db.add(citizen_role)
        db.flush()

    user = User(
        email=normalized_email,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role_id=citizen_role.id,
        is_active=True,
        is_demo=False,
    )
    db.add(user)
    db.flush()
    db.add(UserProfile(user_id=user.id))
    db.add(UserPreference(user_id=user.id, language=payload.language))
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, citizen_role.name)
    _set_auth_cookie(response, token)
    log_audit_event(db, "register", "user", user_id=user.id, resource_id=str(user.id))
    return {"access_token": token, "token_type": "bearer", "user": _serialize_user(user)}  # nosec B105 - OAuth token type, no secret


@router.post("/api/auth/login")
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    enforce_rate_limit(request, "auth_login", settings.RATE_LIMIT_AUTH_PER_MIN, account_key=payload.email.strip().lower())
    normalized_email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == normalized_email, User.is_active.is_(True)).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    role_name = user.role.name if user.role else "citizen"
    token = create_access_token(user.id, role_name)
    _set_auth_cookie(response, token)
    log_audit_event(db, "login", "user", user_id=user.id, resource_id=str(user.id))
    return {"access_token": token, "token_type": "bearer", "user": _serialize_user(user)}  # nosec B105 - OAuth token type, no secret


@router.post("/api/auth/demo-login")
def demo_login(response: Response, db: Session = Depends(get_db)):
    if not settings.ENABLE_PUBLIC_DEMO:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Public demo login is disabled for this deployment",
        )
    user = db.query(User).filter(User.email == settings.DEMO_USER_EMAIL, User.is_active.is_(True)).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Demo account is not seeded")
    role_name = user.role.name if user.role else "citizen"
    token = create_access_token(user.id, role_name)
    _set_auth_cookie(response, token)
    log_audit_event(db, "demo_login", "user", user_id=user.id, resource_id=str(user.id))
    return {"access_token": token, "token_type": "bearer", "user": _serialize_user(user)}  # nosec B105 - OAuth token type, no secret


@router.post("/api/auth/logout")
def logout(response: Response):
    response.delete_cookie(settings.SESSION_COOKIE_NAME, path="/")
    return {"status": "logged_out"}


@router.get("/api/auth/me")
def get_me(user: User = Depends(get_current_user)):
    return {"user": _serialize_user(user)}


@router.post("/api/auth/change-password")
def change_password(
    payload: ChangePasswordRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect")
    user.password_hash = hash_password(payload.new_password)
    db.commit()
    log_audit_event(db, "change_password", "user", user_id=user.id, resource_id=str(user.id))
    return {"status": "password_updated"}


@router.get("/api/profile")
def get_profile(user: User = Depends(get_current_user)):
    return _serialize_user(user)


@router.put("/api/profile")
def update_profile(
    payload: UserProfileUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()

    if not user.profile:
        user.profile = UserProfile(user_id=user.id)
        db.add(user.profile)

    data = payload.model_dump(exclude_unset=True, exclude={"full_name"})
    for key, val in data.items():
        setattr(user.profile, key, val)

    db.commit()
    db.refresh(user)
    return {"user": _serialize_user(user)}


@router.put("/api/preferences")
def update_preferences(
    payload: UserPreferenceUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not user.preferences:
        user.preferences = UserPreference(user_id=user.id)
        db.add(user.preferences)

    for key, val in payload.model_dump(exclude_unset=True).items():
        setattr(user.preferences, key, val)

    db.commit()
    db.refresh(user)
    return {"preferences": _serialize_user(user)["preferences"]}
