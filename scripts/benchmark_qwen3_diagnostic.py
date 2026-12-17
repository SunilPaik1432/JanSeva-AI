"""Gate 2 Sequential Model Diagnostic: Compare qwen2.5:3b vs qwen3:4b (cold, warm, timeout/fallback, RAM)."""
import json
import time
import httpx
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.services.model_router import MultiModelRouter

OLLAMA = "http://127.0.0.1:11434"


def probe_model(client: httpx.Client, model: str, prompt: str, timeout_s: float) -> dict:
    t0 = time.perf_counter()
    try:
        r = client.post(
            f"{OLLAMA}/api/chat",
            json={
                "model": model,
                "stream": False,
                "keep_alive": "2m",
                "options": {"temperature": 0.1, "num_predict": 140, "num_ctx": 2048},
                "messages": [
                    {"role": "system", "content": "Be concise (<= 60 words). Do not fabricate official scheme figures."},
                    {"role": "user", "content": prompt},
                ],
            },
            timeout=timeout_s,
        )
        ms = int((time.perf_counter() - t0) * 1000)
        if r.status_code != 200:
            return {"model": model, "ok": False, "status": r.status_code, "ms": ms}
        d = r.json()
        return {
            "model": model,
            "ok": True,
            "ms": ms,
            "eval_count": d.get("eval_count"),
            "load_duration_ms": int((d.get("load_duration") or 0) / 1e6),
            "sample": (d.get("message") or {}).get("content", "")[:120],
        }
    except Exception as exc:
        ms = int((time.perf_counter() - t0) * 1000)
        return {"model": model, "ok": False, "ms": ms, "error": str(exc)[:150]}


def unload_model(client: httpx.Client, model: str):
    try:
        client.post(f"{OLLAMA}/api/chat", json={"model": model, "keep_alive": 0, "messages": []}, timeout=5.0)
    except Exception:
        pass


def main():
    out = {}
    with httpx.Client() as c:
        # Step 1: Cold & Warm qwen2.5:3b
        unload_model(c, "qwen2.5:3b")
        unload_model(c, "qwen3:4b")
        out["qwen2_5_cold"] = probe_model(c, "qwen2.5:3b", "List 3 PM MUDRA categories cleanly.", 30.0)
        out["qwen2_5_warm"] = probe_model(c, "qwen2.5:3b", "Summarize PM SVANidhi collateral benefit in 1 line.", 25.0)

        # Step 2: Model switch from warm qwen2.5:3b to qwen3:4b (reproduces switch + thinking overhead)
        out["qwen3_switch_cold"] = probe_model(c, "qwen3:4b", "List 3 PM MUDRA categories cleanly.", 45.0)
        out["qwen3_warm"] = probe_model(c, "qwen3:4b", "Summarize PM SVANidhi collateral benefit in 1 line.", 45.0)
        unload_model(c, "qwen3:4b")

    # Step 3: Circuit Breaker state check under simulated failures
    router = MultiModelRouter()
    router.record_failure("qwen3:4b", 45000)
    router.record_failure("qwen3:4b", 45000)
    out["circuit_breaker_tripped_qwen3"] = not router.is_circuit_available("qwen3:4b")
    out["fallback_choice"] = router.select_model("financial_guidance")["model"]

    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
