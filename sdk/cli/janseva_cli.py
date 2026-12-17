"""JanSeva AI Command Line Interface (CLI) for local or self-hosted API interaction."""
import argparse
import json
import sys
from pathlib import Path
import httpx

BASE_DEFAULT = "http://127.0.0.1:8060"


def _get(url: str, params: dict | None = None):
    with httpx.Client(timeout=15.0) as c:
        r = c.get(url, params=params)
        r.raise_for_status()
        return r.json()


def main():
    parser = argparse.ArgumentParser(prog="janseva", description="JanSeva AI Enterprise CLI (INR 0 Local Citizen Ecosystem)")
    parser.add_argument("--base-url", default=BASE_DEFAULT, help="Backend API base URL")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("health", help="Check backend, database, and Ollama health")
    sch = sub.add_parser("schemes", help="Search curated government schemes")
    sch.add_argument("query", nargs="?", default="", help="Search query")
    sub.add_parser("states", help="List All-India 28 States + 8 UTs directory summary")
    calc = sub.add_parser("emi", help="Compute deterministic EMI locally via API")
    calc.add_argument("--principal", type=float, required=True)
    calc.add_argument("--rate", type=float, required=True)
    calc.add_argument("--months", type=int, required=True)

    args = parser.parse_args()
    base = args.base_url.rstrip("/")

    try:
        if args.cmd == "health":
            print(json.dumps(_get(f"{base}/api/v1/health"), indent=2))
        elif args.cmd == "schemes":
            print(json.dumps(_get(f"{base}/api/v1/schemes", {"q": args.query}), indent=2))
        elif args.cmd == "states":
            data = _get(f"{base}/api/v1/states-directory")
            print(json.dumps({"states": data["total_states"], "uts": data["total_union_territories"], "central": data["central_catalog_count"]}, indent=2))
        elif args.cmd == "emi":
            with httpx.Client(timeout=15.0) as c:
                r = c.post(f"{base}/api/loans/emi-calculator", json={"principal_inr": args.principal, "annual_interest_rate_percent": args.rate, "tenure_months": args.months})
                r.raise_for_status()
                print(json.dumps(r.json(), indent=2))
    except Exception as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
