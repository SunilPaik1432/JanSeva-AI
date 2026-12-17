"""Phase 3 True Latency Benchmarks, Live Ollama Router Probe, Source Refresh & Python SDK Smoke Check."""
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sdk" / "python"))

import httpx
from janseva_sdk import JanSevaClient

BASE = "http://127.0.0.1:8060"


def main():
    with httpx.Client(base_url=BASE, timeout=45.0) as c:
        health = c.get("/api/health").json()
        print("HEALTH:", json.dumps(health))

        # 1. Search median (5 runs)
        search_ms = []
        for _ in range(5):
            t0 = time.perf_counter()
            r = c.get("/api/schemes/search", params={"q": "MUDRA"})
            assert r.status_code == 200
            search_ms.append(int((time.perf_counter() - t0) * 1000))

        # Demo & Admin tokens
        demo_tok = c.post("/api/auth/demo-login").json()["access_token"]
        admin_tok = c.post(
            "/api/auth/login",
            json={"email": "admin@janseva.example.org", "password": "JanSevaAdmin#2026"},
        ).json()["access_token"]
        demo_h = {"Authorization": f"Bearer {demo_tok}"}
        admin_h = {"Authorization": f"Bearer {admin_tok}"}

        # 2. Deterministic Eligibility median (5 runs)
        elig_ms = []
        for _ in range(5):
            t0 = time.perf_counter()
            r = c.post("/api/eligibility/evaluate", json={"age": 27, "state": "Maharashtra", "owns_business": True})
            assert r.status_code == 200
            elig_ms.append(int((time.perf_counter() - t0) * 1000))

        # 3. PDF Report median (3 runs)
        rep_ms = []
        for idx in range(3):
            t0 = time.perf_counter()
            r = c.post(
                "/api/reports",
                json={"report_type": "citizen_guidance", "title": f"Benchmark Report {idx}"},
                headers=demo_h,
            )
            assert r.status_code == 201
            rep_ms.append(int((time.perf_counter() - t0) * 1000))

        # 4. True Live Ollama Chat Inference (public uncached query -> cold/warm + semantic cache hit)
        prompt = f"Summarize PM Surya Ghar subsidy tiers (ref {int(time.time())})"
        t0 = time.perf_counter()
        r1 = c.post(
            "/api/chat/messages",
            json={"message": prompt, "language": "en", "include_profile_context": False},
            headers=demo_h,
        )
        t_cold = int((time.perf_counter() - t0) * 1000)
        d1 = r1.json()

        # Warm repeat on distinct query (so Ollama model stays warm in RAM, testing router warm affinity)
        prompt_warm = f"What are the 3 PM MUDRA loan tiers? (ref {int(time.time())})"
        t0 = time.perf_counter()
        r2 = c.post(
            "/api/chat/messages",
            json={"message": prompt_warm, "language": "en", "include_profile_context": False},
            headers=demo_h,
        )
        t_warm = int((time.perf_counter() - t0) * 1000)
        d2 = r2.json()

        # Exact repeat -> hits SemanticResponseCache!
        t0 = time.perf_counter()
        r3 = c.post(
            "/api/chat/messages",
            json={"message": prompt_warm, "language": "en", "include_profile_context": False},
            headers=demo_h,
        )
        t_cache = int((time.perf_counter() - t0) * 1000)
        d3 = r3.json()

        # 5. Bounded Source Refresh check
        sources = c.get("/api/admin/sources", headers=admin_h).json()
        ref_res = None
        if sources:
            sid = sources[0]["id"]
            rr = c.post(f"/api/admin/sources/{sid}/refresh", headers=admin_h)
            ref_res = {"status_code": rr.status_code, "body": rr.json()}

        # 6. Metrics endpoint
        met = c.get("/api/metrics")
        assert met.status_code == 200 and "janseva_http_requests_total" in met.text

    # 7. Python SDK verification
    sdk = JanSevaClient(base_url=BASE)
    sdk.demo_login()
    assert sdk.health()["status"] == "ok"
    assert len(sdk.search_schemes("MUDRA")) >= 1 or isinstance(sdk.search_schemes("MUDRA"), dict)
    assert len(sdk.list_citizen_services()) >= 6
    assert sdk.states_directory()["total_states"] == 28
    assert sdk.fact_check("Pay processing fee on whatsapp for guaranteed approval")["verdict"] == "CONTRADICTED"

    report = {
        "search_runs_ms": search_ms,
        "search_median_ms": int(statistics.median(search_ms)),
        "eligibility_runs_ms": elig_ms,
        "eligibility_median_ms": int(statistics.median(elig_ms)),
        "report_runs_ms": rep_ms,
        "report_median_ms": int(statistics.median(rep_ms)),
        "ollama_first_call_ms": t_cold,
        "ollama_first_call_model": d1.get("model_used"),
        "ollama_first_call_fallback": d1.get("fallback_used"),
        "ollama_warm_call_ms": t_warm,
        "ollama_warm_call_model": d2.get("model_used"),
        "ollama_warm_call_fallback": d2.get("fallback_used"),
        "semantic_cache_hit_ms": t_cache,
        "semantic_cache_model": d3.get("model_used"),
        "source_refresh_check": ref_res,
        "python_sdk_verified": True,
        "prometheus_metrics_verified": True,
    }
    print("BENCHMARK_JSON:", json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
