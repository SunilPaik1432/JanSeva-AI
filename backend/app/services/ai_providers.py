"""Provider-agnostic AI routing status and optional hosted completion adapter.

The default deployment stays fully local (Ollama) or deterministic fallback at INR 0.
An operator can opt into any OpenAI-compatible hosted endpoint by setting
AI_PROVIDER=openai_compatible plus HOSTED_AI_* environment variables. Secrets are
never returned by the status endpoint or written to logs.
"""
from typing import Any, Dict, Optional
import logging
import httpx

from app.core.config import get_settings

logger = logging.getLogger(__name__)


def get_provider_status() -> Dict[str, Any]:
    settings = get_settings()
    provider = (settings.AI_PROVIDER or "ollama").strip().lower()
    if provider == "deterministic":
        return {
            "active_provider": "deterministic",
            "available": True,
            "configured": True,
            "model": None,
            "fallback": None,
            "reason": "Deterministic mode explicitly selected; no live model calls.",
        }
    if provider == "openai_compatible":
        configured = bool(
            settings.HOSTED_AI_BASE_URL
            and settings.HOSTED_AI_API_KEY
            and settings.HOSTED_AI_MODEL
        )
        return {
            "active_provider": "openai_compatible",
            "available": configured,
            "configured": configured,
            "model": settings.HOSTED_AI_MODEL or None,
            "fallback": "deterministic",
            "reason": None if configured else "HOSTED_AI_* variables are incomplete.",
        }
    if provider == "ollama":
        from app.services.ollama_client import check_ollama_health

        health = check_ollama_health()
        return {
            "active_provider": "ollama",
            "available": bool(health.get("available")),
            "configured": bool(settings.OLLAMA_ENABLED),
            "model": settings.OLLAMA_CHAT_MODEL if settings.OLLAMA_ENABLED else None,
            "base_url": settings.OLLAMA_BASE_URL if settings.OLLAMA_ENABLED else None,
            "models": health.get("models", []),
            "reason": health.get("reason"),
            "fallback": "deterministic",
        }
    return {
        "active_provider": provider,
        "available": False,
        "configured": False,
        "model": None,
        "fallback": "deterministic",
        "reason": "Unsupported AI_PROVIDER value.",
    }


def complete_with_provider(
    system_prompt: str,
    user_prompt: str,
    model_name: Optional[str] = None,
    max_tokens: int = 420,
    temperature: float = 0.15,
) -> Dict[str, Any]:
    """Single completion abstraction with deterministic failure fallback.

    Callers must handle ok=False by using their deterministic workflow. This adapter
    never raises for network errors and never includes credentials in the response.
    """
    settings = get_settings()
    provider = (settings.AI_PROVIDER or "ollama").strip().lower()
    if provider == "deterministic":
        return {
            "ok": False,
            "provider": "deterministic",
            "error": "Live model disabled; use deterministic workflow.",
            "text": "",
            "model": None,
        }
    if provider == "openai_compatible":
        if not (
            settings.HOSTED_AI_BASE_URL
            and settings.HOSTED_AI_API_KEY
            and settings.HOSTED_AI_MODEL
        ):
            return {
                "ok": False,
                "provider": "openai_compatible",
                "error": "Hosted provider is not fully configured.",
                "text": "",
                "model": None,
            }
        base_url = settings.HOSTED_AI_BASE_URL.rstrip("/")
        chosen_model = settings.HOSTED_AI_MODEL
        try:
            with httpx.Client(timeout=settings.HOSTED_AI_TIMEOUT_SECONDS) as client:
                resp = client.post(
                    f"{base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {settings.HOSTED_AI_API_KEY}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": chosen_model,
                        "temperature": temperature,
                        "max_tokens": max_tokens,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                    },
                )
            if resp.status_code != 200:
                logger.warning("Hosted completion HTTP %d", resp.status_code)
                return {
                    "ok": False,
                    "provider": "openai_compatible",
                    "error": f"Hosted provider HTTP {resp.status_code}",
                    "text": "",
                    "model": chosen_model,
                }
            body = resp.json()
            choices = body.get("choices") or []
            message = (choices[0].get("message") or {}) if choices else {}
            text = (message.get("content") or "").strip()
            if not text:
                return {
                    "ok": False,
                    "provider": "openai_compatible",
                    "error": "Empty hosted model response",
                    "text": "",
                    "model": chosen_model,
                }
            return {
                "ok": True,
                "provider": "openai_compatible",
                "text": text,
                "model": body.get("model") or chosen_model,
                "usage": body.get("usage") or {},
            }
        except Exception as exc:
            category = "timeout" if isinstance(exc, httpx.TimeoutException) else "request failed"
            logger.warning("Hosted completion %s", category)
            return {
                "ok": False,
                "provider": "openai_compatible",
                "error": category,
                "text": "",
                "model": chosen_model,
            }
    if provider == "ollama":
        from app.services.ollama_client import generate_chat_completion

        res = generate_chat_completion(
            system_prompt,
            user_prompt,
            model_name=model_name,
            max_tokens=max_tokens,
            temperature=temperature,
        )
        return {
            "ok": bool(res.get("ok")),
            "provider": "ollama",
            "error": res.get("error"),
            "text": res.get("text", ""),
            "model": res.get("model"),
            "duration_ms": res.get("duration_ms"),
        }
    return {
        "ok": False,
        "provider": provider,
        "error": "Unsupported AI_PROVIDER value.",
        "text": "",
        "model": None,
    }
