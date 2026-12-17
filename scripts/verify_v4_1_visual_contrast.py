"""JanSeva AI v4.0.1 Automated Multi-Viewport & Light/Dark Contrast Audit."""
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

FRONTEND_URL = "http://127.0.0.1:3060"
OUT_DIR = Path(__file__).resolve().parents[1] / "evidence" / os.environ.get("JANSEVA_AUDIT_DIR", "v4.1")

VIEWPORTS = [
    (360, 800),
    (390, 844),
    (412, 915),
    (768, 1024),
    (1024, 768),
    (1280, 800),
    (1440, 900),
    (1920, 1080),
]

ALL_ROUTES = [
    "/",
    "/login",
    "/office",
    "/developer",
    "/dashboard",
    "/schemes",
    "/eligibility",
    "/knowledge-graph",
    "/chat",
    "/ai-studio",
    "/research",
    "/documents",
    "/pdf-tools",
    "/business",
    "/erp",
    "/agriculture",
    "/finance-utilities",
    "/public-services",
    "/career",
    "/security",
    "/services",
    "/states",
    "/fraud",
    "/settings",
    "/simplified",
    "/loans",
    "/offices",
    "/benefits",
    "/journey",
    "/applications",
    "/calendar",
    "/reports",
    "/workspace-tools",
]

CONTRAST_JS = """() => {
  function parseRgb(s) {
    const m = s && s.match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)(?:,\\s*([\\d.]+))?\\)/);
    if (!m) return null;
    return [Number(m[1]), Number(m[2]), Number(m[3]), m[4] !== undefined ? Number(m[4]) : 1];
  }
  function blend(fg, bg) {
    const a = fg[3];
    if (a >= 0.99) return fg;
    return [
      Math.round(fg[0] * a + bg[0] * (1 - a)),
      Math.round(fg[1] * a + bg[1] * (1 - a)),
      Math.round(fg[2] * a + bg[2] * (1 - a)),
      1
    ];
  }
  function lum(rgb) {
    const [r, g, b] = rgb.slice(0, 3).map(v => {
      v /= 255;
      return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
    });
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  }
  function effectiveBg(el) {
    const stack = [];
    let cur = el;
    while (cur && cur.nodeType === 1) {
      const bg = parseRgb(getComputedStyle(cur).backgroundColor);
      const cls = typeof cur.className === 'string' ? cur.className : '';
      if (cls.includes('hero-surface')) {
        stack.push([11, 30, 54, 1]);
        break;
      }
      if (bg && bg[3] > 0.01) stack.push(bg);
      cur = cur.parentElement;
    }
    let out = parseRgb(getComputedStyle(document.body).backgroundColor) || [244, 247, 251, 1];
    for (let i = stack.length - 1; i >= 0; i--) {
      out = blend(stack[i], out);
    }
    return out;
  }
  const issues = [];
  const els = document.querySelectorAll("h1,h2,h3,p,a,button,span,label,li,td,th");
  for (const el of els) {
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    if (el.closest('[aria-hidden="true"]')) continue;
    const text = (el.innerText || "").trim();
    if (!text) continue;
    // Only test leaf-ish elements or direct text containers without children obscuring text
    if (el.children.length > 0 && ["DIV","SPAN"].includes(el.tagName)) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === "hidden" || parseFloat(cs.opacity || "1") === 0) continue;
    const fgRaw = parseRgb(cs.color);
    const bg = effectiveBg(el);
    if (!fgRaw || !bg) continue;
    const fg = blend(fgRaw, bg);
    const l1 = Math.max(lum(fg), lum(bg));
    const l2 = Math.min(lum(fg), lum(bg));
    const ratio = (l1 + 0.05) / (l2 + 0.05);
    const fontSize = parseFloat(cs.fontSize || "14");
    const bold = parseInt(cs.fontWeight || "400", 10) >= 700;
    const minReq = (fontSize >= 24 || (bold && fontSize >= 18.66)) ? 3.0 : 4.5;
    if (ratio < minReq) {
      issues.push({
        tag: el.tagName,
        text: text.slice(0, 40),
        ratio: Number(ratio.toFixed(2)),
        req: minReq,
        fg: `rgb(${fg[0]},${fg[1]},${fg[2]})`,
        bg: `rgb(${bg[0]},${bg[1]},${bg[2]})`,
      });
    }
  }
  const overflow = document.documentElement.scrollWidth > document.documentElement.clientWidth + 1;
  return { issues: issues.slice(0, 12), overflow, scrollW: document.documentElement.scrollWidth, clientW: document.documentElement.clientWidth };
}"""


