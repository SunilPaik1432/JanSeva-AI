"""RC2 browser acceptance covering memory, RTL, workflow builder, OCR mapping, versioning, insights and contextual chat."""
import json
import os
import uuid
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:3060"
EVIDENCE_DIR = Path(__file__).resolve().parents[2] / "evidence"
if os.environ.get("JANSEVA_AUDIT_DIR"):
    EVIDENCE_DIR = EVIDENCE_DIR / os.environ["JANSEVA_AUDIT_DIR"]
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)


def drag_widget(page, from_widget, to_widget):
    page.evaluate(
        """([fromWd, toWd]) => {
          const list = document.querySelector('[data-testid="widget-order-list"]');
          const from = list.querySelector(`[data-widget-order-item="${fromWd}"]`);
          const to = list.querySelector(`[data-widget-order-item="${toWd}"]`);
          const dt = new DataTransfer();
          from.dispatchEvent(new DragEvent('dragstart', {bubbles: true, cancelable: true, dataTransfer: dt}));
          to.dispatchEvent(new DragEvent('dragover', {bubbles: true, cancelable: true, dataTransfer: dt}));
          to.dispatchEvent(new DragEvent('drop', {bubbles: true, cancelable: true, dataTransfer: dt}));
          from.dispatchEvent(new DragEvent('dragend', {bubbles: true, cancelable: true, dataTransfer: dt}));
        }""",
        [from_widget, to_widget],
    )


def check_copilot(page):
    # 7. Contextual Copilot from AppShell passes page_context into streaming request.
    page.goto("/dashboard", wait_until="networkidle")
    page.get_by_role("link", name="Ask Copilot about this page").click()
    page.wait_for_url("**/chat**")
    expect(page.get_by_test_id("contextual-page-indicator")).to_contain_text("Page context: dashboard")
    request_bodies = []

    def on_request(req):
        if req.url.endswith("/api/chat/stream") and req.method == "POST":
            request_bodies.append(req.post_data or "")

    page.on("request", on_request)
    send_btn = page.get_by_role("button", name="Send")
    expect(send_btn).to_be_visible()
    expect(page.get_by_test_id("model-used")).to_have_count(0)
    send_btn.click()
    expect(page.get_by_test_id("contextual-page-indicator")).to_be_visible()
    page.wait_for_selector('[data-testid="model-used"]', timeout=90000)
    expect(page.get_by_test_id("model-used")).not_to_contain_text("seeded_example")
    assert request_bodies, "expected /api/chat/stream POST"
    payload = json.loads(request_bodies[-1])
    assert payload.get("page_context") == "dashboard", payload
    assert payload.get("include_profile_context") is False
    print("New reply:", page.get_by_test_id("model-used").inner_text())
    page.screenshot(path=str(EVIDENCE_DIR / "v6-rc2-contextual-chat.png"), full_page=True)

