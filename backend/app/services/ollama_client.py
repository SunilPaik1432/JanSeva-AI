"""Local Ollama HTTP client with embedding cache, keep-alive, and streaming support."""
import json
import threading
import time
from collections import OrderedDict
from typing import Any, Dict, Iterator, List, Optional
import httpx
from app.core.config import get_settings
from app.services.model_router import model_router

settings = get_settings()

_http_client: Optional[httpx.Client] = None
_embed_cache_lock = threading.Lock()
_embed_cache: "OrderedDict[str, List[float]]" = OrderedDict()
_EMBED_CACHE_MAX = 512


def get_ollama_client() -> httpx.Client:
    global _http_client
    if _http_client is None or _http_client.is_closed:
        _http_client = httpx.Client(
            base_url=settings.OLLAMA_BASE_URL,
            timeout=httpx.Timeout(settings.OLLAMA_TIMEOUT_SECONDS, connect=3.0),
            limits=httpx.Limits(max_keepalive_connections=4, max_connections=8),
        )
    return _http_client


def check_ollama_health() -> Dict[str, Any]:
    if not settings.OLLAMA_ENABLED:
        return {"available": False, "reason": "OLLAMA_ENABLED=false", "models": [], "router": model_router.get_metrics()}
    try:
        client = get_ollama_client()
        resp = client.get("/api/tags", timeout=3.0)
        if resp.status_code != 200:
            return {"available": False, "reason": f"HTTP {resp.status_code}", "models": [], "router": model_router.get_metrics()}
        data = resp.json()
        models = [m.get("name") for m in data.get("models", []) if m.get("name")]
        return {
            "available": True,
            "base_url": settings.OLLAMA_BASE_URL,
            "models": models,
            "chat_model_ready": settings.OLLAMA_CHAT_MODEL in models or any(
                m.startswith(settings.OLLAMA_CHAT_MODEL.split(":")[0]) for m in models
            ),
            "embed_model_ready": settings.OLLAMA_EMBED_MODEL in models or any(
                m.startswith(settings.OLLAMA_EMBED_MODEL.split(":")[0]) for m in models
            ),
            "router": model_router.get_metrics(),
        }
    except Exception as exc:
        return {"available": False, "reason": str(exc)[:200], "models": [], "router": model_router.get_metrics()}


def embed_text(text: str) -> Optional[List[float]]:
    if not settings.OLLAMA_ENABLED or not text.strip():
        return None
    cache_key = text.strip()[:2000]
    with _embed_cache_lock:
        if cache_key in _embed_cache:
            _embed_cache.move_to_end(cache_key)
            return _embed_cache[cache_key]

    try:
        client = get_ollama_client()
        resp = client.post(
            "/api/embeddings",
            json={
                "model": settings.OLLAMA_EMBED_MODEL,
                "prompt": cache_key,
                "keep_alive": "10m",
            },
            timeout=8.0,
        )
        if resp.status_code == 200:
            vec = resp.json().get("embedding")
            if isinstance(vec, list) and vec:
                with _embed_cache_lock:
                    _embed_cache[cache_key] = vec
                    if len(_embed_cache) > _EMBED_CACHE_MAX:
                        _embed_cache.popitem(last=False)
                return vec
    except Exception:
        return None
    return None


