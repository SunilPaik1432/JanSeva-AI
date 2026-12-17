"""JanSeva AI FastAPI Application Entrypoint (v3.0.0)."""
from contextlib import asynccontextmanager
import threading
import time
import uuid
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes_admin import router as admin_router
from app.api.routes_admin_phase2 import router as admin_phase2_router
from app.api.routes_auth import router as auth_router
from app.api.routes_citizen import router as citizen_router
from app.api.routes_phase2 import router as phase2_router
from app.api.routes_phase3_ai import router as phase3_ai_router
from app.api.routes_phase3_citizen import router as phase3_citizen_router
from app.api.routes_phase3_pro import router as phase3_pro_router
from app.api.routes_schemes import router as schemes_router
from app.api.routes_v1 import router as v1_router
from app.api.routes_v4 import router as v4_router
from app.api.routes_v5 import router as v5_router
from app.api.routes_v6 import router as v6_router
from app.api.routes_v6_ai import router as v6_ai_router
from app.core.config import get_settings
from app.db.migrations import ensure_database_migrated
from app.db.session import SessionLocal
from app.services.model_router import model_router
from app.services.seed import seed_database
from app.services.semantic_cache import semantic_cache

settings = get_settings()

_metrics_lock = threading.Lock()
_http_requests_total: dict[str, int] = {}
_http_latency_sum_ms: float = 0.0
_http_latency_count: int = 0


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_database_migrated()
    with SessionLocal() as db:
        seed_database(db, compute_embeddings=False)
    yield


app = FastAPI(
    title="JanSeva AI API",
    description=(
        "Intelligent Citizen Assistance Ecosystem (v3.0.0). "
        "Independent informational platform; not an official Government of India service."
    ),
    version="6.0.0-rc2",
    lifespan=lifespan,
)

if settings.APP_ENV.lower() == "production":
    from starlette.middleware.trustedhost import TrustedHostMiddleware

    hosts = [h.strip() for h in settings.TRUSTED_HOSTS.split(",") if h.strip()]
    if settings.RENDER_EXTERNAL_HOSTNAME:
        hosts.append(settings.RENDER_EXTERNAL_HOSTNAME)
    if not hosts or "*" in hosts:
        raise RuntimeError("Configure explicit production TRUSTED_HOSTS")
    if not settings.SESSION_COOKIE_SECURE or settings.ENABLE_PUBLIC_DEMO:
        raise RuntimeError("Production requires secure cookies and disabled public demo")
    if len(settings.SECRET_KEY) < 32 or settings.SECRET_KEY.startswith("janseva-"):
        raise RuntimeError("Set an independent production signing secret")
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=hosts + ["localhost", "127.0.0.1"])

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_observability_and_security_headers(request: Request, call_next):
    global _http_latency_sum_ms, _http_latency_count
    corr_id = request.headers.get("X-Correlation-ID") or uuid.uuid4().hex[:16]
    start = time.perf_counter()
    response = await call_next(request)
    dur_ms = (time.perf_counter() - start) * 1000.0

    with _metrics_lock:
        key = f'{request.method}:{response.status_code}'
        _http_requests_total[key] = _http_requests_total.get(key, 0) + 1
        _http_latency_sum_ms += dur_ms
        _http_latency_count += 1

    response.headers["X-Correlation-ID"] = corr_id
    response.headers["X-Response-Time-Ms"] = f"{dur_ms:.1f}"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), geolocation=(), payment=()"
    if settings.SESSION_COOKIE_SECURE or settings.APP_ENV == "production":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


@app.get("/api/metrics", include_in_schema=True, tags=["observability"])
def prometheus_metrics():
    """Prometheus-compatible text exposition format for HTTP, Router & Semantic Cache."""
    lines = [
        "# HELP janseva_http_requests_total Total HTTP requests by method and status code.",
        "# TYPE janseva_http_requests_total counter",
    ]
    with _metrics_lock:
        for k, val in sorted(_http_requests_total.items()):
            method, code = k.split(":", 1)
            lines.append(f'janseva_http_requests_total{{method="{method}",status="{code}"}} {val}')
        avg_ms = (_http_latency_sum_ms / _http_latency_count) if _http_latency_count else 0.0
    lines.extend([
        "# HELP janseva_http_request_latency_avg_ms Average HTTP request latency in milliseconds.",
        "# TYPE janseva_http_request_latency_avg_ms gauge",
        f"janseva_http_request_latency_avg_ms {avg_ms:.2f}",
    ])
    cstats = semantic_cache.stats()
    lines.extend([
        "# HELP janseva_semantic_cache_hits Semantic cache hits (public factual only).",
        "# TYPE janseva_semantic_cache_hits counter",
        f"janseva_semantic_cache_hits {cstats['hits']}",
        f"janseva_semantic_cache_entries {cstats['entries']}",
    ])
    rm = model_router.get_metrics()
    for mname, st in rm["models"].items():
        safe_m = mname.replace('"', "")
        lines.append(f'janseva_model_success_total{{model="{safe_m}"}} {st["success_count"]}')
        lines.append(f'janseva_model_failure_total{{model="{safe_m}"}} {st["failure_count"]}')
        lines.append(f'janseva_model_avg_latency_ms{{model="{safe_m}"}} {st["avg_latency_ms"]}')
    return Response(content="\n".join(lines) + "\n", media_type="text/plain; version=0.0.4")


# Primary /api routes
app.include_router(auth_router)
app.include_router(schemes_router)
app.include_router(citizen_router)
app.include_router(phase2_router)
app.include_router(admin_router)
app.include_router(admin_phase2_router)
app.include_router(phase3_citizen_router)
app.include_router(phase3_ai_router)
app.include_router(phase3_pro_router)
app.include_router(v1_router)
app.include_router(v4_router)
app.include_router(v5_router)
app.include_router(v6_router)
app.include_router(v6_ai_router)
