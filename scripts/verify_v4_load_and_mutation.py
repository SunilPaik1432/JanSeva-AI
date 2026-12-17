"""Phase 4 Bounded Load/Concurrency Probe & Isolated Targeted Mutation Test."""
import concurrent.futures
import json
import os
import shutil
import statistics
import subprocess
import tempfile
import time
from pathlib import Path
import httpx

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://127.0.0.1:8060"
PY_EXE = str(ROOT / "backend" / ".venv" / "Scripts" / "python.exe")


def run_bounded_concurrency() -> dict:
    latencies = []
    errors = 0

    def hit_search(i: int) -> int:
        t0 = time.perf_counter()
        with httpx.Client(base_url=BASE, timeout=10.0) as c:
            r = c.get("/api/schemes/search", params={"q": "MUDRA" if i % 2 == 0 else "KISAN"})
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
        return int((time.perf_counter() - t0) * 1000)

    # Laptop-safe concurrency: 4 workers, 24 requests total
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(hit_search, i) for i in range(24)]
        for f in futs:
            try:
                latencies.append(f.result())
            except Exception:
                errors += 1

    lat_sorted = sorted(latencies)
    p95 = lat_sorted[int(len(lat_sorted) * 0.95) - 1] if lat_sorted else 0
    return {
        "requests": 24,
        "concurrency": 4,
        "errors": errors,
        "median_ms": int(statistics.median(latencies)) if latencies else 0,
        "p95_ms": p95,
        "max_ms": max(latencies) if latencies else 0,
    }


def run_isolated_mutation_check() -> dict:
    """Copy backend/app + backend/tests to temp dir and inject targeted operator mutations safely."""
    mutations = [
        ("eligibility_greater_than_swap", "app/services/eligibility.py", 'if op == "greater_than_or_equal":\n            return "MATCHED" if float(val) >= float(expected) else "UNMATCHED"', 'if op == "greater_than_or_equal":\n            return "MATCHED" if float(val) < float(expected) else "UNMATCHED"'),
        ("emi_formula_corrupt", "app/services/business_suite.py", "factor = (1 + r) ** tenure_months", "factor = (1 + r) ** max(1, tenure_months - 1)"),
        ("fraud_otp_disabled", "app/services/fraud.py", r'r"(\botp\b|one[- ]time\s+password|mpin|upi\s+pin|cvv|atm\s+pin|share\s+password)"', r'r"__disabled_otp_pattern__"'),
    ]
    attempted = 0
    detected = 0
    details = []

    with tempfile.TemporaryDirectory(prefix="janseva_mut_") as tmp:
        work = Path(tmp) / "backend"
        shutil.copytree(ROOT / "backend" / "app", work / "app")
        shutil.copytree(ROOT / "backend" / "tests", work / "tests")
        shutil.copy2(ROOT / "backend" / "pytest.ini", work / "pytest.ini")
        shutil.copy2(ROOT / "backend" / "alembic.ini", work / "alembic.ini")
        shutil.copytree(ROOT / "backend" / "alembic", work / "alembic")

        for name, rel_path, target, replacement in mutations:
            fpath = work / rel_path
            orig_txt = fpath.read_text(encoding="utf-8")
            if target not in orig_txt:
                details.append({"mutation": name, "status": "SKIPPED_PATTERN_NOT_FOUND"})
                continue
            attempted += 1
            fpath.write_text(orig_txt.replace(target, replacement, 1), encoding="utf-8")
            env = dict(os.environ, PYTHONPATH=str(work))
            proc = subprocess.run(
                [PY_EXE, "-m", "pytest", "tests/test_janseva.py", "tests/test_v4.py", "-q", "-x"],
                cwd=str(work),
                env=env,
                capture_output=True,
                text=True,
                timeout=45,
            )
            killed = proc.returncode != 0
            if killed:
                detected += 1
            details.append({"mutation": name, "killed": killed, "exit_code": proc.returncode})
            fpath.write_text(orig_txt, encoding="utf-8")

    return {"attempted": attempted, "detected_killed": detected, "details": details}


def main():
    load_res = run_bounded_concurrency()
    mut_res = run_isolated_mutation_check()
    cli_res = subprocess.run(
        [PY_EXE, str(ROOT / "sdk" / "cli" / "janseva_cli.py"), "emi", "--principal", "100000", "--rate", "12", "--months", "12"],
        capture_output=True,
        text=True,
        timeout=15,
    )
    print(json.dumps({
        "bounded_load_test": load_res,
        "targeted_mutation_test": mut_res,
        "cli_emi_exit": cli_res.returncode,
        "cli_ok": "estimated_monthly_emi_inr" in (cli_res.stdout or ""),
    }, indent=2))


if __name__ == "__main__":
    main()
