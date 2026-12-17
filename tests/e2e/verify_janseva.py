import json
import os
import time
from pathlib import Path
from urllib.request import urlopen
from playwright.sync_api import expect, sync_playwright

FRONTEND_URL = "http://127.0.0.1:3060"
BACKEND_URL = "http://127.0.0.1:8060"
EVIDENCE_DIR = Path(__file__).resolve().parents[2] / "evidence"
if os.environ.get("JANSEVA_AUDIT_DIR"):
    EVIDENCE_DIR = EVIDENCE_DIR / os.environ["JANSEVA_AUDIT_DIR"] / "e2e"
V4_EVIDENCE_DIR = EVIDENCE_DIR / "v4"
V4_EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)


def run():
    results = []
    timings = {}

    def rec(name: str, ok: bool, detail: str = ""):
        results.append((name, ok, detail))
        print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" ({detail})" if detail else ""))

    # 1. Health & Latency checks
    t0 = time.perf_counter()
    with urlopen(f"{BACKEND_URL}/api/health", timeout=10) as resp:
        health = json.loads(resp.read().decode("utf-8"))
    timings["health_ms"] = int((time.perf_counter() - t0) * 1000)
    rec("Backend /api/health", health.get("status") == "ok", f"ollama={health.get('ollama', {}).get('available')}")

    t0 = time.perf_counter()
    with urlopen(f"{BACKEND_URL}/api/schemes", timeout=10) as resp:
        all_sch = json.loads(resp.read().decode("utf-8"))
    with urlopen(f"{BACKEND_URL}/api/schemes/search?q=MUDRA", timeout=10) as resp:
        sch = json.loads(resp.read().decode("utf-8"))
    timings["scheme_search_ms"] = int((time.perf_counter() - t0) * 1000)
    rec(f"Scheme catalog expanded ({all_sch.get('total', 0)} schemes)", all_sch.get("total", 0) >= 43 and sch.get("total", 0) >= 1)

    with urlopen(f"{FRONTEND_URL}/manifest.webmanifest", timeout=10) as resp:
        manifest = json.loads(resp.read().decode("utf-8"))
    rec("PWA manifest loads", manifest.get("name", "").startswith("JanSeva AI"))

    with sync_playwright() as p:
        launch_kwargs = {"headless": True}
        local_pw = Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright"
        for candidate in [
            local_pw / "chromium-1259" / "chrome-win64" / "chrome.exe",
            local_pw / "chromium_headless_shell-1259" / "chrome-headless-shell-win64" / "chrome-headless-shell.exe",
        ]:
            if candidate.exists():
                launch_kwargs["executable_path"] = str(candidate)
                break

        browser = p.chromium.launch(**launch_kwargs)
        context = browser.new_context(viewport={"width": 1280, "height": 820})
        page = context.new_page()

        # 2. Landing & Simplified Mode
        page.goto(FRONTEND_URL, wait_until="networkidle")
        rec("Landing page branding & disclaimer", "JanSeva AI" in page.content())
        page.screenshot(path=str(EVIDENCE_DIR / "01_landing.png"))

        page.goto(f"{FRONTEND_URL}/simplified", wait_until="networkidle")
        rec("Simplified Citizen Mode renders", "Simplified Citizen Mode" in page.content())

        # 3. Demo Login -> Dashboard
        page.goto(FRONTEND_URL, wait_until="networkidle")
        page.get_by_role("button", name="Try Demo Citizen").first.click()
        page.wait_for_url("**/dashboard", timeout=15000)
        page.wait_for_selector("text=Welcome,")
        rec("Demo Login & Citizen Dashboard", True)
        page.screenshot(path=str(EVIDENCE_DIR / "02_dashboard.png"))

        # 4. Scheme Explorer & Details
        page.goto(f"{FRONTEND_URL}/schemes", wait_until="networkidle")
        page.fill("input[placeholder*='Search MUDRA']", "MUDRA")
        page.wait_for_selector("text=PM MUDRA Yojana", timeout=10000)
        rec("Scheme Explorer search loads DB schemes", True)
        page.screenshot(path=str(EVIDENCE_DIR / "03_schemes.png"))

        page.locator("a", has_text="View Details").first.click()
        page.wait_for_selector("text=Traceable Official Sources")
        rec("Scheme Details displays official sources", True)

        # 5. Potential Benefits & Family Profiles
        page.goto(f"{FRONTEND_URL}/benefits", wait_until="networkidle")
        page.fill("input[placeholder*='Meera']", "Asha (Student)")
        page.get_by_role("button", name="Add Member").click()
        page.wait_for_selector("text=Asha (Student)", timeout=10000)
        rec("Family Profiles & Potential Benefits", True)

        # 6. Citizen Journey & Calendar
        page.goto(f"{FRONTEND_URL}/journey", wait_until="networkidle")
        page.get_by_role("button", name="Start Journey").click()
        page.wait_for_selector("text=1. Discover Relevant Scheme", timeout=10000)
        rec("Citizen Journey 10-stage planner", True)

        page.goto(f"{FRONTEND_URL}/calendar", wait_until="networkidle")
        page.fill("input[placeholder*='Renew Income']", "Check MahaDBT Portal")
        page.get_by_role("button", name="Add Reminder").click()
        page.wait_for_selector("text=Check MahaDBT Portal", timeout=10000)
        rec("Calendar reminder creation", True)

        # 7. Business Studio & 20-Section Report
        page.goto(f"{FRONTEND_URL}/business", wait_until="networkidle")
        page.get_by_role("button", name="Calculate Working Capital").click()
        page.wait_for_selector("text=Operating Cycle:", timeout=10000)
        page.get_by_role("button", name="20-Section Project Report").click()
        page.get_by_role("button", name="Build 20-Section Report").click()
        page.wait_for_selector("text=1. Executive Summary", timeout=15000)
        rec("Business Studio calculators & 20-section report", True)
        page.screenshot(path=str(EVIDENCE_DIR / "07_business_studio.png"))

        # 8. Eligibility Wizard
        page.goto(f"{FRONTEND_URL}/eligibility", wait_until="networkidle")
        page.get_by_role("button", name="Next").click()
        page.get_by_role("button", name="Next").click()
        page.get_by_role("button", name="Run Deterministic Screening").click()
        page.wait_for_selector("text=Screening Summary:")
        rec("Eligibility Wizard deterministic results", True)
        page.screenshot(path=str(EVIDENCE_DIR / "04_eligibility.png"))

        # 9. AI Chat (Live Ollama)
        page.goto(f"{FRONTEND_URL}/chat", wait_until="networkidle")
        t_ai = time.perf_counter()
        page.fill("input[placeholder*='Ask a question']", "What is the annual support under PM-KISAN?")
        page.get_by_role("button", name="Send").click()
        # Wait for the latest assistant bubble to contain a visible model label and answer.
        page.wait_for_function(
            """() => {
                const nodes = [...document.querySelectorAll('[data-testid="model-used"]')];
                const last = nodes.at(-1);
                if (!last || !last.offsetParent) return false;
                const bubble = last.closest('div.rounded-xl');
                return !!bubble && (bubble.textContent || '').trim().length > 40 && !bubble.textContent.includes('Streaming');
            }""",
            timeout=45000,
        )
        last_bubble = page.locator('[data-testid="model-used"]').last.locator("xpath=ancestor::div[contains(@class,'rounded-xl')][1]")
        expect(last_bubble).to_contain_text("Model:")
        trace = last_bubble.locator("details").filter(has_text="Execution details")
        trace.locator("summary").click()
        expect(trace).to_be_visible()
        timings["ai_chat_ms"] = int((time.perf_counter() - t_ai) * 1000)
        chat_text = page.text_content("main") or ""
        rec("Chat response and execution details", ("6,000" in chat_text or "PM-KISAN" in chat_text) and "Model:" in last_bubble.inner_text())
        page.screenshot(path=str(EVIDENCE_DIR / "05_chat.png"))

        # 10. Research Studio & Form/Grievance Tools
        page.goto(f"{FRONTEND_URL}/research", wait_until="networkidle")
        page.fill("input[placeholder*='myscheme.gov.in']", "")
        page.get_by_role("button", name="Run Research").click()
        page.wait_for_selector("text=CURATED", timeout=10000)
        rec("Research Studio curated & live workflow", True)

        page.goto(f"{FRONTEND_URL}/workspace-tools", wait_until="networkidle")
        page.get_by_role("button", name="Prepare Draft Fields").click()
        page.wait_for_selector("text=Citizen Form Draft", timeout=10000)
        rec("AI Form Assistant draft creation", True)

        # 11. Document Center & PDF Tools
        page.goto(f"{FRONTEND_URL}/documents", wait_until="networkidle")
        page.get_by_role("button", name="Test Synthetic Sample").click()
        page.wait_for_selector("text=synthetic_udyam_sample.txt", timeout=15000)
        doc_text = page.text_content("main") or ""
        rec("Document Intelligence redacts sensitive IDs", "[REDACTED_ID_12]" in doc_text and "[REDACTED_TAX_ID]" in doc_text)

        page.goto(f"{FRONTEND_URL}/pdf-tools", wait_until="networkidle")
        page.wait_for_selector("text=OCR Engine:", timeout=10000)
        rec("PDF & Bundle Tools capabilities displayed", True)

        # 12. Fraud Awareness & Settings/A11y
        page.goto(f"{FRONTEND_URL}/fraud", wait_until="networkidle")
        page.get_by_role("button", name="Load Suspicious Sample Message").click()
        page.get_by_role("button", name="Analyze Warning Signs").click()
        page.wait_for_selector("text=Warning signs detected")
        rec("Fraud Awareness detects warning signs", True)
        page.screenshot(path=str(EVIDENCE_DIR / "06_fraud.png"))

        page.goto(f"{FRONTEND_URL}/settings", wait_until="networkidle")
        page.wait_for_selector("text=Accessibility Center")
        rec("Settings & Accessibility Center accessible", True)

        # 12B. Phase 3 Citizen Ecosystem Routes & Features
        page.goto(f"{FRONTEND_URL}/states", wait_until="networkidle")
        page.wait_for_selector("text=All-India States & Union Territories Directory", timeout=10000)
        rec("Phase 3 All-India States & UTs directory (28 + 8)", "States (28)" in (page.text_content("main") or ""))
        page.screenshot(path=str(EVIDENCE_DIR / "09_states.png"))

        page.goto(f"{FRONTEND_URL}/knowledge-graph", wait_until="networkidle")
        page.wait_for_selector("text=Government Knowledge Graph", timeout=10000)
        page.get_by_role("button", name="Explore Graph").click()
        page.wait_for_selector("text=Source-Linked Relationships", timeout=10000)
        rec("Phase 3 Knowledge Graph Explorer", True)
        page.screenshot(path=str(EVIDENCE_DIR / "10_knowledge_graph.png"))

        page.goto(f"{FRONTEND_URL}/services", wait_until="networkidle")
        page.get_by_role("button", name="Compute Readiness Score").click()
        page.wait_for_selector("text=/ 100", timeout=10000)
        rec("Phase 3 Citizen Services, Certificates & Readiness Score", True)

        page.goto(f"{FRONTEND_URL}/ai-studio", wait_until="networkidle")
        page.get_by_role("button", name="AI Fact Checker").click()
        page.get_by_role("button", name="Verify Claim").click()
        page.wait_for_selector("text=SUPPORTED", timeout=10000)
        rec("Phase 3 AI Studio Pro Fact Checker", True)
        page.screenshot(path=str(EVIDENCE_DIR / "11_ai_studio.png"))

        page.goto(f"{FRONTEND_URL}/career", wait_until="networkidle")
        page.get_by_role("button", name="Generate & Save Draft").click()
        page.wait_for_selector("text=rtionline.gov.in", timeout=10000)
        rec("Phase 3 Career & RTI Communication Studio", True)

        page.goto(f"{FRONTEND_URL}/security", wait_until="networkidle")
        page.wait_for_selector("text=Two-Factor Authentication", timeout=10000)
        page.get_by_role("button", name="Export My Privacy Summary JSON").click()
        page.wait_for_selector("text=exported_at", timeout=10000)
        rec("Phase 3 Security Pro & Privacy Export", True)

        # Automated Accessibility & Keyboard Focusability Audit
        a11y_ok = page.evaluate("""() => {
            const hasMain = !!document.querySelector('main');
            const hasHeader = !!document.querySelector('header');
            const h1 = document.querySelector('h1');
            const h1Text = h1 ? h1.textContent.trim().length > 0 : false;
            const inputsWithoutLabel = Array.from(document.querySelectorAll('select, button')).filter(
                el => !(el.textContent && el.textContent.trim()) && !el.getAttribute('aria-label')
            );
            return hasMain && hasHeader && h1Text && inputsWithoutLabel.length === 0;
        }""")
        rec("Automated Accessibility Audit (landmarks, headings, aria-labels)", bool(a11y_ok))

        # Offline PWA Service Worker registration & offline fallback check
        sw_ready = page.evaluate("""async () => {
            if (!('serviceWorker' in navigator)) return false;
            const reg = await navigator.serviceWorker.getRegistration('/');
            return !!reg;
        }""")
        rec("PWA Service Worker registered", bool(sw_ready))
        if sw_ready:
            page.context.set_offline(True)
            page.goto(f"{FRONTEND_URL}/states", wait_until="domcontentloaded")
            offline_text = page.text_content("body") or ""
            rec("PWA Offline fallback renders cached/offline view", len(offline_text.strip()) > 30)
            page.context.set_offline(False)

        # 12C. Phase 4 Enterprise Modules (Agri, Finance/Solar, ERP, Public Safety, Command Palette & Multi-Viewport)
        page.goto(f"{FRONTEND_URL}/agriculture", wait_until="networkidle")
        page.get_by_role("button", name="Calculate Crop Surplus").click()
        page.wait_for_selector("text=Net Surplus", timeout=10000)
        rec("Phase 4 Agriculture & Crop Surplus Calculator", True)
        page.screenshot(path=str(V4_EVIDENCE_DIR / "16_agriculture.png"))

        page.goto(f"{FRONTEND_URL}/finance-utilities", wait_until="networkidle")
        page.get_by_role("button", name="Calculate Verified Solar Subsidy").click()
        page.wait_for_selector("text=78,000", timeout=10000)
        rec("Phase 4 Solar Payback & Housing Suite", True)

        page.goto(f"{FRONTEND_URL}/erp", wait_until="networkidle")
        page.get_by_placeholder("SKU", exact=True).fill("SKU-101")
        page.get_by_placeholder("Product Name").fill("Synthetic bread")
        page.get_by_placeholder("Category", exact=True).fill("Bakery")
        page.get_by_placeholder("Unit cost").fill("36")
        page.get_by_role("button", name="Add SKU to Inventory").click()
        page.wait_for_selector("text=SKU-101", timeout=10000)
        page.get_by_role("button", name="Record Sale").click()
        page.wait_for_selector("text=[SALE]", timeout=10000)
        rec("Phase 4 Connected Small-Business ERP & POS Transaction", True)
        page.screenshot(path=str(V4_EVIDENCE_DIR / "12_erp_inventory.png"))

        page.goto(f"{FRONTEND_URL}/public-services", wait_until="networkidle")
        page.get_by_role("button", name="Inspect Safety").click()
        page.wait_for_selector("text=Shortener Detected: true", timeout=10000)
        rec("Phase 4 Rural, Disaster Readiness & QR Safety", True)

        # Command Palette Ctrl+K test
        page.keyboard.press("Control+k")
        page.wait_for_selector("input[aria-label='Command palette search']", timeout=5000)
        page.get_by_role("button", name="Close Command Palette").click()
        rec("Global Command Palette (Ctrl+K) opens & closes", True)

        # 13. Logout -> Real Admin Browser Click-Through, 12-case, 50-case & 100-case Eval Labs
        page.goto(f"{FRONTEND_URL}/settings", wait_until="networkidle")
        page.get_by_role("button", name="Sign Out").first.click()
        page.wait_for_timeout(800)

        page.goto(f"{FRONTEND_URL}/login", wait_until="networkidle")
        page.fill("input[type='email']", "admin@janseva.example.org")
        page.fill("input[type='password']", "JanSevaAdmin#2026")
        page.get_by_role("button", name="Sign In").last.click()
        page.wait_for_url("**/admin", timeout=15000)
        page.wait_for_selector("text=JanSeva AI Evaluation Lab", timeout=10000)
        page.get_by_role("button", name="Run AI Evaluation Suite").click()
        page.wait_for_selector("text=12/12 Passed", timeout=15000)
        page.get_by_role("button", name="Run 50-Case Eval v3").click()
        page.wait_for_selector("text=50/50 Passed", timeout=15000)
        page.get_by_role("button", name="Run 100-Case Eval v4").click()
        page.wait_for_selector("text=100/100 Passed", timeout=15000)
        rec("Admin browser click-through, 12/50/100 Eval Labs", True)
        page.screenshot(path=str(V4_EVIDENCE_DIR / "20_admin_monitoring.png"))

        # 14. Multi-Viewport Responsive, Dark Theme & Hindi Regional Verification
        page.set_viewport_size({"width": 1440, "height": 900})
        page.goto(FRONTEND_URL, wait_until="networkidle")
        page.get_by_role("button", name="Toggle Theme").click()
        page.screenshot(path=str(V4_EVIDENCE_DIR / "21_dark_theme.png"))
        page.select_option("select[aria-label='Language Selector']", "hi")
        page.wait_for_selector("text=जनसेवा AI", timeout=5000)
        page.screenshot(path=str(V4_EVIDENCE_DIR / "22_regional_language.png"))
        page.select_option("select[aria-label='Language Selector']", "en")
        page.get_by_role("button", name="Toggle Theme").click()

        page.set_viewport_size({"width": 768, "height": 1024})
        page.goto(f"{FRONTEND_URL}/schemes", wait_until="networkidle")
        tablet_overflow = page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2")
        rec("Tablet (768x1024) no horizontal overflow", bool(tablet_overflow))

        page.set_viewport_size({"width": 390, "height": 844})
        page.goto(FRONTEND_URL, wait_until="networkidle")
        mobile_overflow = page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2")
        page.screenshot(path=str(V4_EVIDENCE_DIR / "02_landing_mobile.png"))
        rec("Mobile (390x844) responsive layout & zero overflow", page.locator("button[aria-label='Toggle Menu']").is_visible() and bool(mobile_overflow))

        browser.close()

    print(f"\nLATENCIES_MS: {json.dumps(timings)}")
    failed = [r for r in results if not r[1]]
    print(f"E2E SUMMARY: {len(results) - len(failed)}/{len(results)} passed")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    run()
