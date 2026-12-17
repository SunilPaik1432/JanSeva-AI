"""Focused v6 browser acceptance: profiles, layout persistence, favorites, reminders, contextual Copilot."""
import os
import uuid
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:3060"
EVIDENCE_DIR = Path(__file__).resolve().parents[2] / "evidence"
if os.environ.get("JANSEVA_AUDIT_DIR"):
    EVIDENCE_DIR = EVIDENCE_DIR / os.environ["JANSEVA_AUDIT_DIR"]
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)


def run():
    suffix = uuid.uuid4().hex[:6]
    profile_name = f"QA Student {suffix}"
    fav_label = f"QA Favorite {suffix}"
    rem_title = f"QA Reminder {suffix}"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(base_url=BASE, viewport={"width": 1366, "height": 900})
        page.goto("/", wait_until="networkidle")
        page.get_by_role("button", name="Try Demo Citizen").first.click()
        page.wait_for_url("**/dashboard")
        page.wait_for_selector("text=Workspace profiles & layout")
        expect(page.get_by_role("link", name="Ask Copilot about this page")).to_be_visible()

        # Create and activate a dashboard profile.
        page.get_by_label("Profile name", exact=True).fill(profile_name)
        page.get_by_label("Role preset", exact=True).select_option("student")
        with page.expect_response(
            lambda r: r.url.endswith("/api/v6/dashboard/profiles") and r.request.method == "POST"
        ) as created:
            page.get_by_role("button", name="Create profile").click()
        assert created.value.ok, created.value.text()
        expect(page.get_by_role("status").filter(has_text=profile_name)).to_be_visible()
        expect(page.locator("#active-dashboard-profile")).to_contain_text(profile_name)

        # Active profile persists across reload.
        page.reload(wait_until="networkidle")
        page.wait_for_selector("text=Workspace profiles & layout")
        expect(page.locator("#active-dashboard-profile")).to_contain_text(profile_name)

        # Widget visibility persists to the active profile.
        widget = page.get_by_role("checkbox", name="Show saved_schemes")
        expect(widget).to_be_checked()
        with page.expect_response(
            lambda r: "/api/v6/dashboard/profiles/" in r.url and r.request.method == "PUT"
        ) as toggled_off:
            widget.uncheck()
        assert toggled_off.value.ok
        expect(widget).not_to_be_checked()
        page.reload(wait_until="networkidle")
        page.wait_for_selector("text=Workspace profiles & layout")
        widget = page.get_by_role("checkbox", name="Show saved_schemes")
        expect(widget).not_to_be_checked()
        with page.expect_response(
            lambda r: "/api/v6/dashboard/profiles/" in r.url and r.request.method == "PUT"
        ) as toggled_on:
            widget.check()
        assert toggled_on.value.ok
        expect(widget).to_be_checked()

        # Favorite quick link add and remove.
        page.get_by_label("Favorite label", exact=True).fill(fav_label)
        page.get_by_label("Favorite path", exact=True).fill("/schemes")
        page.get_by_role("button", name="Add favorite").click()
        expect(page.get_by_role("link", name=fav_label, exact=True)).to_be_visible()
        page.get_by_role("button", name=f"Remove favorite {fav_label}").click()
        expect(page.get_by_role("link", name=fav_label, exact=True)).to_have_count(0)

        # Reminder add, complete and delete.
        page.get_by_label("Reminder title", exact=True).fill(rem_title)
        page.get_by_label("Reminder due date", exact=True).fill("2026-12-31")
        page.get_by_role("button", name="Add reminder").click()
        row = page.locator('[data-widget-id="reminders"] li').filter(has_text=rem_title)
        expect(row).to_be_visible()
        page.get_by_role("button", name=f"Complete reminder {rem_title}").click()
        expect(row).to_contain_text("Completed")
        page.get_by_role("button", name=f"Delete reminder {rem_title}").click()
        expect(row).to_have_count(0)

        # Return to the first (Personal) profile so the local workspace stays usable.
        first_value = page.locator("#active-dashboard-profile option").first.get_attribute("value")
        with page.expect_response(
            lambda r: r.url.endswith("/activate") and r.request.method == "POST"
        ) as activated:
            page.locator("#active-dashboard-profile").select_option(first_value)
        assert activated.value.ok
        expect(page.locator("#active-dashboard-profile")).to_have_value(first_value)

        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(path=str(EVIDENCE_DIR / "v6-dashboard-customizer.png"), full_page=True)
        browser.close()
    print("PASS v6 dashboard profiles, widget persistence, favorites, reminders and contextual Copilot")


if __name__ == "__main__":
    run()
