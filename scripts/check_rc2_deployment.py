"""Check packaged deployment defaults and exercise the unpacked local extension."""
import json
import tempfile
from pathlib import Path
import yaml
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[1]
service = yaml.safe_load((root / "render.yaml").read_text(encoding="utf8"))["services"][0]
env = {v["key"]: v for v in service["envVars"]}
assert service["healthCheckPath"] == "/ready" and service["plan"] == "free"
assert (root / service["dockerfilePath"]).is_file()
assert env["SECRET_KEY"]["generateValue"]
assert all(env[k]["sync"] is False for k in ["DATABASE_URL", "CORS_ORIGINS"])
for k, value in {"APP_ENV":"production", "ENABLE_PUBLIC_DEMO":"false", "SESSION_COOKIE_SECURE":"true",
                 "OLLAMA_ENABLED":"false", "AI_PROVIDER":"deterministic", "STORAGE_BACKEND":"database"}.items():
    assert env[k]["value"] == value
assert json.loads((root / "frontend/vercel.json").read_text())["framework"] == "nextjs"
print("PASS deployment defaults")
ext = root / "extensions/browser-helper"
with tempfile.TemporaryDirectory() as profile, sync_playwright() as p:
    context = p.chromium.launch_persistent_context(profile, channel="chromium", headless=True,
        args=[f"--disable-extensions-except={ext}", f"--load-extension={ext}"])
    try:
        page = context.new_page()
        page.goto("chrome://extensions")
        item = page.locator("extensions-item").filter(has_text="JanSeva AI Public Guide")
        extension_id = item.get_attribute("id", timeout=8000)
        assert extension_id
        page.goto(f"chrome-extension://{extension_id}/popup.html")
        page.locator("#q").fill("MUDRA")
        page.locator("#go").click()
        expect(page.locator("#out")).to_contain_text("MUDRA", timeout=12000)
        print("PASS extension popup")
    finally:
        context.close()
