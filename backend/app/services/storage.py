"""User-scoped object storage abstraction for local, database and optional S3 backends."""
import hashlib
import importlib.util
import logging
import re
import uuid
from pathlib import Path
from typing import Any, BinaryIO, Dict, Optional
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.models import StoredObject

logger = logging.getLogger(__name__)


class StorageError(ValueError):
    """Invalid storage request (mapped to HTTP 400 by API routes)."""


class StorageUnavailable(RuntimeError):
    """Configured storage backend cannot be used (mapped to HTTP 503)."""


def _safe_filename(filename: str) -> str:
    base = Path(filename or "object.bin").name.strip() or "object.bin"
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", base).strip("._")
    if not cleaned:
        cleaned = "object.bin"
    return cleaned[:120]


def _object_key(user_id: int, filename: str) -> str:
    return f"u{int(user_id)}/{uuid.uuid4().hex}-{_safe_filename(filename)}"


def _local_path(object_key: str) -> Path:
    settings = get_settings()
    base = settings.storage_path.resolve()
    candidate = (base / object_key).resolve()
    try:
        candidate.relative_to(base)
    except ValueError as exc:
        raise StorageError("Invalid object key") from exc
    return candidate


def _s3_client(settings):
    if importlib.util.find_spec("boto3") is None:
        raise StorageUnavailable("S3 backend requires the optional boto3 dependency")
    if not (settings.S3_BUCKET and settings.S3_ACCESS_KEY_ID and settings.S3_SECRET_ACCESS_KEY):
        raise StorageUnavailable("S3 backend is missing bucket or credentials")
    import boto3

    kwargs: Dict[str, Any] = {
        "aws_access_key_id": settings.S3_ACCESS_KEY_ID,
        "aws_secret_access_key": settings.S3_SECRET_ACCESS_KEY,
    }
    if settings.S3_REGION:
        kwargs["region_name"] = settings.S3_REGION
    if settings.S3_ENDPOINT_URL:
        kwargs["endpoint_url"] = settings.S3_ENDPOINT_URL
    return boto3.client("s3", **kwargs)


def get_storage_status() -> Dict[str, Any]:
    settings = get_settings()
    backend = (settings.STORAGE_BACKEND or "local").strip().lower()
    if backend == "local":
        return {
            "backend": "local",
            "ready": True,
            "detail": "Local persistent directory; mount a volume for multi-instance deployments.",
        }
    if backend == "database":
        return {
            "backend": "database",
            "ready": True,
            "detail": "Object bytes are stored in the application database.",
        }
    if backend == "s3":
        configured = bool(
            settings.S3_BUCKET
            and settings.S3_ACCESS_KEY_ID
            and settings.S3_SECRET_ACCESS_KEY
        )
        dependency = importlib.util.find_spec("boto3") is not None
        return {
            "backend": "s3",
            "ready": configured and dependency,
            "configured": configured,
            "dependency_available": dependency,
            "bucket": settings.S3_BUCKET or None,
            "detail": "Optional S3-compatible object storage.",
        }
    return {"backend": backend, "ready": False, "detail": "Unsupported STORAGE_BACKEND value."}


def put_object(
    db: Session,
    user_id: int,
    filename: str,
    mime_type: str,
    data: bytes,
) -> StoredObject:
    settings = get_settings()
    backend = (settings.STORAGE_BACKEND or "local").strip().lower()
    max_bytes = max(1, settings.STORAGE_MAX_OBJECT_MB) * 1024 * 1024
    if len(data) > max_bytes:
        raise StorageError(f"Object exceeds STORAGE_MAX_OBJECT_MB ({settings.STORAGE_MAX_OBJECT_MB} MB)")
    key = _object_key(user_id, filename)
    digest = hashlib.sha256(data).hexdigest()
    obj = StoredObject(
        user_id=user_id,
        object_key=key,
        filename=_safe_filename(filename),
        mime_type=(mime_type or "application/octet-stream")[:120],
        size_bytes=len(data),
        backend=backend,
        sha256=digest,
    )
    if backend == "local":
        path = _local_path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        obj.storage_path = key
    elif backend == "database":
        obj.data = data
    elif backend == "s3":
        client = _s3_client(settings)
        try:
            client.put_object(Bucket=settings.S3_BUCKET, Key=key, Body=data, ContentType=obj.mime_type)
        except Exception as exc:
            raise StorageUnavailable(f"S3 put failed: {str(exc)[:160]}") from exc
    else:
        raise StorageUnavailable("Unsupported STORAGE_BACKEND value")
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get_object(db: Session, user_id: int, object_id: int) -> Optional[StoredObject]:
    return (
        db.query(StoredObject)
        .filter(StoredObject.id == object_id, StoredObject.user_id == user_id)
        .first()
    )


def list_objects(db: Session, user_id: int, limit: int = 50) -> list[StoredObject]:
    return (
        db.query(StoredObject)
        .filter(StoredObject.user_id == user_id)
        .order_by(StoredObject.created_at.desc(), StoredObject.id.desc())
        .limit(max(1, min(limit, 200)))
        .all()
    )


def read_object(obj: StoredObject) -> bytes:
    if obj.backend == "local":
        path = _local_path(obj.object_key)
        try:
            return path.read_bytes()
        except FileNotFoundError as exc:
            raise StorageUnavailable("Stored local object is missing") from exc
    if obj.backend == "database":
        return bytes(obj.data or b"")
    if obj.backend == "s3":
        settings = get_settings()
        client = _s3_client(settings)
        try:
            resp = client.get_object(Bucket=settings.S3_BUCKET, Key=obj.object_key)
            return resp["Body"].read()
        except Exception as exc:
            raise StorageUnavailable(f"S3 read failed: {str(exc)[:160]}") from exc
    raise StorageUnavailable("Unsupported storage backend on object")


def delete_object(db: Session, obj: StoredObject) -> None:
    settings = get_settings()
    if obj.backend == "local":
        try:
            _local_path(obj.object_key).unlink(missing_ok=True)
        except StorageError:
            pass
    elif obj.backend == "s3":
        try:
            client = _s3_client(settings)
            client.delete_object(Bucket=settings.S3_BUCKET, Key=obj.object_key)
        except Exception as exc:
            # Database metadata is still removed; lifecycle policy can clean orphans.
            logger.warning("S3 delete failed for %s: %s", obj.object_key, str(exc)[:160])
    db.delete(obj)
    db.commit()


def serialize_object(obj: StoredObject) -> Dict[str, Any]:
    return {
        "id": obj.id,
        "object_key": obj.object_key,
        "filename": obj.filename,
        "mime_type": obj.mime_type,
        "size_bytes": obj.size_bytes,
        "backend": obj.backend,
        "sha256": obj.sha256,
        "created_at": obj.created_at.isoformat(),
    }


def read_stream(stream: BinaryIO, max_bytes: int) -> bytes:
    data = stream.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise StorageError("Object exceeds configured size limit")
    return data