def check_workflow(page, wf_name):
    page.goto("/ai-studio", wait_until="networkidle")
    page.get_by_role("button", name="Workflow Builder").click()
    expect(page.get_by_test_id("visual-workflow-builder")).to_be_visible()
    # drag first node and observe coordinates change
    node = page.get_by_test_id("workflow-node-n1")
    x_before = int(node.get_attribute("data-node-x") or "0")
    y_before = int(node.get_attribute("data-node-y") or "0")
    handle = page.get_by_label("Drag node n1")
    box = handle.bounding_box()
    assert box
    page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    page.mouse.down()
    page.mouse.move(box["x"] + box["width"] / 2 + 60, box["y"] + box["height"] / 2 + 25, steps=6)
    page.mouse.up()
    x_after = int(node.get_attribute("data-node-x") or "0")
    y_after = int(node.get_attribute("data-node-y") or "0")
    assert (x_after, y_after) != (x_before, y_before), (x_before, y_before, x_after, y_after)

    # add approval gate and connect n3 -> n4
    page.get_by_role("button", name="Approval gate").click()
    expect(page.get_by_test_id("workflow-node-n4")).to_be_visible()
    page.get_by_label("Connect from node").select_option("n3")
    page.get_by_label("Connect to node").select_option("n4")
    page.get_by_role("button", name="Connect nodes").click()
    page.get_by_role("button", name="Validate DAG").click()
    expect(page.get_by_test_id("workflow-validation")).to_contain_text("n1")
    expect(page.get_by_test_id("workflow-validation")).to_contain_text("n4")

    page.get_by_label("Workflow name").fill(wf_name)
    page.get_by_label("Workflow description").fill("RC2 browser verified visual workflow")
    with page.expect_response(
        lambda r: r.url.endswith("/api/v6/workflows") and r.request.method == "POST"
    ) as wf_created:
        page.get_by_role("button", name="Save workflow").click()
    assert wf_created.value.ok, wf_created.value.text()
    wf_id = wf_created.value.json()["id"]
    with page.expect_response(
        lambda r: r.url.endswith(f"/api/v6/workflows/{wf_id}/run") and r.request.method == "POST"
    ) as wf_run:
        page.get_by_role("button", name="Execute workflow").click()
    assert wf_run.value.ok, wf_run.value.text()
    expect(page.get_by_test_id("workflow-run-result")).to_contain_text("AWAITING_APPROVAL")

    # run history + replay
    replay_btn = page.get_by_role("button", name="Replay run").first
    expect(replay_btn).to_be_visible()
    with page.expect_response(
        lambda r: "/api/v6/workflow-runs/" in r.url and r.url.endswith("/replay") and r.request.method == "POST"
    ) as replay_resp:
        replay_btn.click()
    assert replay_resp.value.ok, replay_resp.value.text()
    expect(page.get_by_test_id("workflow-run-result")).to_contain_text("replay")

    page.get_by_role("button", name="Cancel run").first.click()
    result = page.get_by_test_id("workflow-run-result")
    expect(result).to_contain_text("CANCELLED")
    page.get_by_role("button", name="Human Approvals").click()
    with page.expect_response(lambda r: r.url.endswith("/decide")) as decision:
        page.get_by_role("button", name="Approve", exact=True).first.click()
    assert decision.value.ok
    page.get_by_role("button", name="Workflow Builder").click()
    page.get_by_role("button", name="Resume after decision").first.click()
    expect(result).to_contain_text("COMPLETED")
    print("PASS approval continuation and replay cancellation")

    # reload and verify saved workflow coordinates persisted
    page.reload(wait_until="networkidle")
    page.get_by_role("button", name="Workflow Builder").click()
    saved_row = page.locator("div").filter(has_text=wf_name).filter(
        has=page.get_by_role("button", name="Open")
    ).last
    expect(saved_row).to_be_visible()
    saved_row.get_by_role("button", name="Open").click()
    expect(page.get_by_test_id("workflow-node-n1")).to_have_attribute("data-node-x", str(x_after))
    page.screenshot(path=str(EVIDENCE_DIR / "v6-rc2-workflow-builder.png"), full_page=True)

