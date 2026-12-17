"""v6 platform routes: customizable dashboards, favorites, reminders, provider/storage status and objects."""
from datetime import datetime, timezone
from typing import Any, Dict, List, Literal, Optional
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import Response
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.db.session import get_db
from app.models import (
    CitizenReminder,
    DashboardFavorite,
    DashboardProfile,
    User,
)
from app.security.auth import get_current_user, log_audit_event
from app.services import storage
from app.services.ai_providers import get_provider_status
from app.services.v6_services import (
    DEFAULT_WIDGETS,
    MAX_FAVORITES,
    MAX_PROFILES,
    MAX_REMINDERS,
    ensure_active_profile,
    get_dashboard_payload,
    normalize_layout,
    serialize_favorite,
    serialize_profile,
    serialize_reminder,
    validate_due_date,
)

router = APIRouter(prefix="/api/v6", tags=["v6-platform"])


def _safe_href(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    value = value.strip()
    if not value:
        return None
    if not value.startswith("/") or value.startswith("//") or any(c.isspace() for c in value):
        raise ValueError("href must be an internal absolute path starting with /")
    if len(value) > 300:
        raise ValueError("href is too long")
    return value


class ProfileCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    role_preset: Literal["citizen", "student", "farmer", "business", "senior", "admin"] = "citizen"
    layout_json: Dict[str, Any] = Field(default_factory=lambda: {"widget_order": DEFAULT_WIDGETS, "density": "comfortable"})
    activate: bool = False

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Profile name cannot be empty")
        return cleaned


class ProfileUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=80)
    role_preset: Optional[Literal["citizen", "student", "farmer", "business", "senior", "admin"]] = None
    layout_json: Optional[Dict[str, Any]] = None


class FavoriteCreateRequest(BaseModel):
    label: str = Field(min_length=1, max_length=120)
    href: str = Field(min_length=1, max_length=300)
    category: str = Field(default="GENERAL", max_length=40)
    sort_order: int = Field(default=0, ge=-1000, le=1000)

    @field_validator("href")
    @classmethod
    def valid_href(cls, value: str) -> str:
        cleaned = _safe_href(value)
        if not cleaned:
            raise ValueError("href is required")
        return cleaned

    @field_validator("label", "category")
    @classmethod
    def clean_text(cls, value: str) -> str:
        return value.strip()


class ReminderCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    notes: Optional[str] = Field(default=None, max_length=2000)
    due_date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    channel: Literal["IN_APP", "EMAIL", "BOTH"] = "IN_APP"
    related_href: Optional[str] = Field(default=None, max_length=300)

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str) -> str:
        return value.strip()

    @field_validator("due_date")
    @classmethod
    def valid_due_date(cls, value: str) -> str:
        return validate_due_date(value)

    @field_validator("related_href")
    @classmethod
    def valid_related(cls, value: Optional[str]) -> Optional[str]:
        return _safe_href(value)


@router.get("/platform/status")
def platform_status(user: User = Depends(get_current_user)):
    settings = get_settings()
    return {
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
        "provider": get_provider_status(),
        "storage": storage.get_storage_status(),
        "capabilities": [
            "dashboard_profiles",
            "favorites",
            "reminders",
            "provider_abstraction",
            "configurable_storage",
        ],
    }


# --- Dashboard profiles ---


