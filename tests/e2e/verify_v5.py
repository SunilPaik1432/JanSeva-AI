"""Smoke-test v5 against a local synthetic account. No external calls."""
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

out = Path(__file__).resolve().parents[2] / "evidence" / "v5"
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as driver:
    browser = driver.chromium.launch()
    page = browser.new_page(base_url="http://127.0.0.1:3060", viewport={"width": 390, "height": 844})
    page.goto("/", wait_until="networkidle")
    page.screenshot(path=out / "public-mobile.png")
    page.get_by_role("button", name="Try Demo Citizen").first.click()
    page.wait_for_url("**/dashboard")
    page.goto("/office", wait_until="networkidle")
    page.get_by_label("Document title").fill("Synthetic budget")
    page.get_by_label("Document format").select_option("SPREADSHEET")
    for cell, value in zip(("A1", "B1", "C1"), ("10", "20", "=SUM(A1:B1)"), strict=True):
        page.get_by_label(cell, exact=True).fill(value)
    page.get_by_role("button", name="Calculate", exact=True).click()
    expect(page.get_by_role("status").filter(has_text="30")).to_be_visible()
    page.get_by_role("button", name="Save", exact=True).click()
    expect(page.get_by_text("Saved version 1")).to_be_visible()
    with page.expect_download() as download:
        page.get_by_text("Export saved CSV").click()
    assert "30" in download.value.path().read_text(encoding="utf-8-sig")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.locator(".office section").bounding_box()["width"] <= 358
    page.screenshot(path=out / "office-mobile.png")
    page.set_viewport_size({"width": 1366, "height": 850})
    page.get_by_label("Toggle Theme").click()
    page.wait_for_timeout(350)
    page.screenshot(path=out / "office-desktop.png")
    page.get_by_role("button", name="Check a claim").click()
    page.get_by_label("Claim", exact=True).fill("Guaranteed approval")
    page.get_by_text("Find evidence").click()
    expect(page.get_by_text("CONTRADICTED", exact=False)).to_be_visible()
    page.goto("/finance-utilities", wait_until="networkidle")
    page.locator('[name="amount_inr"]').fill("1000")
    page.get_by_text("Calculate estimate", exact=True).click()
    expect(page.get_by_text("₹1,180.00", exact=True)).to_be_visible()
    page.screenshot(path=out / "gst-desktop.png")
    print("PASS mobile spreadsheet, export, claim warning and GST")
    browser.close()