def generate_chat_completion(
    system_prompt: str,
    user_prompt: str,
    model_name: Optional[str] = None,
    max_tokens: int = 420,
    temperature: float = 0.15,
    num_ctx: int = 3072,
    timeout_seconds: Optional[float] = None,
) -> Dict[str, Any]:
    """Call local Ollama /api/chat with low temperature, keep_alive, and circuit breaker tracking."""
    if not settings.OLLAMA_ENABLED or not settings.ENABLE_LOCAL_LLM:
        return {"ok": False, "error": "Ollama disabled", "text": "", "duration_ms": 0}

    chosen_model = model_name or settings.OLLAMA_CHAT_MODEL
    if not model_router.acquire_slot(timeout=4.0):
        return {"ok": False, "error": "Local LLM queue busy", "text": "", "model": chosen_model, "duration_ms": 0}

    start = time.perf_counter()
    try:
        client = get_ollama_client()
        req_timeout = timeout_seconds or settings.OLLAMA_TIMEOUT_SECONDS
        req_body: Dict[str, Any] = {
            "model": chosen_model,
            "stream": False,
            "keep_alive": "10m",
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
                "num_ctx": num_ctx,
            },
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        if chosen_model.startswith("qwen3"):
            req_body["think"] = False
        resp = client.post(
            "/api/chat",
            json=req_body,
            timeout=req_timeout,
        )
        duration_ms = int((time.perf_counter() - start) * 1000)
        if resp.status_code != 200:
            model_router.record_failure(chosen_model, duration_ms)
            return {
                "ok": False,
                "error": f"Ollama HTTP {resp.status_code}",
                "text": "",
                "model": chosen_model,
                "duration_ms": duration_ms,
            }
        data = resp.json()
        content = (data.get("message") or {}).get("content", "").strip()
        if not content:
            model_router.record_failure(chosen_model, duration_ms)
            return {
                "ok": False,
                "error": "Empty model response",
                "text": "",
                "model": chosen_model,
                "duration_ms": duration_ms,
            }
        model_router.record_success(chosen_model, duration_ms)
        return {
            "ok": True,
            "text": content,
            "model": chosen_model,
            "duration_ms": duration_ms,
            "prompt_tokens": data.get("prompt_eval_count"),
            "completion_tokens": data.get("eval_count"),
        }
    except Exception as exc:
        duration_ms = int((time.perf_counter() - start) * 1000)
        model_router.record_failure(chosen_model, duration_ms)
        return {
            "ok": False,
            "error": str(exc)[:200],
            "text": "",
            "model": chosen_model,
            "duration_ms": duration_ms,
        }
    finally:
        model_router.release_slot()


def stream_chat_completion(
    system_prompt: str,
    user_prompt: str,
    model_name: Optional[str] = None,
    max_tokens: int = 420,
    temperature: float = 0.15,
    num_ctx: int = 3072,
    timeout_seconds: Optional[float] = None,
) -> Iterator[Dict[str, Any]]:
    """True token-by-token streaming from Ollama /api/chat (not post-hoc simulated chunks)."""
    if not settings.OLLAMA_ENABLED or not settings.ENABLE_LOCAL_LLM:
        yield {"type": "error", "error": "Ollama disabled"}
        return

    chosen_model = model_name or settings.OLLAMA_CHAT_MODEL
    if not model_router.acquire_slot(timeout=4.0):
        yield {"type": "error", "error": "Local LLM queue busy"}
        return

    start = time.perf_counter()
    first_token_ms: Optional[int] = None
    full_chunks: List[str] = []
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None

    try:
        client = get_ollama_client()
        req_timeout = timeout_seconds or settings.OLLAMA_TIMEOUT_SECONDS
        with client.stream(
            "POST",
            "/api/chat",
            json={
                "model": chosen_model,
                "stream": True,
                "keep_alive": "10m",
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens,
                    "num_ctx": num_ctx,
                },
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            },
            timeout=req_timeout,
        ) as resp:
            if resp.status_code != 200:
                dur = int((time.perf_counter() - start) * 1000)
                model_router.record_failure(chosen_model, dur)
                yield {"type": "error", "error": f"Ollama HTTP {resp.status_code}", "duration_ms": dur}
                return

            for line in resp.iter_lines():
                if not line:
                    continue
                try:
                    pkt = json.loads(line)
                except json.JSONDecodeError:
                    pkt = {}
                delta = (pkt.get("message") or {}).get("content", "")
                if delta:
                    if first_token_ms is None:
                        first_token_ms = int((time.perf_counter() - start) * 1000)
                    full_chunks.append(delta)
                    yield {"type": "token", "delta": delta, "first_token_ms": first_token_ms}
                if pkt.get("done"):
                    prompt_tokens = pkt.get("prompt_eval_count")
                    completion_tokens = pkt.get("eval_count")
                    break

        dur = int((time.perf_counter() - start) * 1000)
        text = "".join(full_chunks).strip()
        if not text:
            model_router.record_failure(chosen_model, dur)
            yield {"type": "error", "error": "Empty streamed response", "duration_ms": dur}
            return
        model_router.record_success(chosen_model, dur)
        yield {
            "type": "done",
            "text": text,
            "model": chosen_model,
            "duration_ms": dur,
            "first_token_ms": first_token_ms or dur,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
        }
    except Exception as exc:
        dur = int((time.perf_counter() - start) * 1000)
        model_router.record_failure(chosen_model, dur)
        yield {"type": "error", "error": str(exc)[:200], "duration_ms": dur}
    finally:
        model_router.release_slot()
