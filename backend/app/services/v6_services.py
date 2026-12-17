"""v6 platform services: customizable dashboard aggregates and validation."""
from datetime import date, datetime, timezone
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from app.models import CitizenReminder, DashboardFavorite, DashboardProfile

ALLOWED_WIDGETS = [
    "metrics",
    "quick_actions",
    "activity",
    "workspace_customizer",
    "saved_schemes",
    "recommended_schemes",
    "recent_assessments",
    "notifications",
    "favorites",
    "reminders",
]
DEFAULT_WIDGETS = [
    "metrics",
    "quick_actions",
    "activity",
    "workspace_customizer",
    "saved_schemes",
    "recommended_schemes",
    "recent_assessments",
    "notifications",
    "favorites",
    "reminders",
]
ROLE_PRESETS = ["citizen", "student", "farmer", "business", "senior", "admin"]
MAX_PROFILES = 10
MAX_FAVORITES = 50
MAX_REMINDERS = 200


def normalize_layout(layout: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    raw = layout if isinstance(layout, dict) else {}
    widgets = raw.get("widget_order", DEFAULT_WIDGETS)
    if not isinstance(widgets, list):
        raise ValueError("widget_order must be a list")
    cleaned: List[str] = []
    for widget in widgets:
        if not isinstance(widget, str):
            raise ValueError("widget_order entries must be strings")
        if widget in ALLOWED_WIDGETS and widget not in cleaned:
            cleaned.append(widget)
    density = raw.get("density", "comfortable")
    if density not in ("comfortable", "compact"):
        density = "comfortable"
    return {"widget_order": cleaned, "density": density}


def serialize_profile(profile: DashboardProfile) -> Dict[str, Any]:
    return {
        "id": profile.id,
        "name": profile.name,
        "role_preset": profile.role_preset,
        "layout_json": normalize_layout(profile.layout_json),
        "is_active": profile.is_active,
        "created_at": profile.created_at.isoformat(),
        "updated_at": profile.updated_at.isoformat(),
    }


def serialize_favorite(fav: DashboardFavorite) -> Dict[str, Any]:
    return {
        "id": fav.id,
        "label": fav.label,
        "href": fav.href,
        "category": fav.category,
        "sort_order": fav.sort_order,
        "created_at": fav.created_at.isoformat(),
    }


def serialize_reminder(rem: CitizenReminder) -> Dict[str, Any]:
    today = date.today().isoformat()
    return {
        "id": rem.id,
        "title": rem.title,
        "notes": rem.notes,
        "due_date": rem.due_date,
        "channel": rem.channel,
        "status": rem.status,
        "related_href": rem.related_href,
        "is_overdue": rem.status == "OPEN" and rem.due_date < today,
        "completed_at": rem.completed_at.isoformat() if rem.completed_at else None,
        "created_at": rem.created_at.isoformat(),
    }


def ensure_active_profile(db: Session, user_id: int) -> DashboardProfile:
    active = (
        db.query(DashboardProfile)
        .filter(DashboardProfile.user_id == user_id, DashboardProfile.is_active.is_(True))
        .order_by(DashboardProfile.id.asc())
        .first()
    )
    if active:
        return active
    existing = (
        db.query(DashboardProfile)
        .filter(DashboardProfile.user_id == user_id)
        .order_by(DashboardProfile.id.asc())
        .first()
    )
    if existing:
        existing.is_active = True
        db.commit()
        db.refresh(existing)
        return existing
    profile = DashboardProfile(
        user_id=user_id,
        name="Personal",
        role_preset="citizen",
        layout_json=normalize_layout(None),
        is_active=True,
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


def get_dashboard_payload(db: Session, user_id: int) -> Dict[str, Any]:
    active = ensure_active_profile(db, user_id)
    profiles = (
        db.query(DashboardProfile)
        .filter(DashboardProfile.user_id == user_id)
        .order_by(DashboardProfile.id.asc())
        .all()
    )
    favorites = (
        db.query(DashboardFavorite)
        .filter(DashboardFavorite.user_id == user_id)
        .order_by(DashboardFavorite.sort_order.asc(), DashboardFavorite.id.asc())
        .all()
    )
    reminders = (
        db.query(CitizenReminder)
        .filter(CitizenReminder.user_id == user_id)
        .order_by(CitizenReminder.status.asc(), CitizenReminder.due_date.asc(), CitizenReminder.id.asc())
        .all()
    )
    now = datetime.now(timezone.utc)
    from app.services.v6_ai_services import build_smart_alerts

    alerts = build_smart_alerts(db, user_id)
    return {
        "active_profile": serialize_profile(active),
        "profiles": [serialize_profile(p) for p in profiles],
        "favorites": [serialize_favorite(f) for f in favorites],
        "reminders": [serialize_reminder(r) for r in reminders],
        "available_widgets": ALLOWED_WIDGETS,
        "role_presets": ROLE_PRESETS,
        "alerts": alerts,
        "summary": {
            "profiles_count": len(profiles),
            "favorites_count": len(favorites),
            "open_reminders_count": sum(1 for r in reminders if r.status == "OPEN"),
            "overdue_reminders_count": sum(
                1 for r in reminders if r.status == "OPEN" and r.due_date < now.date().isoformat()
            ),
            "smart_alerts_count": len(alerts),
        },
    }


def validate_due_date(value: str) -> str:
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError("due_date must be an ISO date (YYYY-MM-DD)") from exc
    return parsed.isoformat()