@router.get("/dashboard")
def get_dashboard_v6(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_dashboard_payload(db, user.id)


@router.get("/dashboard/profiles")
def list_dashboard_profiles(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ensure_active_profile(db, user.id)
    rows = (
        db.query(DashboardProfile)
        .filter(DashboardProfile.user_id == user.id)
        .order_by(DashboardProfile.id.asc())
        .all()
    )
    return {"profiles": [serialize_profile(p) for p in rows]}


@router.post("/dashboard/profiles", status_code=status.HTTP_201_CREATED)
def create_dashboard_profile(
    payload: ProfileCreateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ensure_active_profile(db, user.id)
    count = db.query(DashboardProfile).filter(DashboardProfile.user_id == user.id).count()
    if count >= MAX_PROFILES:
        raise HTTPException(status_code=409, detail=f"Maximum {MAX_PROFILES} dashboard profiles allowed")
    if (
        db.query(DashboardProfile.id)
        .filter(DashboardProfile.user_id == user.id, DashboardProfile.name == payload.name)
        .first()
    ):
        raise HTTPException(status_code=409, detail="A profile with this name already exists")
    layout = normalize_layout(payload.layout_json)
    if payload.activate:
        db.query(DashboardProfile).filter(DashboardProfile.user_id == user.id).update({"is_active": False})
    profile = DashboardProfile(
        user_id=user.id,
        name=payload.name,
        role_preset=payload.role_preset,
        layout_json=layout,
        is_active=payload.activate,
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return serialize_profile(profile)


@router.put("/dashboard/profiles/{profile_id}")
def update_dashboard_profile(
    profile_id: int,
    payload: ProfileUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = (
        db.query(DashboardProfile)
        .filter(DashboardProfile.id == profile_id, DashboardProfile.user_id == user.id)
        .first()
    )
    if not profile:
        raise HTTPException(status_code=404, detail="Dashboard profile not found")
    if payload.name is not None:
        name = payload.name.strip()
        duplicate = (
            db.query(DashboardProfile.id)
            .filter(
                DashboardProfile.user_id == user.id,
                DashboardProfile.name == name,
                DashboardProfile.id != profile.id,
            )
            .first()
        )
        if duplicate:
            raise HTTPException(status_code=409, detail="A profile with this name already exists")
        profile.name = name
    if payload.role_preset is not None:
        profile.role_preset = payload.role_preset
    if payload.layout_json is not None:
        profile.layout_json = normalize_layout(payload.layout_json)
    db.commit()
    db.refresh(profile)
    return serialize_profile(profile)


@router.post("/dashboard/profiles/{profile_id}/activate")
def activate_dashboard_profile(
    profile_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = (
        db.query(DashboardProfile)
        .filter(DashboardProfile.id == profile_id, DashboardProfile.user_id == user.id)
        .first()
    )
    if not profile:
        raise HTTPException(status_code=404, detail="Dashboard profile not found")
    db.query(DashboardProfile).filter(DashboardProfile.user_id == user.id).update({"is_active": False})
    profile.is_active = True
    db.commit()
    db.refresh(profile)
    return serialize_profile(profile)


@router.delete("/dashboard/profiles/{profile_id}")
def delete_dashboard_profile(
    profile_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = (
        db.query(DashboardProfile)
        .filter(DashboardProfile.id == profile_id, DashboardProfile.user_id == user.id)
        .first()
    )
    if not profile:
        raise HTTPException(status_code=404, detail="Dashboard profile not found")
    was_active = profile.is_active
    db.delete(profile)
    db.commit()
    if was_active:
        replacement = (
            db.query(DashboardProfile)
            .filter(DashboardProfile.user_id == user.id)
            .order_by(DashboardProfile.id.asc())
            .first()
        )
        if replacement:
            replacement.is_active = True
            db.commit()
        else:
            ensure_active_profile(db, user.id)
    return {"deleted_profile_id": profile_id, "active_profile": serialize_profile(ensure_active_profile(db, user.id))}


# --- Favorites (quick links) ---


@router.get("/dashboard/favorites")
def list_favorites(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(DashboardFavorite)
        .filter(DashboardFavorite.user_id == user.id)
        .order_by(DashboardFavorite.sort_order.asc(), DashboardFavorite.id.asc())
        .all()
    )
    return {"favorites": [serialize_favorite(f) for f in rows]}


@router.post("/dashboard/favorites", status_code=status.HTTP_201_CREATED)
def create_favorite(
    payload: FavoriteCreateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    count = db.query(DashboardFavorite).filter(DashboardFavorite.user_id == user.id).count()
    if count >= MAX_FAVORITES:
        raise HTTPException(status_code=409, detail=f"Maximum {MAX_FAVORITES} favorites allowed")
    fav = DashboardFavorite(
        user_id=user.id,
        label=payload.label,
        href=payload.href,
        category=payload.category.upper() or "GENERAL",
        sort_order=payload.sort_order,
    )
    db.add(fav)
    db.commit()
    db.refresh(fav)
    return serialize_favorite(fav)


@router.delete("/dashboard/favorites/{favorite_id}")
def delete_favorite(
    favorite_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    fav = (
        db.query(DashboardFavorite)
        .filter(DashboardFavorite.id == favorite_id, DashboardFavorite.user_id == user.id)
        .first()
    )
    if not fav:
        raise HTTPException(status_code=404, detail="Favorite not found")
    db.delete(fav)
    db.commit()
    return {"deleted_favorite_id": favorite_id}


# --- Reminders ---


@router.get("/reminders")
def list_reminders(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(CitizenReminder)
        .filter(CitizenReminder.user_id == user.id)
        .order_by(CitizenReminder.status.asc(), CitizenReminder.due_date.asc(), CitizenReminder.id.asc())
        .all()
    )
    return {"reminders": [serialize_reminder(r) for r in rows]}


@router.post("/reminders", status_code=status.HTTP_201_CREATED)
def create_reminder(
    payload: ReminderCreateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    count = db.query(CitizenReminder).filter(CitizenReminder.user_id == user.id).count()
    if count >= MAX_REMINDERS:
        raise HTTPException(status_code=409, detail=f"Maximum {MAX_REMINDERS} reminders allowed")
    rem = CitizenReminder(
        user_id=user.id,
        title=payload.title,
        notes=payload.notes,
        due_date=payload.due_date,
        channel=payload.channel,
        related_href=payload.related_href,
        status="OPEN",
    )
    db.add(rem)
    db.commit()
    db.refresh(rem)
    log_audit_event(db, "reminder_created", "reminder", user_id=user.id, resource_id=str(rem.id))
    return serialize_reminder(rem)


@router.post("/reminders/{reminder_id}/complete")
def complete_reminder(
    reminder_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rem = (
        db.query(CitizenReminder)
        .filter(CitizenReminder.id == reminder_id, CitizenReminder.user_id == user.id)
        .first()
    )
    if not rem:
        raise HTTPException(status_code=404, detail="Reminder not found")
    rem.status = "DONE"
    rem.completed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(rem)
    return serialize_reminder(rem)


@router.delete("/reminders/{reminder_id}")
def delete_reminder(
    reminder_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rem = (
        db.query(CitizenReminder)
        .filter(CitizenReminder.id == reminder_id, CitizenReminder.user_id == user.id)
        .first()
    )
    if not rem:
        raise HTTPException(status_code=404, detail="Reminder not found")
    db.delete(rem)
    db.commit()
    return {"deleted_reminder_id": reminder_id}


# --- Configurable user-scoped object storage ---


@router.get("/storage/status")
def storage_status(user: User = Depends(get_current_user)):
    return storage.get_storage_status()


@router.get("/storage/objects")
def list_storage_objects(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    objects: List[Any] = storage.list_objects(db, user.id)
    return {"objects": [storage.serialize_object(o) for o in objects]}


@router.post("/storage/objects", status_code=status.HTTP_201_CREATED)
def upload_storage_object(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    max_bytes = max(1, settings.STORAGE_MAX_OBJECT_MB) * 1024 * 1024
    try:
        data = file.file.read(max_bytes + 1)
        if len(data) > max_bytes:
            raise HTTPException(status_code=413, detail="Object exceeds configured size limit")
        obj = storage.put_object(
            db,
            user.id,
            file.filename or "object.bin",
            file.content_type or "application/octet-stream",
            data,
        )
    except storage.StorageUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except storage.StorageError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    log_audit_event(db, "object_uploaded", "stored_object", user_id=user.id, resource_id=str(obj.id))
    return storage.serialize_object(obj)


@router.get("/storage/objects/{object_id}/download")
def download_storage_object(
    object_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    obj = storage.get_object(db, user.id, object_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Stored object not found")
    try:
        data = storage.read_object(obj)
    except storage.StorageUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    safe_name = obj.filename.replace('"', "").replace("\r", "").replace("\n", "")
    return Response(
        content=data,
        media_type=obj.mime_type,
        headers={"Content-Disposition": f'attachment; filename="{safe_name}"'},
    )


@router.delete("/storage/objects/{object_id}")
def delete_storage_object(
    object_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    obj = storage.get_object(db, user.id, object_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Stored object not found")
    storage.delete_object(db, obj)
    return {"deleted_object_id": object_id}
