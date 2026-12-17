"use client";

import React, { useState } from "react";
import { Building2, Calculator, Download, FileText } from "lucide-react";
import { apiFetch, getApiBase, getStoredToken } from "@/lib/api";
import { useApp } from "@/context/AppContext";

function BankReview() {
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function review(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    setBusy(true);
    setResult(null);
    setError("");
    try {
      const lines = String(data.get("statement")).trim().split(/\r?\n/).map((line, i) => {
        const [day, amount, ...extra] = line.split(",").map(x => x.trim());
        if (extra.length || !/^\d{4}-\d{2}-\d{2}$/.test(day) || !/^-?\d+(\.\d{1,2})?$/.test(amount) || !Number(amount))
          throw new Error("Check date and signed amount on line " + (i + 1));
        return {day, amount};
      });
      data.delete("statement");
      setResult(await apiFetch("/api/v6/business/reconcile", {
        method: "POST", body: JSON.stringify({...Object.fromEntries(data), lines}),
      }));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Check your statement period and amounts.");
    } finally { setBusy(false); }
  }
  const money = (value: number) => value.toLocaleString("en-IN", {style:"currency",currency:"INR"});
  return <details className="card-surface rounded-xl p-5">
    <summary className="cursor-pointer font-bold">Bank reconciliation and cash scenarios</summary>
    <form className="space-y-3 mt-3 text-sm" onSubmit={review} onChange={()=>{setResult(null);setError("");}}>
      <p>Compare one statement with revenue and expense entries in your business ledger. Use a period of up to 366 days. Omit names, account numbers and descriptions. This check does not post entries or save the statement.</p>
      <fieldset disabled={busy} className="grid gap-3 sm:grid-cols-2">
        {([["start","From"],["end","Through"],["opening","Opening balance (INR)"],["inflow_change","Receipts change (%)"],["outflow_change","Payments change (%)"]] as const).map(([name,label])=>{
          const date = name==="start" || name==="end";
          const rate = name.endsWith("_change");
          return <label key={name}>{label}<input className="block w-full rounded border bg-transparent p-2" name={name} type={date?"date":"number"} required step={rate?1:date?undefined:0.01} min={rate?-100:undefined} max={rate?500:undefined} defaultValue={rate?0:undefined}/></label>;
        })}
        <label className="sm:col-span-2">Statement rows (YYYY-MM-DD,signed amount). Use negative withdrawals, no header, up to 500 rows.
          <textarea name="statement" className="block w-full rounded border bg-transparent p-2 font-mono" rows={4} maxLength={18000} required/>
        </label>
        <button className="rounded bg-teal-800 text-white py-2" type="submit">{busy?"Checking...":"Compare statement"}</button>
      </fieldset>
      {error && <p role="alert">{error}</p>}
    </form>
    {result && <section aria-live="polite" className="mt-4 space-y-2 text-sm">
      <p>Receipts {money(result.receipts)} ? Payments {money(result.payments)}</p>
      <p>Bank closing {money(result.bank_close)} ? Book closing {money(result.book_close)} ? Difference {money(result.difference)}</p>
      <p>Only unique date and amount pairs match. Review ambiguous rows manually.</p>
      <ol className="max-h-52 overflow-auto">{result.lines.map((r:any)=><li key={r.line}>{r.line}. {r.day} ? {money(r.amount)} ? {r.status} {r.ledger_id && "#" + r.ledger_id}</li>)}</ol>
      <p>Unmatched ledger IDs {result.unmatched_ledger.join(", ") || "?"}</p>
      {result.forecast.length ? <p>Estimated balances from bank closing and adjusted daily ledger averages, assuming constant activity. {result.forecast.map((v:number,i:number)=>((i+1)*30)+" days "+money(v)).join(" ? ")}</p> : <p>No cash ledger entries for this period. Forecast unavailable.</p>}
    </section>}
  </details>;
}

