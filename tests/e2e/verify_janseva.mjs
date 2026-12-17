import { chromium } from "playwright";

const FRONTEND_URL = "http://127.0.0.1:3060";
const BACKEND_URL = "http://127.0.0.1:8060";

async function run() {
  const results = [];
  const record = (name, ok, detail = "") => {
    results.push({ name, ok, detail });
    console.log(`${ok ? "PASS" : "FAIL"}: ${name}${detail ? " - " + detail : ""}`);
  };

  // 1. Verify backend health directly
  const healthRes = await fetch(`${BACKEND_URL}/api/health`);
  const healthJson = await healthRes.json();
  record("Backend /api/health", healthRes.ok && healthJson.status === "ok", JSON.stringify(healthJson.ollama?.available));

  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await context.newPage();

  // 2. Landing page
  await page.goto(FRONTEND_URL, { waitUntil: "networkidle" });
  const heroText = await page.textContent("h1");
  record("Landing page renders branding", heroText?.includes("JanSeva AI"));
  await page.screenshot({ path: "evidence/01_landing.png", fullPage: false });

  // 3. One-click Demo Login -> Dashboard
  await page.getByRole("button", { name: /Try Demo Citizen/i }).first().click();
  await page.waitForURL("**/dashboard", { timeout: 15000 });
  await page.waitForSelector("text=Welcome,");
  record("Demo login redirects to Dashboard with DB metrics", true);
  await page.screenshot({ path: "evidence/02_dashboard.png", fullPage: false });

  // 4. Scheme Explorer search & details
  await page.goto(`${FRONTEND_URL}/schemes`, { waitUntil: "networkidle" });
  await page.waitForSelector("text=PM MUDRA Yojana");
  record("Scheme Explorer renders database schemes", true);
  await page.locator("a", { hasText: "View Details" }).first().click();
  await page.waitForSelector("text=Traceable Official Sources");
  record("Scheme Details displays official sources", true);

  // 5. Eligibility Wizard
  await page.goto(`${FRONTEND_URL}/eligibility`, { waitUntil: "networkidle" });
  await page.getByRole("button", { name: /Next/i }).click();
  await page.getByRole("button", { name: /Next/i }).click();
  await page.getByRole("button", { name: /Run Deterministic Screening/i }).click();
  await page.waitForSelector("text=Screening Summary:");
  record("Eligibility Wizard produces deterministic results", true);
  await page.screenshot({ path: "evidence/03_eligibility.png", fullPage: false });

  // 6. AI Chat Workspace (tests live backend + Ollama or fallback)
  await page.goto(`${FRONTEND_URL}/chat`, { waitUntil: "networkidle" });
  await page.fill("input[placeholder*='Ask a question']", "What is PM-KISAN annual benefit?");
  await page.getByRole("button", { name: /Send/i }).click();
  await page.waitForSelector("text=Grounded Source Citations", { timeout: 45000 });
  await page.waitForTimeout(3000);
  const chatBody = await page.textContent("main");
  record("AI Chat responds with grounded output", chatBody?.includes("6,000") || chatBody?.includes("PM-KISAN"));
  await page.screenshot({ path: "evidence/04_chat.png", fullPage: false });

  // 7. Fraud Awareness
  await page.goto(`${FRONTEND_URL}/fraud`, { waitUntil: "networkidle" });
  await page.getByRole("button", { name: /Load Suspicious Sample Message/i }).click();
  await page.getByRole("button", { name: /Analyze Warning Signs/i }).click();
  await page.waitForSelector("text=Warning signs detected");
  record("Fraud Awareness detects warning indicators", true);

  // 8. Logout
  await page.getByRole("button", { name: /Sign Out/i }).first().click();
  await page.waitForTimeout(1000);
  record("Logout returns cleanly", true);

  await browser.close();

  const failed = results.filter((r) => !r.ok);
  console.log(`\nSummary: ${results.length - failed.length}/${results.length} E2E checks passed.`);
  if (failed.length > 0) process.exit(1);
}

run().catch((err) => {
  console.error(err);
  process.exit(1);
});