def set_theme(page, theme: str):
    page.evaluate(
        """(th) => {
          localStorage.setItem('janseva_theme', th);
          document.documentElement.classList.toggle('dark', th === 'dark');
        }""",
        theme,
    )
    page.wait_for_timeout(350)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    report = {"viewports": {}, "routes": {}, "admin": {}, "summary": {}}

    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1440, "height": 900})
        if os.getenv("JANSEVA_ISOLATED_QA") == "1":
            ctx.route("**://*:8060/**", lambda route: route.continue_(
                url=route.request.url.replace(":8060/", ":18060/", 1)))
        page = ctx.new_page()

        # 1. Login as demo citizen once
        page.on("response", lambda r: print("HTTP_ERR:", r.status, r.url) if r.status >= 400 else None)
        page.goto(f"{FRONTEND_URL}/login", wait_until="networkidle")
        page.get_by_role("button", name="One-Click Synthetic Demo Citizen").click()
        page.wait_for_url("**/dashboard", timeout=15000, wait_until="domcontentloaded")

        # 2. Check all 8 viewports on Landing (/) in Light & Dark
        for w, h in VIEWPORTS:
            page.set_viewport_size({"width": w, "height": h})
            for th in ("light", "dark"):
                page.goto(f"{FRONTEND_URL}/", wait_until="networkidle")
                set_theme(page, th)
                res = page.evaluate(CONTRAST_JS)
                report["viewports"][f"{w}x{h}_{th}"] = res
                if (w, h) == (1440, 900):
                    page.screenshot(path=str(OUT_DIR / f"01_landing_{th}_1440.png"))
                elif (w, h) == (390, 844) and th == "light":
                    page.screenshot(path=str(OUT_DIR / "02_landing_light_390.png"))
                elif (w, h) == (768, 1024) and th == "light":
                    page.screenshot(path=str(OUT_DIR / "03_landing_light_768.png"))

        # Check Mobile drawer at 360x800
        page.set_viewport_size({"width": 360, "height": 800})
        page.goto(f"{FRONTEND_URL}/", wait_until="networkidle")
        set_theme(page, "light")
        page.get_by_role("button", name="Toggle Menu").click()
        page.wait_for_timeout(150)
        page.screenshot(path=str(OUT_DIR / "04_mobile_drawer_360.png"))
        page.get_by_role("button", name="Toggle Menu").click()

        # 3. Check ALL 31 citizen/public routes at 1440x900 in Light & Dark
        page.set_viewport_size({"width": 1440, "height": 900})
        for route in ALL_ROUTES:
            for th in ("light", "dark"):
                page.goto(f"{FRONTEND_URL}{route}", wait_until="networkidle")
                set_theme(page, th)
                page.wait_for_timeout(200)
                res = page.evaluate(CONTRAST_JS)
                report["routes"][f"{route} [{th}]"] = res
                if route in ("/office", "/chat", "/finance-utilities", "/settings", "/erp", "/documents"):
                    page.screenshot(path=str(OUT_DIR / f"{route[1:]}-{th}.png"))
                if route == "/dashboard":
                    page.screenshot(path=str(OUT_DIR / f"05_dashboard_{th}_1440.png"))
                elif route == "/erp" and th == "light":
                    page.screenshot(path=str(OUT_DIR / "06_erp_light_1440.png"))
                elif route == "/schemes" and th == "light":
                    page.screenshot(path=str(OUT_DIR / "07_schemes_light_1440.png"))

        # 4. Command Palette check
        page.goto(f"{FRONTEND_URL}/dashboard", wait_until="networkidle")
        set_theme(page, "light")
        page.get_by_role("button", name="Open Command Search").click()
        page.wait_for_timeout(150)
        page.screenshot(path=str(OUT_DIR / "08_command_palette_light.png"))
        pal_res = page.evaluate(CONTRAST_JS)
        report["routes"]["CommandPalette [light]"] = pal_res
        page.keyboard.press("Escape")

        # 5. Admin Dashboard Light & Dark
        page.goto(f"{FRONTEND_URL}/login", wait_until="networkidle")
        page.evaluate("() => { localStorage.removeItem('janseva_token'); }")
        page.reload(wait_until="networkidle")

        page.fill("input[type='email']", os.environ.get("ADMIN_USER_EMAIL", "admin@janseva.example.org"))
        page.fill("input[type='password']", os.environ.get("ADMIN_USER_PASSWORD", "JanSevaAdmin#2026"))
        page.get_by_role("button", name="Sign In", exact=True).last.click()
        page.wait_for_url("**/admin", timeout=15000, wait_until="domcontentloaded")
        page.wait_for_timeout(500)
        for th in ("light", "dark"):
            set_theme(page, th)
            res = page.evaluate(CONTRAST_JS)
            report["admin"][f"/admin [{th}]"] = res
            if th == "light":
                page.screenshot(path=str(OUT_DIR / "09_admin_light_1440.png"))

        b.close()

    bad_vp = {k: v for k, v in report["viewports"].items() if v["issues"] or v["overflow"]}
    bad_routes = {k: v for k, v in {**report["routes"], **report["admin"]}.items() if v["issues"] or v["overflow"]}
    report["summary"] = {
        "viewports_tested": len(report["viewports"]),
        "viewport_failures": len(bad_vp),
        "routes_mode_pairs_tested": len(report["routes"]) + len(report["admin"]),
        "routes_with_issues": len(bad_routes),
    }
    (OUT_DIR / "contrast_audit.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("CONTRAST_AUDIT_SUMMARY:", json.dumps(report["summary"]))
    if bad_vp:
        print("BAD_VIEWPORTS:", json.dumps(bad_vp, indent=2))
    if bad_routes:
        print("BAD_ROUTES:", json.dumps(bad_routes, indent=2))


if __name__ == "__main__":
    main()