export default function BusinessStudioPage() {
  const { user } = useApp();
  const [tab, setTab] = useState<"wc" | "be" | "cf" | "subsidy" | "report" | "pro" | "insights">("wc");
  const [proRes, setProRes] = useState<any>(null);
  const [scenRes, setScenRes] = useState<any>(null);
  const [gstOut, setGstOut] = useState<any>(null);
  const [revInput, setRevInput] = useState(180000);
  const [cogsInput, setCogsInput] = useState(95000);
  const [opexInput, setOpexInput] = useState(42000);
  const [insightRes, setInsightRes] = useState<any>(null);
  const [insightErr, setInsightErr] = useState<string | null>(null);
  const [insightBusy, setInsightBusy] = useState(false);
  const [forecastMonths, setForecastMonths] = useState(6);

  // Working Capital
  const [wcIn, setWcIn] = useState({ monthly_revenue_inr: 300000, monthly_operating_expense_inr: 150000, inventory_days: 15, receivable_days: 10, payable_days: 5, existing_funds_inr: 50000, safety_buffer_percent: 10 });
  const [wcOut, setWcOut] = useState<any>(null);

  // Break-Even
  const [beIn, setBeIn] = useState({ fixed_monthly_cost_inr: 40000, selling_price_per_unit_inr: 500, variable_cost_per_unit_inr: 300, expected_monthly_units: 350 });
  const [beOut, setBeOut] = useState<any>(null);

  // Cash Flow
  const [cfIn, setCfIn] = useState({ opening_balance_inr: 100000, monthly_sales_inr: 220000, other_monthly_income_inr: 0, monthly_operating_expense_inr: 130000, monthly_inventory_expense_inr: 35000, monthly_loan_emi_inr: 12000, initial_capex_inr: 50000, months: 6 });
  const [cfOut, setCfOut] = useState<any>(null);

  // Subsidy
  const [subIn, setSubIn] = useState({ scheme_slug: "pmegp-kvic", project_cost_inr: 1000000, area_type: "rural", social_category: "obc", sector: "manufacturing" });
  const [subOut, setSubOut] = useState<any>(null);

  // 20-Section Project Report
  const [projName, setProjName] = useState("Sahyadri Millet Foods");
  const [projLoc, setProjLoc] = useState("Pune, Maharashtra");
  const [projDesc, setProjDesc] = useState("Small-scale roasted millet snack processing enterprise.");
  const [equipCost, setEquipCost] = useState(400000);
  const [ownContrib, setOwnContrib] = useState(100000);
  const [repOut, setRepOut] = useState<any>(null);

  const runInsights = async () => {
    setInsightErr(null);
    setInsightBusy(true);
    try {
      const res = await apiFetch(`/api/v6/business/insights?forecast_months=${forecastMonths}`);
      setInsightRes(res);
    } catch (err: any) {
      setInsightErr(err?.message || "Could not load business insights. Sign in to use your real ledger records.");
    } finally {
      setInsightBusy(false);
    }
  };

  const runWc = async (e: React.FormEvent) => {
    e.preventDefault();
    setWcOut(await apiFetch("/api/business/calculators/working-capital", { method: "POST", body: JSON.stringify(wcIn) }));
  };
  const runBe = async (e: React.FormEvent) => {
    e.preventDefault();
    setBeOut(await apiFetch("/api/business/calculators/break-even", { method: "POST", body: JSON.stringify(beIn) }));
  };
  const runCf = async (e: React.FormEvent) => {
    e.preventDefault();
    setCfOut(await apiFetch("/api/business/calculators/cash-flow", { method: "POST", body: JSON.stringify(cfIn) }));
  };
  const runSub = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubOut(await apiFetch("/api/business/calculators/subsidy", { method: "POST", body: JSON.stringify(subIn) }));
  };
  const runProjectReport = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user) return;
    const proj = await apiFetch("/api/business/projects", {
      method: "POST",
      body: JSON.stringify({
        business_name: projName,
        category: "Manufacturing / Food Processing",
        proposed_location: projLoc,
        description: projDesc,
        products_services: "Packaged food products",
        own_contribution_inr: ownContrib,
        monthly_revenue_assumption_inr: 220000,
        monthly_operating_expense_inr: 140000,
        expenses: [{ category: "equipment", item_name: "Machinery & Setup", amount_inr: equipCost, is_working_capital: false }],
        readiness_completed_keys: ["business_info", "cost_estimation", "funding_prep"],
      }),
    });
    const rep = await apiFetch(`/api/business/projects/${proj.id}/report`, { method: "POST" });
    setRepOut(rep);
  };

  const downloadReportPdf = async (reportId: number) => {
    const token = getStoredToken();
    const res = await fetch(`${getApiBase()}/api/business/reports/${reportId}/download`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      credentials: "include",
    });
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `janseva_project_report_${reportId}.pdf`;
    a.click();
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold inline-flex items-center gap-2">
          <Building2 className="h-6 w-6 text-teal-600" /> JanSeva Business Studio & MSME Suite
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          Deterministic calculators (Working Capital, Break-Even, Cash Flow, Verified Subsidy) and 20-Section Business Project Report Builder.
        </p>
      </div>

      <div className="flex flex-wrap gap-2">
        {[
          { id: "wc", label: "Working Capital" },
          { id: "be", label: "Break-Even" },
          { id: "cf", label: "Cash Flow Planner" },
          { id: "subsidy", label: "Subsidy Estimator" },
          { id: "report", label: "20-Section Project Report" },
          { id: "pro", label: "Pro Suite (P&L, Scenarios, XLSX & Invoice)" },
          { id: "insights", label: "Business Insights & Forecast" },
        ].map((t) => (
          <button
            key={t.id}
            onClick={() => setTab(t.id as any)}
            className={`px-4 py-2 rounded-lg text-xs font-semibold border ${
              tab === t.id ? "bg-navy-900 text-white border-navy-900" : "border-slate-300 dark:border-slate-700"
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {tab === "wc" && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <form onSubmit={runWc} className="card-surface rounded-xl p-5 grid grid-cols-2 gap-3 text-xs">
            <div><label className="font-semibold">Monthly Revenue (INR)</label><input type="number" value={wcIn.monthly_revenue_inr} onChange={(e) => setWcIn({ ...wcIn, monthly_revenue_inr: Number(e.target.value) })} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Monthly OpEx (INR)</label><input type="number" value={wcIn.monthly_operating_expense_inr} onChange={(e) => setWcIn({ ...wcIn, monthly_operating_expense_inr: Number(e.target.value) })} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Inventory Days</label><input type="number" value={wcIn.inventory_days} onChange={(e) => setWcIn({ ...wcIn, inventory_days: Number(e.target.value) })} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Receivable Days</label><input type="number" value={wcIn.receivable_days} onChange={(e) => setWcIn({ ...wcIn, receivable_days: Number(e.target.value) })} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Payable Days</label><input type="number" value={wcIn.payable_days} onChange={(e) => setWcIn({ ...wcIn, payable_days: Number(e.target.value) })} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Existing Funds (INR)</label><input type="number" value={wcIn.existing_funds_inr} onChange={(e) => setWcIn({ ...wcIn, existing_funds_inr: Number(e.target.value) })} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <button type="submit" className="col-span-2 py-2 rounded-lg bg-teal-600 text-white font-semibold text-sm inline-flex items-center justify-center gap-1.5"><Calculator className="h-4 w-4" /> Calculate Working Capital</button>
          </form>
          <div className="card-surface rounded-xl p-5 text-sm space-y-2">
            <h2 className="font-bold">Working Capital Output</h2>
            {wcOut ? (
              <>
                <p>Operating Cycle: <strong>{wcOut.operating_cycle_days} days</strong></p>
                <p>Buffered Requirement: <strong>₹{wcOut.buffered_working_capital_inr.toLocaleString("en-IN")}</strong></p>
                <p className="text-teal-600 font-bold">Estimated Gap: ₹{wcOut.estimated_working_capital_gap_inr.toLocaleString("en-IN")}</p>
                <p className="text-xs text-slate-500">{wcOut.disclaimer}</p>
              </>
            ) : <p className="text-slate-500 text-xs">Submit assumptions to calculate working capital gap.</p>}
          </div>
        </div>
      )}

      {tab === "be" && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <form onSubmit={runBe} className="card-surface rounded-xl p-5 grid grid-cols-2 gap-3 text-xs">
            <div><label className="font-semibold">Fixed Monthly Cost (INR)</label><input type="number" value={beIn.fixed_monthly_cost_inr} onChange={(e) => setBeIn({ ...beIn, fixed_monthly_cost_inr: Number(e.target.value) })} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Selling Price / Unit</label><input type="number" value={beIn.selling_price_per_unit_inr} onChange={(e) => setBeIn({ ...beIn, selling_price_per_unit_inr: Number(e.target.value) })} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Variable Cost / Unit</label><input type="number" value={beIn.variable_cost_per_unit_inr} onChange={(e) => setBeIn({ ...beIn, variable_cost_per_unit_inr: Number(e.target.value) })} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Expected Monthly Units</label><input type="number" value={beIn.expected_monthly_units} onChange={(e) => setBeIn({ ...beIn, expected_monthly_units: Number(e.target.value) })} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <button type="submit" className="col-span-2 py-2 rounded-lg bg-teal-600 text-white font-semibold text-sm">Calculate Break-Even</button>
          </form>
          <div className="card-surface rounded-xl p-5 text-sm space-y-2">
            <h2 className="font-bold">Break-Even Result</h2>
            {beOut ? (
              beOut.break_even_viable ? (
                <>
                  <p>Contribution Margin / Unit: <strong>₹{beOut.contribution_margin_per_unit_inr}</strong></p>
                  <p>Break-Even Units: <strong>{beOut.break_even_units} units/month</strong></p>
                  <p>Break-Even Revenue: <strong>₹{beOut.break_even_revenue_inr.toLocaleString("en-IN")}</strong></p>
                  <p className="text-teal-600 font-bold">Expected Monthly Profit/Loss: ₹{beOut.expected_monthly_profit_or_loss_inr.toLocaleString("en-IN")}</p>
                </>
              ) : <p className="text-rose-600 text-xs font-semibold">{beOut.warning}</p>
            ) : <p className="text-slate-500 text-xs">Enter unit economics to calculate break-even point.</p>}
          </div>
        </div>
      )}

      {tab === "cf" && (
        <div className="space-y-4">
          <form onSubmit={runCf} className="card-surface rounded-xl p-5 grid grid-cols-2 md:grid-cols-4 gap-3 text-xs items-end">
            <div><label className="font-semibold">Opening Balance</label><input type="number" value={cfIn.opening_balance_inr} onChange={(e) => setCfIn({ ...cfIn, opening_balance_inr: Number(e.target.value) })} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Monthly Sales</label><input type="number" value={cfIn.monthly_sales_inr} onChange={(e) => setCfIn({ ...cfIn, monthly_sales_inr: Number(e.target.value) })} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Monthly OpEx</label><input type="number" value={cfIn.monthly_operating_expense_inr} onChange={(e) => setCfIn({ ...cfIn, monthly_operating_expense_inr: Number(e.target.value) })} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <button type="submit" className="py-2 px-4 rounded-lg bg-navy-900 text-white font-semibold">Generate Projection</button>
          </form>
          {cfOut && (
            <div className="card-surface rounded-xl p-5 overflow-x-auto">
              <table className="w-full text-xs">
                <thead><tr className="border-b text-left"><th className="p-2">Month</th><th className="p-2">Opening</th><th className="p-2">Inflow</th><th className="p-2">Outflow</th><th className="p-2">Closing</th></tr></thead>
                <tbody className="divide-y">
                  {cfOut.projection.map((r: any) => (
                    <tr key={r.month}><td className="p-2">{r.month}</td><td className="p-2">₹{r.opening_balance_inr}</td><td className="p-2">₹{r.total_inflow_inr}</td><td className="p-2">₹{r.total_outflow_inr}</td><td className="p-2 font-bold">₹{r.closing_balance_inr}</td></tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {tab === "subsidy" && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <form onSubmit={runSub} className="card-surface rounded-xl p-5 space-y-3 text-xs">
            <select value={subIn.scheme_slug} onChange={(e) => setSubIn({ ...subIn, scheme_slug: e.target.value })} className="w-full border rounded p-2 bg-white dark:bg-navy-950">
              <option value="pmegp-kvic">PMEGP (KVIC Central)</option>
              <option value="maharashtra-cmegp">CMEGP (Maharashtra)</option>
              <option value="state-innovation-grant-example">Unverified Example Scheme</option>
            </select>
            <input type="number" value={subIn.project_cost_inr} onChange={(e) => setSubIn({ ...subIn, project_cost_inr: Number(e.target.value) })} className="w-full border rounded p-2 bg-transparent" />
            <div className="grid grid-cols-2 gap-2">
              <select value={subIn.area_type} onChange={(e) => setSubIn({ ...subIn, area_type: e.target.value })} className="border rounded p-2 bg-white dark:bg-navy-950"><option value="urban">Urban</option><option value="rural">Rural</option></select>
              <select value={subIn.social_category} onChange={(e) => setSubIn({ ...subIn, social_category: e.target.value })} className="border rounded p-2 bg-white dark:bg-navy-950"><option value="general">General</option><option value="obc">Special (SC/ST/OBC/Women)</option></select>
            </div>
            <button type="submit" className="px-4 py-2 rounded-lg bg-teal-600 text-white font-semibold">Estimate Verified Subsidy</button>
          </form>
          <div className="card-surface rounded-xl p-5 text-sm space-y-2">
            {subOut ? (
              subOut.verified_formula ? (
                <>
                  <p className="font-bold">{subOut.scheme_name}</p>
                  <p className="text-xs">{subOut.applied_rule}</p>
                  <p className="text-teal-600 font-bold">Estimated Subsidy: ₹{subOut.estimated_subsidy_inr.toLocaleString("en-IN")}</p>
                  <p className="text-xs">Beneficiary Contribution: ₹{subOut.estimated_beneficiary_contribution_inr.toLocaleString("en-IN")}</p>
                </>
              ) : <p className="text-amber-700 font-semibold text-xs">{subOut.message}</p>
            ) : <p className="text-xs text-slate-500">Select a verified subsidy scheme to view formula-backed estimate.</p>}
          </div>
        </div>
      )}

      {tab === "report" && (
        <div className="space-y-4">
          {!user ? (
            <div className="card-surface rounded-xl p-6 text-sm">Sign in or use Demo Citizen to generate & download a 20-Section Business Project Report PDF.</div>
          ) : (
            <form onSubmit={runProjectReport} className="card-surface rounded-xl p-5 grid grid-cols-1 md:grid-cols-3 gap-3 text-xs items-end">
              <div><label className="font-semibold">Business Name</label><input required value={projName} onChange={(e) => setProjName(e.target.value)} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
              <div><label className="font-semibold">Location</label><input required value={projLoc} onChange={(e) => setProjLoc(e.target.value)} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
              <div><label className="font-semibold">Machinery & Setup Cost (INR)</label><input type="number" value={equipCost} onChange={(e) => setEquipCost(Number(e.target.value))} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
              <div><label className="font-semibold">Own Contribution (INR)</label><input type="number" value={ownContrib} onChange={(e) => setOwnContrib(Number(e.target.value))} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
              <div className="md:col-span-2"><label className="font-semibold">Description</label><input required value={projDesc} onChange={(e) => setProjDesc(e.target.value)} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
              <button type="submit" className="py-2 px-4 rounded-lg bg-navy-900 text-white font-semibold inline-flex items-center justify-center gap-1.5"><FileText className="h-4 w-4" /> Build 20-Section Report</button>
            </form>
          )}
          {repOut && (
            <div className="card-surface rounded-xl p-5 space-y-3">
              <div className="flex items-center justify-between">
                <h2 className="font-bold">{repOut.title}</h2>
                <button onClick={() => downloadReportPdf(repOut.report_id)} className="px-4 py-2 rounded-lg bg-teal-600 text-white text-xs font-semibold inline-flex items-center gap-1.5">
                  <Download className="h-4 w-4" /> Download PDF
                </button>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-xs max-h-96 overflow-y-auto">
                {repOut.sections.map((s: any) => (
                  <div key={s.number} className="rounded border p-2.5">
                    <p className="font-bold">{s.heading}</p>
                    <p className="text-slate-600 dark:text-slate-400 mt-0.5">{s.text}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
      {tab === "insights" && (
        <div className="space-y-4" data-testid="business-insights-panel">
          <BankReview />
          <div className="card-surface rounded-xl p-5 space-y-3">
            <div className="flex flex-wrap items-end justify-between gap-3">
              <div>
                <h2 className="font-bold text-base">Business Health Analytics, Cash-Flow &amp; Forecast</h2>
                <p className="text-xs text-slate-500">Computed only from your persisted business ledger entries, ERP transactions and product inventory records for this signed-in account.</p>
              </div>
              <div className="flex flex-wrap items-end gap-2 text-xs">
                <div>
                  <label htmlFor="forecast-months" className="block font-semibold">Forecast months</label>
                  <input id="forecast-months" aria-label="Forecast months" type="number" min={1} max={12} value={forecastMonths} onChange={(e) => setForecastMonths(Math.max(1, Math.min(12, Number(e.target.value) || 1)))} className="w-24 border rounded p-2 bg-transparent" />
                </div>
                <button type="button" onClick={runInsights} disabled={insightBusy} className="px-4 py-2 rounded-lg bg-teal-600 text-white font-semibold disabled:opacity-50">{insightBusy ? "Analysing..." : "Refresh insights"}</button>
              </div>
            </div>
            {insightErr && <p role="alert" className="text-xs text-rose-600">{insightErr}</p>}
            {!insightRes && !insightErr && <p className="text-xs text-slate-500">Click Refresh insights to analyse your real saved business records. No fabricated data is shown.</p>}
          </div>

          {insightRes && (
            <>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="card-surface rounded-xl p-4 space-y-1">
                  <p className="text-xs font-semibold text-slate-500">Business health score</p>
                  <p className="text-3xl font-bold">{insightRes.health?.score ?? 0}/100</p>
                  <p className="text-sm font-bold text-teal-700 dark:text-teal-300" data-testid="business-health-label">{insightRes.health?.label}</p>
                  <p className="text-[11px] text-slate-500">Basis: {insightRes.health?.basis}</p>
                </div>
                <div className="card-surface rounded-xl p-4 space-y-1 text-sm">
                  <p className="text-xs font-semibold text-slate-500">Record counts (real sources)</p>
                  <p>Ledger entries: <strong>{insightRes.record_counts?.ledger_entries ?? 0}</strong></p>
                  <p>ERP transactions: <strong>{insightRes.record_counts?.erp_transactions ?? 0}</strong></p>
                  <p>ERP products: <strong>{insightRes.record_counts?.erp_products ?? 0}</strong></p>
                </div>
                <div className="card-surface rounded-xl p-4 space-y-1 text-sm">
                  <p className="text-xs font-semibold text-slate-500">Cash totals</p>
                  <p>Total inflow: <strong>₹{(insightRes.totals?.total_inflow_inr ?? 0).toLocaleString("en-IN")}</strong></p>
                  <p>Total outflow: <strong>₹{(insightRes.totals?.total_outflow_inr ?? 0).toLocaleString("en-IN")}</strong></p>
                  <p>Net cash: <strong>₹{(insightRes.totals?.net_cash_inr ?? 0).toLocaleString("en-IN")}</strong> ({insightRes.totals?.net_margin_pct ?? 0}% margin)</p>
                </div>
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                <div className="card-surface rounded-xl p-4 space-y-2 text-xs overflow-x-auto">
                  <h3 className="font-bold text-sm">Monthly cash flow (recorded)</h3>
                  {(insightRes.monthly || []).length === 0 ? <p className="text-slate-500">No ledger or ERP cash-flow records yet.</p> : (
                    <table className="w-full">
                      <thead><tr className="border-b text-left"><th className="p-1.5">Month</th><th className="p-1.5">Inflow</th><th className="p-1.5">Outflow</th><th className="p-1.5">Net</th></tr></thead>
                      <tbody>{(insightRes.monthly || []).map((row: any) => <tr key={row.month} className="border-b border-slate-100 dark:border-slate-800"><td className="p-1.5">{row.month}</td><td className="p-1.5">₹{Number(row.inflow).toLocaleString("en-IN")}</td><td className="p-1.5">₹{Number(row.outflow).toLocaleString("en-IN")}</td><td className="p-1.5 font-semibold">₹{Number(row.net).toLocaleString("en-IN")}</td></tr>)}</tbody>
                    </table>
                  )}
                </div>
                <div className="card-surface rounded-xl p-4 space-y-2 text-xs overflow-x-auto">
                  <h3 className="font-bold text-sm">Cash-flow forecast</h3>
                  <p className="text-slate-500">Forecast basis: {insightRes.forecast_basis}</p>
                  {(insightRes.forecast || []).length === 0 ? <p className="text-slate-500">No forecast months returned.</p> : (
                    <table className="w-full">
                      <thead><tr className="border-b text-left"><th className="p-1.5">Month</th><th className="p-1.5">Inflow</th><th className="p-1.5">Outflow</th><th className="p-1.5">Net</th><th className="p-1.5">Cumulative</th></tr></thead>
                      <tbody>{(insightRes.forecast || []).map((row: any) => <tr key={row.month} className="border-b border-slate-100 dark:border-slate-800"><td className="p-1.5">{row.month}</td><td className="p-1.5">₹{Number(row.projected_inflow_inr).toLocaleString("en-IN")}</td><td className="p-1.5">₹{Number(row.projected_outflow_inr).toLocaleString("en-IN")}</td><td className="p-1.5">₹{Number(row.projected_net_inr).toLocaleString("en-IN")}</td><td className="p-1.5 font-semibold">₹{Number(row.projected_cumulative_net_inr).toLocaleString("en-IN")}</td></tr>)}</tbody>
                    </table>
                  )}
                </div>
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 text-xs">
                <div className="card-surface rounded-xl p-4 space-y-2">
                  <h3 className="font-bold text-sm">Top expense categories</h3>
                  {(insightRes.top_expense_categories || []).length === 0 ? <p className="text-slate-500">No expense categories recorded.</p> : <ul className="space-y-1">{(insightRes.top_expense_categories || []).map((c: any) => <li key={c.category} className="flex justify-between border-b border-slate-100 dark:border-slate-800 py-1"><span>{c.category}</span><strong>₹{Number(c.amount_inr).toLocaleString("en-IN")}</strong></li>)}</ul>}
                </div>
                <div className="card-surface rounded-xl p-4 space-y-2">
                  <h3 className="font-bold text-sm">Low-stock inventory alerts</h3>
                  {(insightRes.low_stock || []).length === 0 ? <p className="text-slate-500">No products at or below reorder threshold.</p> : <ul className="space-y-1">{(insightRes.low_stock || []).map((p: any) => <li key={p.id} className="flex justify-between gap-2 border-b border-slate-100 dark:border-slate-800 py-1"><span>{p.name} ({p.sku})</span><strong>{p.quantity} / reorder at {p.reorder_threshold}</strong></li>)}</ul>}
                  <p className="pt-1 text-[11px] text-slate-500">Data sources: {(insightRes.data_sources || []).join(", ")}</p>
                </div>
              </div>
            </>
          )}
        </div>
      )}

      {tab === "pro" && (
        <div className="space-y-4">
          <div className="card-surface rounded-xl p-5 space-y-3 text-xs">
            <h2 className="font-bold text-sm">Profit & Loss, Balance Sheet, 3-Scenario Simulator & Exports</h2>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div><label className="font-semibold">Monthly Revenue (INR)</label><input type="number" value={revInput} onChange={(e) => setRevInput(Number(e.target.value))} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
              <div><label className="font-semibold">COGS (INR)</label><input type="number" value={cogsInput} onChange={(e) => setCogsInput(Number(e.target.value))} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
              <div><label className="font-semibold">Operating Expense (INR)</label><input type="number" value={opexInput} onChange={(e) => setOpexInput(Number(e.target.value))} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            </div>
            <div className="flex flex-wrap gap-2 pt-2">
              <button
                onClick={async () => {
                  const st = await apiFetch("/api/business-pro/statements", {
                    method: "POST",
                    body: JSON.stringify({ revenue_inr: revInput, cogs_inr: cogsInput, operating_expenses_inr: opexInput }),
                  });
                  const sc = await apiFetch("/api/business-pro/scenarios", {
                    method: "POST",
                    body: JSON.stringify({ base_revenue_inr: revInput, base_cost_inr: cogsInput + opexInput, fixed_emi_inr: 6000 }),
                  });
                  const gst = await apiFetch("/api/business-pro/calculator", {
                    method: "POST",
                    body: JSON.stringify({ calc_type: "gst", params: { amount_inr: revInput, gst_rate_pct: 18 } }),
                  });
                  setProRes(st);
                  setScenRes(sc);
                  setGstOut(gst);
                }}
                className="px-4 py-2 rounded-lg bg-teal-600 text-white font-semibold"
              >
                Compute P&L, Balance Sheet & Scenarios
              </button>
              <button
                onClick={async () => {
                  const res = await fetch(`${getApiBase()}/api/business-pro/export-xlsx`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ title: projName, revenue_inr: revInput, cogs_inr: cogsInput, operating_expenses_inr: opexInput }),
                  });
                  const blob = await res.blob();
                  const a = document.createElement("a");
                  a.href = URL.createObjectURL(blob);
                  a.download = "janseva_business_model.xlsx";
                  a.click();
                }}
                className="px-4 py-2 rounded-lg bg-navy-900 text-white font-semibold inline-flex items-center gap-1"
              >
                <Download className="h-3.5 w-3.5" /> Export Multi-Sheet XLSX
              </button>
              <button
                onClick={async () => {
                  const res = await fetch(`${getApiBase()}/api/business-pro/sample-invoice-pdf`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ seller_name: projName, buyer_name: "Sample Customer" }),
                  });
                  const blob = await res.blob();
                  const a = document.createElement("a");
                  a.href = URL.createObjectURL(blob);
                  a.download = "sample_invoice.pdf";
                  a.click();
                }}
                className="px-4 py-2 rounded-lg border font-semibold inline-flex items-center gap-1"
              >
                <FileText className="h-3.5 w-3.5" /> Sample Invoice PDF
              </button>
            </div>
          </div>

          {proRes && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
              <div className="card-surface rounded-xl p-4 space-y-1">
                <h3 className="font-bold text-sm">P&L + Balance Sheet Identity</h3>
                <p>Gross Profit: <strong>₹{proRes.profit_and_loss.gross_profit_inr.toLocaleString("en-IN")}</strong></p>
                <p>Net Profit: <strong>₹{proRes.profit_and_loss.net_profit_inr.toLocaleString("en-IN")}</strong></p>
                <p>Assets = Liabilities + Equity: <strong>{proRes.balance_sheet.accounting_identity_balanced ? "BALANCED" : "CHECK"}</strong></p>
                {gstOut && <p className="pt-1 text-slate-500">GST (18% ref): ₹{gstOut.total_gst_inr.toLocaleString("en-IN")} ({gstOut.disclaimer})</p>}
              </div>
              {scenRes && (
                <div className="card-surface rounded-xl p-4 space-y-1">
                  <h3 className="font-bold text-sm">3-Scenario Stress Test</h3>
                  {(scenRes.scenarios || []).map((s: any, idx: number) => (
                    <div key={idx} className="flex justify-between border-b border-slate-100 dark:border-slate-800 py-1">
                      <span>{s.scenario}</span>
                      <strong>Net: ₹{s.net_after_emi_inr.toLocaleString("en-IN")}</strong>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
