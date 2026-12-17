"""One isolated stdio server, one positive call per registration and negative probes."""

import asyncio
import json
import os
import sys
from pathlib import Path

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from app.services.phase3_citizen import LIFE_EVENT_CATALOG


@pytest.mark.asyncio
async def test_stdio_operations(client):
    login = client.post("/api/auth/demo-login").json()
    email = login["user"]["email"]
    values = dict(
        slug="pm-mudra-yojana",
        scheme_slug="pm-mudra-yojana",
        scheme_slugs=["pm-mudra-yojana"],
        scheme_id=1,
        scheme_ids=[1, 2],
        user_email=email,
        query="MUDRA",
        profile={"age": 32, "state": "Maharashtra"},
        text="Pay advance fee 1234-5678-9012",
        crop_name="Rice",
        area_acres=2,
        expected_yield_quintals=15,
        raw_text="2026-01-01 CR Sales 1000",
        calc_kind="FD",
        months=12,
        annual_rate_percent=7,
        annual_gross_income_inr=900000,
        amount_inr=1000,
        outstanding_inr=12000,
        monthly_emi_inr=1500,
        principal_inr=50000,
        annual_interest_rate_percent=8,
        tenure_months=12,
        monthly_revenue_inr=50000,
        selling_price_per_unit_inr=20,
        variable_cost_per_unit_inr=10,
        expected_monthly_units=200,
        expression="=SUM(A1:B1)",
        grid=[[2, 3]],
        payload="https://www.myscheme.gov.in",
        claim_text="Guaranteed approval",
        question="How many schemes?",
        job_type="VERIFY_CATALOG_INTEGRITY",
        expenses=[{"amount_inr": 1000}],
        completed_keys=[],
        initial_capital_inr=50000,
        full_name="Test Citizen",
        location="Pune",
        education="Graduate",
        skills=["Analysis"],
        experience_summary="Graduate",
        target_role="Analyst",
        authority_name="Test Department",
        subject="Service records",
        applicant_name="Test Citizen",
        applicant_address="Pune",
        queries=["How many applications?"],
        text_a="One",
        text_b="Two",
        val="=2+2",
        event_key=LIFE_EVENT_CATALOG[0]["key"],
    )
    expected = {
        "compute_gst_invoice": "1180",
        "compare_income_tax_regimes": "new_regime",
        "validate_factual_claim": "CONTRADICTED",
        "get_user_erp_summary": "inventory_valuation_inr",
        "get_user_job_status": "COMPLETED",
        "enqueue_user_job": "COMPLETED",
        "evaluate_safe_spreadsheet_formula": "5.0",
        "get_scheme_details": "mudra",
        "list_states_directory": "Maharashtra",
        "list_specialized_agents": "Supervisor",
        "build_resume_and_cover_letter": "Analyst",
        "build_rti_draft": "Service records",
    }
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.tools.mcp_stdio_server"],
        cwd=str(Path(__file__).resolve().parents[1]),
        env={
            **os.environ,
            "JANSEVA_MCP_TOKEN": login["access_token"],
            "OLLAMA_ENABLED": "false",
        },
    )
    failures = []
    async with (
        stdio_client(params) as (read, write),
        ClientSession(read, write) as session,
    ):
        await session.initialize()
        tools = (await session.list_tools()).tools
        assert len({tool.name for tool in tools}) >= 51
        for tool in sorted(tools, key=lambda item: item.name == "get_user_job_status"):
            name = tool.name
            required = tool.input_schema.get("required", [])
            args = {
                k: values.get(k, 1000 if k.endswith("_inr") else None) for k in required
            }
            result = await asyncio.wait_for(session.call_tool(name, args), timeout=15)
            body = result.structured_content
            raw = (
                json.dumps(body)
                if body is not None
                else "".join(c.text for c in result.content)
            )
            if (
                result.is_error
                or not raw
                or '"error":' in raw
                or expected.get(name, "").lower() not in raw.lower()
            ):
                failures.append((name, raw[:120]))
            elif name == "enqueue_user_job":
                values["job_uuid"] = json.loads(raw)["job_uuid"]
            if required:
                invalid = await asyncio.wait_for(
                    session.call_tool(name, {}), timeout=10
                )
                if not invalid.is_error:
                    failures.append((name, "missing arguments accepted"))
            if "user_email" in args:
                denied = await asyncio.wait_for(
                    session.call_tool(
                        name, {**args, "user_email": "admin@janseva.example.org"}
                    ),
                    timeout=10,
                )
                if not denied.is_error:
                    failures.append((name, "cross-account request accepted"))
            print("exercised", name)
        for name, invalid_args in [
            ("compute_gst_invoice", {"amount_inr": -1}),
            (
                "estimate_deposit_maturity",
                {
                    "calc_kind": "FD",
                    "principal_or_monthly_inr": 2000,
                    "annual_rate_percent": 5,
                    "months": 0,
                },
            ),
            (
                "compute_loan_emi",
                {
                    "principal_inr": 10000,
                    "annual_interest_rate_percent": 8,
                    "tenure_months": 0,
                },
            ),
            ("enqueue_user_job", {"user_email": email, "job_type": "EVAL_250_BATCH"}),
        ]:
            result = await asyncio.wait_for(
                session.call_tool(name, invalid_args), timeout=10
            )
            if not result.is_error:
                failures.append((name, "accepted invalid or privileged operation"))
    assert not failures, failures
