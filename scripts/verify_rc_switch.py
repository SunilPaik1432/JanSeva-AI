"""Public and authenticated navigation at eight desktop and mobile widths."""
import json
from playwright.sync_api import expect, sync_playwright
from verify_v4_1_visual_contrast import CONTRAST_JS, OUT_DIR, VIEWPORTS

base = "http://localhost:3060"
OUT_DIR.mkdir(exist_ok=True,parents=True)
checks = {}
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(base_url=base)
    page.goto("/",wait_until="networkidle")
    for width,height in VIEWPORTS:
        page.set_viewport_size({"width":width, "height":height})
        for mode in ["light","dark"]:
            if page.evaluate("document.documentElement.classList.contains('dark')") != (mode=="dark"):
                page.get_by_label("Toggle Theme").click()
            page.wait_for_timeout(250)
            header = page.locator("header").first
            switch = header.get_by_role("link",name="Dashboard",exact=True)
            expect(switch).to_be_visible()
            box = switch.bounding_box()
            brand = header.get_by_role("link",name="JanSeva AI",exact=True)
            brand_box = brand.bounding_box()
            # Dashboard switch is at the top-left, directly beside the JanSeva AI logo.
            assert box["x"] < 240 and box["y"] < 130, box
            assert abs((box["y"] + box["height"]/2) - (brand_box["y"] + brand_box["height"]/2)) <= 12, (box, brand_box)
            assert 0 <= box["x"] - (brand_box["x"]+brand_box["width"]) <= 32, (box, brand_box)
            assert switch.get_attribute("href")=="/login?next=dashboard"
            assert not page.locator("aside").count()
            clipped=header.evaluate("""h=>[...h.querySelectorAll("button,a")].filter(e=>e.clientWidth && e.scrollWidth>e.clientWidth+2).map(e=>e.innerText)""")
            assert not clipped,(width,clipped)
            result = page.evaluate(CONTRAST_JS)
            assert not result["overflow"] and not result["issues"],(width,mode,result)
            checks[f"{width}-{mode}"]=result
            if width in (360,1440):
                page.screenshot(path=OUT_DIR/f"guest-{width}-{mode}.png")
    switch.click()
    page.wait_for_url("**/login?next=dashboard")
    page.get_by_role("button",name="One-Click Synthetic Demo Citizen").click()
    page.wait_for_url("**/dashboard")
    expect(page.locator("aside").first).to_be_visible()
    sidebar_home = page.locator("aside").get_by_role("link",name="Home",exact=True)
    expect(sidebar_home).to_be_visible()
    sb = sidebar_home.bounding_box()
    assert sb["x"] < 290 and sb["y"] < 140, sb
    page.get_by_label("Toggle sidebar").click()
    expect(page.locator("aside")).to_have_count(0)
    header_home = page.locator("header").get_by_role("link",name="Home",exact=True)
    expect(header_home).to_be_visible()
    hb = header_home.bounding_box()
    assert hb["x"] < 240 and hb["y"] < 130, hb
    header_home.click()
    page.wait_for_url(base+"/")
    page.set_viewport_size({"width":360,"height":800})
    switch = page.locator("header").get_by_role("link",name="Dashboard")
    expect(switch).to_have_attribute("href","/dashboard")
    expect(switch).to_be_visible()
    switch.click()
    page.wait_for_url("**/dashboard")
    page.get_by_label("Toggle Menu").click()
    expect(page.get_by_text("Business Suite",exact=True).first).to_be_visible()
    page.goto("/developer",wait_until="networkidle")
    expect(page.get_by_text("MCP registry · 51")).to_be_visible()
    page.goto("/admin",wait_until="networkidle")
    expect(page.get_by_text("Administrator access required.")).to_be_visible()
    page.goto("/erp",wait_until="networkidle")
    page.get_by_role("button",name="Customers",exact=True).click()
    page.get_by_text("Add record",exact=True).click()
    page.get_by_label("Name",exact=True).fill("QA customer")
    page.get_by_role("button",name="Save record",exact=True).click()
    expect(page.get_by_text("QA customer",exact=True)).to_be_visible()
    page.reload(wait_until="networkidle")
    page.get_by_role("button",name="Customers",exact=True).click()
    expect(page.get_by_text("QA customer",exact=True)).to_be_visible()
    (OUT_DIR/"switch.json").write_text(json.dumps(checks,indent=2),encoding="utf8")
    print("PASS",len(checks),"guest checks, login, dashboard, collapse, home, mobile switch, developer, admin denial and ERP persistence")
    browser.close()
