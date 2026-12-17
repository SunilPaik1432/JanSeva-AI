"use client";

import React, { useState } from "react";
import { Home, Sun, Wallet } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { InfoCallout, MetricTile, PageHeader } from "@/components/ui/EnterpriseUI";

export default function FinanceUtilitiesPage() {
  const { user } = useApp();
  const [stmtText, setStmtText] = useState("2026-12-01 CR Bakery Sales Deposit 32000\n2026-12-02 DR Electricity Utility Bill 2450\n2026-12-05 DR Raw Material Inventory 11500");
  const [stmtOut, setStmtOut] = useState<any>(null);

  const [solarKw, setSolarKw] = useState(3);
  const [monthlyUnits, setMonthlyUnits] = useState(320);
  const [tariff, setTariff] = useState(8.5);
  const [solarOut, setSolarOut] = useState<any>(null);

  const [rentMonthly, setRentMonthly] = useState(14000);
  const [propPrice, setPropPrice] = useState(3200000);
  const [years, setYears] = useState(10);
  const [rbOut, setRbOut] = useState<any>(null);

  const analyzeStmt = async () => {
    if (!user) return;
    setStmtOut(await apiFetch("/api/v4/domains/bank/analyze-statement", { method: "POST", body: JSON.stringify({ raw_text: stmtText }) }));
  };

  const runSolar = async () => {
    setSolarOut(await apiFetch("/api/v4/domains/calculator", { method: "POST", body: JSON.stringify({ calc_kind: "solar_rooftop", params: { solar_capacity_kw: solarKw, monthly_units_kwh: monthlyUnits, tariff_per_kwh_inr: tariff } }) }));
  };

  const runRentBuy = async () => {
    setRbOut(await apiFetch("/api/v4/domains/calculator", { method: "POST", body: JSON.stringify({ calc_kind: "rent_vs_buy", params: { monthly_rent_inr: rentMonthly, property_price_inr: propPrice, years } }) }));
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Finance & utilities"
        subtitle="Local privacy-first statement classification (zero bank credentials/OTPs), PM Surya Ghar rooftop solar payback, and rent-vs-buy modeling."
        icon={Wallet}
        badge="Finance & Utilities"
      />

      <Calculators />
      <InfoCallout title="Statement privacy">
        Statement lines are redacted and parsed locally inside your authenticated session without storing bank passwords, PINs, or OTPs. Verify statutory tax rules directly on <a href="https://www.incometax.gov.in" target="_blank" rel="noreferrer" className="underline font-semibold">incometax.gov.in</a> & <a href="https://www.gst.gov.in" target="_blank" rel="noreferrer" className="underline font-semibold">gst.gov.in</a>.
      </InfoCallout>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card-surface p-5 space-y-3 text-xs">
          <h2 className="font-bold text-sm inline-flex items-center gap-1.5"><Sun className="h-4 w-4 text-teal-600" /> PM Surya Ghar Solar & Electricity Estimator</h2>
          <div className="grid grid-cols-3 gap-2">
            <div><label className="font-semibold">System (kW)</label><input type="number" step="0.5" min="1" max="10" value={solarKw} onChange={(e) => setSolarKw(Number(e.target.value))} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Usage (kWh/mo)</label><input type="number" value={monthlyUnits} onChange={(e) => setMonthlyUnits(Number(e.target.value))} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Tariff (₹/kWh)</label><input type="number" step="0.5" value={tariff} onChange={(e) => setTariff(Number(e.target.value))} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
          </div>
          <button onClick={runSolar} className="px-4 py-2 rounded-lg bg-teal-600 text-white font-semibold">Calculate Verified Solar Subsidy</button>
          {solarOut && (
            <div className="grid grid-cols-2 gap-3 pt-2">
              <MetricTile label="Verified CFA Subsidy" value={`₹${solarOut.verified_pmsuryaghar_subsidy_inr.toLocaleString("en-IN")}`} accent="emerald" />
              <MetricTile label="Est. Payback Period" value={solarOut.estimated_payback_years ? `${solarOut.estimated_payback_years} yrs` : "N/A"} accent="navy" />
            </div>
          )}
        </div>

        <div className="card-surface p-5 space-y-3 text-xs">
          <h2 className="font-bold text-sm inline-flex items-center gap-1.5"><Home className="h-4 w-4 text-teal-600" /> Housing Rent vs. Buy Outflow Comparison</h2>
          <div className="grid grid-cols-3 gap-2">
            <div><label className="font-semibold">Monthly Rent (₹)</label><input type="number" value={rentMonthly} onChange={(e) => setRentMonthly(Number(e.target.value))} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Home Price (₹)</label><input type="number" value={propPrice} onChange={(e) => setPropPrice(Number(e.target.value))} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Horizon (Years)</label><input type="number" value={years} onChange={(e) => setYears(Number(e.target.value))} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
          </div>
          <button onClick={runRentBuy} className="px-4 py-2 rounded-lg bg-navy-900 text-white font-semibold">Compare Housing Outflow</button>
          {rbOut && (
            <div className="grid grid-cols-2 gap-3 pt-2">
              <MetricTile label="Total Rent Outflow" value={`₹${rbOut.estimated_total_rent_outflow_inr.toLocaleString("en-IN")}`} accent="amber" />
              <MetricTile label="Est. Monthly EMI" value={`₹${rbOut.estimated_monthly_emi_inr.toLocaleString("en-IN")}`} accent="navy" />
            </div>
          )}
        </div>
      </div>

      <div className="card-surface p-5 space-y-3 text-xs">
        <h2 className="font-bold text-sm">Local Bank Statement Categorizer (Zero External Bank Link)</h2>
        {!user ? (
          <p className="text-[var(--text-secondary)]">Sign in or try Demo Citizen to analyze synthetic statement lines privately.</p>
        ) : (
          <>
            <textarea value={stmtText} onChange={(e) => setStmtText(e.target.value)} rows={4} className="w-full border rounded p-2.5 bg-transparent font-mono" />
            <button onClick={analyzeStmt} className="px-4 py-2 rounded-lg bg-teal-600 text-white font-semibold">Categorize Locally</button>
            {stmtOut && (
              <div className="grid grid-cols-1 md:grid-cols-3 gap-3 pt-2">
                <MetricTile label="Total Credits" value={`₹${stmtOut.total_credits_inr.toLocaleString("en-IN")}`} accent="emerald" />
                <MetricTile label="Total Debits" value={`₹${stmtOut.total_debits_inr.toLocaleString("en-IN")}`} accent="amber" />
                <MetricTile label="Net Cash Flow" value={`₹${stmtOut.net_cashflow_inr.toLocaleString("en-IN")}`} accent="navy" />
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}

const calculators = {
  "tax-compare": ["annual_gross_income_inr","deductions_80c_80d_inr","hra_or_home_loan_deduction_inr"],
  gst: ["amount_inr","gst_rate_percent"],
  deposits: ["principal_or_monthly_inr","annual_rate_percent","months"],
  "debt-prepayment": ["outstanding_inr","annual_rate_percent","monthly_emi_inr","extra_monthly_inr"],
};
type Calculator = keyof typeof calculators;
const labels:Record<Calculator,string> = {"tax-compare":"Income tax · FY 2025–26",gst:"GST",deposits:"Savings","debt-prepayment":"Loan prepayment"};

function Results({data}:{data:Record<string,unknown>}){
  return <dl className="space-y-2 text-sm">{Object.entries(data).map(([key,value])=>
    <div key={key} className="border-b border-[var(--border-subtle)] py-2">
      <dt className="capitalize text-[var(--text-muted)]">{key.replaceAll("_"," ")}</dt>
      <dd>{value && typeof value==="object" ? <Results data={value as Record<string,unknown>}/> : typeof value==="number" && key.endsWith("_inr") ? new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR"}).format(value) : String(value??"—")}</dd>
    </div>)}</dl>;
}

function Calculators(){
  const [kind,choose]=useState<Calculator>("gst");
  const [result,setResult]=useState({});
  const [busy,setBusy]=useState(false);
  return <section className="office card-surface p-5 space-y-4">
    <h2>Financial calculators</h2>
    <p className="text-sm text-[var(--text-muted)]">Estimates in INR · <time suppressHydrationWarning>{new Date().toLocaleDateString("en-IN",{timeZone:"Asia/Kolkata"})}</time>. Enter annual rates as percentages. Results depend on your inputs.</p>
    <div className="flex flex-wrap gap-2">{(Object.keys(labels) as Calculator[]).map(k=>
      <button key={k} disabled={busy} aria-pressed={k===kind} onClick={()=>{choose(k);setResult({})}}>{labels[k]}</button>)}</div>
    <form key={kind} className="grid gap-4 sm:grid-cols-2 items-end text-sm" onSubmit={async e=>{
      e.preventDefault();
      const payload=Object.fromEntries(new FormData(e.currentTarget));
      setBusy(true);
      try{setResult(await apiFetch("/api/v5/finance/"+kind,{method:"POST",body:JSON.stringify(payload)}))}
      catch(error){setResult({error:error instanceof Error?error.message:"Check your inputs."})}
      finally{setBusy(false)}
    }}>
      {kind==="deposits" && <label>Deposit type<select name="calc_kind"><option>FD</option><option>RD</option><option>SIMPLE_INTEREST</option><option>COMPOUND_INTEREST</option></select></label>}
      {calculators[kind].map(field=><label className="capitalize" key={field}>{field.replaceAll("_"," ")}
        <input name={field} type="number" min="0" step={field==="months"?"1":"0.01"} required defaultValue={field==="gst_rate_percent"?18:undefined}/></label>)}
      {kind==="gst" && <div className="flex gap-3"><label><input name="is_inclusive" value="true" type="checkbox"/> Includes GST</label><label><input name="is_interstate" value="true" type="checkbox"/> Interstate</label></div>}
      {kind==="tax-compare" && <label>Employment<select name="is_salaried"><option value="true">Salaried</option><option value="false">Other</option></select></label>}
      <button disabled={busy}>Calculate estimate</button>
    </form>
    {kind==="deposits" && <small>Quarterly compounding for FD and RD. RD assumes monthly contributions.</small>}
    <div aria-live="polite"><Results data={result}/></div>
  </section>;
}