def run():
    suffix = uuid.uuid4().hex[:6]
    mem_key = f"qa_style_{suffix}"
    wf_name = f"QA Workflow {suffix}"
    doc_title = f"QA Versioned Doc {suffix}"

    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(base_url=BASE, viewport={"width": 1366, "height": 900}, accept_downloads=True)
        if os.getenv("JANSEVA_ISOLATED_QA") == "1":
            context.route("**://*:8060/**", lambda route: route.continue_(
                url=route.request.url.replace(":8060/", ":18060/", 1)))
        page = context.new_page()
        page.goto("/", wait_until="networkidle")
        page.get_by_role("button", name="Try Demo Citizen").first.click()
        page.wait_for_url("**/dashboard")
        page.wait_for_selector("text=Workspace profiles & layout")

        if os.getenv("JANSEVA_FINAL_CHECKS") == "1":
            with page.expect_response(lambda r: "/dashboard/profiles/" in r.url and r.request.method == "PUT") as density:
                page.get_by_test_id("toggle-density").click()
            assert density.value.ok
            page.reload(wait_until="networkidle")
            expect(page.get_by_test_id("dashboard-widgets")).to_have_attribute("data-density", "compact")
            print("PASS density reload")
            page.goto("/business", wait_until="networkidle")
            page.get_by_role("button", name="Business Insights & Forecast").click()
            page.get_by_text("Bank reconciliation and cash scenarios", exact=True).click()
            for name, value in {"start":"2026-01-01","end":"2026-01-31","opening":"10","statement":"2026-01-02,52.25"}.items():
                page.locator(f'[name="{name}"]').fill(value)
            page.get_by_role("button", name="Compare statement").click()
            expect(page.get_by_text("Bank closing", exact=False)).to_contain_text("62.25")
            print("PASS banking interface")
            check_workflow(page, wf_name)

        if os.getenv("JANSEVA_COPILOT_ONLY") == "1":
            check_copilot(page)
            browser.close()
            return

        # 1. Dashboard drag ordering persists and smart alerts render.
        expect(page.get_by_test_id("smart-alerts")).to_be_visible()
        order_before = page.locator("[data-widget-order-item]").evaluate_all(
            "els => els.map(e => e.getAttribute('data-widget-order-item'))"
        )
        assert order_before[0] == "metrics", order_before
        with page.expect_response(
            lambda r: "/api/v6/dashboard/profiles/" in r.url and r.request.method == "PUT"
        ) as order_resp:
            drag_widget(page, "metrics", "activity")
        assert order_resp.value.ok, order_resp.value.text()
        page.wait_for_timeout(500)
        rendered = page.locator('[data-testid="dashboard-widgets"] > [data-widget-id]').evaluate_all(
            "els => els.map(e => e.getAttribute('data-widget-id'))"
        )
        assert rendered[0] != "metrics", rendered
        page.reload(wait_until="networkidle")
        page.wait_for_selector("text=Workspace profiles & layout")
        order_after = page.locator("[data-widget-order-item]").evaluate_all(
            "els => els.map(e => e.getAttribute('data-widget-order-item'))"
        )
        assert order_after.index("metrics") > 0, order_after
        # restore default ordering
        first_widget = order_after[0]
        with page.expect_response(
            lambda r: "/api/v6/dashboard/profiles/" in r.url and r.request.method == "PUT"
        ) as restore_resp:
            drag_widget(page, "metrics", first_widget)
        assert restore_resp.value.ok
        page.wait_for_timeout(400)
        page.screenshot(path=str(EVIDENCE_DIR / "v6-dashboard-customizer.png"), full_page=True)

        # 2. Settings: 23-language selector with RTL + AI memory CRUD/export.
        page.goto("/settings", wait_until="networkidle")
        expect(page.get_by_role("heading", name="AI Memory & Personalization")).to_be_visible()
        lang_select = page.get_by_label("Language", exact=True)
        assert lang_select.locator("option").count() == 23
        lang_select.select_option("ur")
        expect(page.locator("html")).to_have_attribute("dir", "rtl")
        expect(page.get_by_test_id("language-direction")).to_contain_text("RTL")
        lang_select.select_option("en")
        expect(page.locator("html")).to_have_attribute("dir", "ltr")

        page.get_by_label("Memory key", exact=True).fill(mem_key)
        page.get_by_label("Memory content", exact=True).fill("Prefer concise scheme answers with official links")
        with page.expect_response(
            lambda r: r.url.endswith("/api/v6/memory") and r.request.method == "POST"
        ) as mem_create:
            page.get_by_role("button", name="Add memory").click()
        assert mem_create.value.ok, mem_create.value.text()
        row = page.locator("li").filter(has_text=mem_key)
        expect(row).to_be_visible()
        # edit
        page.get_by_role("button", name=f"Edit memory {mem_key}").click()
        edit_input = page.get_by_label(f"Edit content for {mem_key}")
        edit_input.fill("Prefer concise answers and include the official portal link")
        page.get_by_role("button", name="Save memory").click()
        expect(row).to_contain_text("official portal link")
        # toggle
        toggle = page.get_by_label(f"Enable memory {mem_key}")
        toggle.click()
        expect(toggle).not_to_be_checked()
        toggle.click()
        expect(toggle).to_be_checked()
        # export
        with page.expect_download() as dl:
            page.get_by_role("button", name="Export AI memory").click()
        exported = json.loads(Path(dl.value.path()).read_text(encoding="utf-8"))
        assert any(m["key"] == mem_key for m in exported.get("memories", [])), exported.keys()
        page.screenshot(path=str(EVIDENCE_DIR / "v6-rc2-settings-memory.png"), full_page=True)
        # delete
        page.get_by_role("button", name=f"Delete memory {mem_key}").click()
        expect(page.locator("li").filter(has_text=mem_key)).to_have_count(0)

        # 3. AI Studio visual workflow builder.
        check_workflow(page, wf_name)

        # 4. Documents OCR evidence + editable field mapping.
        page.goto("/documents", wait_until="networkidle")
        doc_filename = f"qa_ocr_{suffix}.txt"
        synthetic_text = (
            "SYNTHETIC QA DOCUMENT - DO NOT USE REAL AADHAAR/PAN\n"
            "Applicant: QA Synthetic User\n"
            "Scheme Reference: PMEGP / Udyam Demo\n"
            "Domicile: Pune, Maharashtra\n"
        )
        with page.expect_response(
            lambda r: r.url.endswith("/api/documents/upload") and r.request.method == "POST"
        ) as upload_resp:
            page.locator('input[type="file"]').set_input_files(
                {"name": doc_filename, "mimeType": "text/plain", "buffer": synthetic_text.encode("utf-8")}
            )
        assert upload_resp.value.ok, upload_resp.value.text()
        doc_card = page.locator("div.rounded-lg.border").filter(
            has_text=doc_filename
        ).filter(has=page.get_by_role("button", name="Delete")).last
        expect(doc_card).to_be_visible()
        doc_card.get_by_role("button", name=f"OCR evidence and field mapping for {doc_filename}").click()
        panel = doc_card.get_by_test_id("ocr-evidence-panel")
        expect(panel).to_be_visible()
        expect(panel).to_contain_text("Text SHA-256")
        expect(panel).to_contain_text("Extraction method")
        before_rows = panel.locator('input[aria-label^="Field key "]').count()
        panel.get_by_role("button", name="Add field").click()
        assert panel.locator('input[aria-label^="Field key "]').count() == before_rows + 1
        row_no = before_rows + 1
        panel.get_by_label(f"Field key {row_no}").fill("expiry_date")
        panel.get_by_label(f"Field value {row_no}").fill("2026-12-31")
        panel.get_by_label("Mapping notes").fill("QA verified from synthetic OCR excerpt")
        with page.expect_response(
            lambda r: "/api/v6/documents/" in r.url and r.url.endswith("/fields") and r.request.method == "PUT"
        ) as fields_resp:
            panel.get_by_role("button", name="Save field mapping").click()
        assert fields_resp.value.ok, fields_resp.value.text()
        expect(panel).to_contain_text("Field mapping saved")
        expect(panel.get_by_label(f"Field key {row_no}")).to_have_value("expiry_date")
        expect(panel.get_by_label(f"Field value {row_no}")).to_have_value("2026-12-31")
        page.screenshot(path=str(EVIDENCE_DIR / "v6-rc2-ocr-mapping.png"), full_page=True)
        # cleanup uploaded sample
        with page.expect_response(
            lambda r: "/api/documents/" in r.url and r.request.method == "DELETE"
        ) as del_resp:
            doc_card.get_by_role("button", name="Delete").click()
        assert del_resp.value.ok

        # 5. Office version history compare + restore.
        page.goto("/office", wait_until="networkidle")
        page.get_by_role("button", name="New document").click()
        page.get_by_label("Document title").fill(doc_title)
        page.get_by_label("Document text").fill(f"Initial content {suffix}")
        with page.expect_response(
            lambda r: r.url.endswith("/api/v5/workspace-docs") and r.request.method == "POST"
        ) as ws_create:
            page.get_by_role("button", name="Save", exact=True).click()
        assert ws_create.value.ok, ws_create.value.text()
        page.get_by_label("Document text").fill(f"Updated content {suffix}")
        with page.expect_response(
            lambda r: "/api/v5/workspace-docs/" in r.url and r.request.method == "PUT"
        ) as ws_update:
            page.get_by_role("button", name="Save", exact=True).click()
        assert ws_update.value.ok, ws_update.value.text()
        with page.expect_response(
            lambda r: "/api/v6/documents/workspace/" in r.url and r.url.endswith("/versions")
        ) as versions_resp:
            page.get_by_role("button", name="Version history").click()
        assert versions_resp.value.ok, versions_resp.value.text()
        panel_v = page.get_by_test_id("version-history-panel")
        expect(panel_v).to_be_visible()
        expect(panel_v).to_contain_text("Saved versions")
        expect(panel_v).to_contain_text("SHA-256")
        with page.expect_response(
            lambda r: "/versions/compare" in r.url
        ) as compare_resp:
            panel_v.get_by_role("button", name="Compare versions").click()
        assert compare_resp.value.ok, compare_resp.value.text()
        expect(panel_v.get_by_test_id("version-diff-result")).to_contain_text("Changes detected")
        diff = json.loads(compare_resp.value.text())
        assert diff["changed"] is True, diff
        with page.expect_response(
            lambda r: r.url.endswith("/restore") and r.request.method == "POST"
        ) as restore_ws:
            panel_v.get_by_role("button", name="Restore version 1").click()
        assert restore_ws.value.ok, restore_ws.value.text()
        expect(panel_v.get_by_role("status")).to_contain_text("Restored version 1")
        page.screenshot(path=str(EVIDENCE_DIR / "v6-rc2-office-versions.png"), full_page=True)

        # 6. Business insights from real records.
        page.goto("/business", wait_until="networkidle")
        page.get_by_role("button", name="Business Insights & Forecast").click()
        panel_b = page.get_by_test_id("business-insights-panel")
        expect(panel_b).to_be_visible()
        with page.expect_response(lambda r: "/api/v6/business/insights" in r.url) as insights_resp:
            panel_b.get_by_role("button", name="Refresh insights").click()
        assert insights_resp.value.ok, insights_resp.value.text()
        expect(panel_b.get_by_test_id("business-health-label")).to_be_visible()
        expect(panel_b).to_contain_text("Record counts (real sources)")
        expect(panel_b).to_contain_text("Forecast basis:")
        expect(panel_b).to_contain_text("Data sources:")
        assert panel_b.get_by_role("alert").count() == 0
        page.screenshot(path=str(EVIDENCE_DIR / "v6-rc2-business-insights.png"), full_page=True)

        check_copilot(page)

        # responsive overflow checks on key RC2 pages
        for path in ["/settings", "/ai-studio", "/documents", "/office", "/business", "/chat"]:
            page.goto(path, wait_until="networkidle")
            page.wait_for_timeout(300)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), path

        browser.close()
    print(
        "PASS RC2 dashboard drag-order, smart alerts, AI memory, 23-locale RTL, workflow builder/replay, "
        "OCR field mapping, version compare/restore, business insights, contextual Copilot"
    )


if __name__ == "__main__":
    run()
