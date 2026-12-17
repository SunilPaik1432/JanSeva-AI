"use client";

import React, { useEffect, useState } from "react";
import { ExternalLink, Plus, Sprout, Trash2 } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { InfoCallout, MetricTile, PageHeader } from "@/components/ui/EnterpriseUI";

export default function AgricultureCenterPage() {
  const { user } = useApp();
  const [cropName, setCropName] = useState("Soybean / Kharif");
  const [acres, setAcres] = useState(2.5);
  const [seedCost, setSeedCost] = useState(4500);
  const [fertCost, setFertCost] = useState(6500);
  const [laborCost, setLaborCost] = useState(9000);
  const [yieldQ, setYieldQ] = useState(18);
  const [priceQ, setPriceQ] = useState(4600);
  const [calcOut, setCalcOut] = useState<any>(null);
  const [agriSchemes, setAgriSchemes] = useState<any[]>([]);
  const [entryType,setEntryType]=useState("FARM_EXPENSE");
  const [entryDate,setEntryDate]=useState(()=>new Date().toLocaleDateString("sv-SE",{timeZone:"Asia/Kolkata"}));
  const [issue,setIssue]=useState("");
  const [comparisons,setComparisons]=useState<{crop:string;price:number;yield:number;net:number}[]>([]);
  const [entries, setEntries] = useState<any[]>([]);
  const year=entryDate.slice(0,4);
  const annual=entries.filter(e=>e.entry_date.startsWith(year));
  const total=(type:string)=>annual.reduce((sum,e)=>sum+(e.domain_type===type?e.amount_inr:0),0);
  const [entryTitle, setEntryTitle] = useState("");
  const [entryAmt, setEntryAmt] = useState(4500);

  useEffect(() => {
    apiFetch("/api/schemes/search?category=agriculture-farmers&page_size=12")
      .then((res) => setAgriSchemes(res.items || []))
      .catch(() => {});
    if(user)apiFetch("/api/v4/domains/entries").then(setEntries).catch(e=>setIssue(e.message));
  }, [user]);

  const computeProfit = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await apiFetch("/api/v4/domains/agri/profit", {
      method: "POST",
      body: JSON.stringify({
        crop_name: cropName,
        area_acres: acres,
        seed_cost_inr: seedCost,
        fertilizer_cost_inr: fertCost,
        irrigation_labor_cost_inr: laborCost,
        expected_yield_quintals: yieldQ,
        user_assumed_price_per_quintal_inr: priceQ,
      }),
    });
    setCalcOut(res);
    setComparisons(old=>[{crop:cropName,price:priceQ,yield:yieldQ,net:res.projected_net_surplus_inr},...old].slice(0,4));
  };

  const addFarmExpense = async () => {
    if (!user) return;
    await apiFetch("/api/v4/domains/entries", {
      method: "POST",
      body: JSON.stringify({
        domain_type: entryType,
        title: entryTitle,
        category: entryType==="FARM_EXPENSE"?"Crop Input":"Farm income",
        amount_inr: entryAmt,
        entry_date: entryDate,
      }),
    });
    setEntries(await apiFetch("/api/v4/domains/entries"));
  };

  const deleteEntry = async (id: number) => {
    await apiFetch(`/api/v4/domains/entries/${id}`, { method: "DELETE" });
    setEntries(await apiFetch("/api/v4/domains/entries"));
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Agriculture & Farmer Planning Center"
        subtitle="Verified central & state agricultural schemes, user-assumed seasonal crop profit estimator, and private farm expense tracker."
        icon={Sprout}
        badge="Farmer Suite"
      />

      <InfoCallout title="Official Mandi Prices & Soil Guidance Notice">
        JanSeva AI never invents market mandi rates or weather forecasts. Use user-entered price assumptions below and confirm live rates on{" "}
        <a href="https://www.enam.gov.in" target="_blank" rel="noreferrer" className="underline font-semibold">enam.gov.in</a>{" "}
        and Soil Health Cards on{" "}
        <a href="https://soilhealth.dac.gov.in" target="_blank" rel="noreferrer" className="underline font-semibold">soilhealth.dac.gov.in</a>.
      </InfoCallout>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <form onSubmit={computeProfit} className="card-surface p-5 space-y-3 text-xs">
          <h2 className="font-bold text-sm">Seasonal Crop Profit & Break-Even Planner</h2>
          <div className="grid grid-cols-2 gap-3">
            <div><label className="font-semibold">Crop</label><input value={cropName} onChange={(e) => setCropName(e.target.value)} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Area (Acres)</label><input type="number" step="0.1" value={acres} onChange={(e) => setAcres(Number(e.target.value))} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Seed Cost (₹)</label><input type="number" value={seedCost} onChange={(e) => setSeedCost(Number(e.target.value))} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Fertilizer Cost (₹)</label><input type="number" value={fertCost} onChange={(e) => setFertCost(Number(e.target.value))} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Irrigation & Labor (₹)</label><input type="number" value={laborCost} onChange={(e) => setLaborCost(Number(e.target.value))} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div><label className="font-semibold">Expected Yield (Quintals)</label><input type="number" value={yieldQ} onChange={(e) => setYieldQ(Number(e.target.value))} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
            <div className="col-span-2"><label className="font-semibold">Your Assumed Sale Price (₹ / Quintal)</label><input type="number" value={priceQ} onChange={(e) => setPriceQ(Number(e.target.value))} className="w-full border rounded p-2 mt-1 bg-transparent" /></div>
          </div>
          <button type="submit" className="px-4 py-2 rounded-lg bg-teal-600 text-white font-semibold">Calculate Crop Surplus</button>
          {calcOut && (
            <div className="grid grid-cols-2 gap-3 pt-2">
              <MetricTile label="Net Surplus (Est.)" value={`₹${calcOut.projected_net_surplus_inr.toLocaleString("en-IN")}`} accent="emerald" />
              <MetricTile label="Break-Even Price" value={`₹${calcOut.breakeven_price_per_quintal_inr}/Q`} accent="navy" />
            </div>
          )}
        </form>

        <div className="card-surface p-5 space-y-3 text-xs">
          <h2 className="font-bold text-sm">Farmer & irrigation references ({agriSchemes.length})</h2>
          <div className="space-y-2 max-h-80 overflow-y-auto">
            {agriSchemes.map((s) => (
              <div key={s.slug} className="rounded-lg border border-[var(--border-subtle)] p-3 flex justify-between items-start gap-2">
                <div>
                  <div className="font-bold">{s.short_name} · {s.verification_status}</div>
                  <p className="text-[var(--text-secondary)] mt-0.5">{s.benefit_summary}</p>
                </div>
                <a href={s.official_application_url || s.official_info_url} target="_blank" rel="noreferrer" className="text-teal-600 shrink-0 underline inline-flex items-center gap-1">
                  Portal <ExternalLink className="h-3 w-3" />
                </a>
              </div>
            ))}
          </div>
        </div>
      </div>

      {comparisons.length>1 && <section className="card-surface p-4 text-sm space-y-2"><h2 className="font-semibold">Compare recent estimates</h2>{comparisons.map((c,i)=><p key={i}>{c.crop} · {c.yield} quintals at ₹{c.price} · Net ₹{c.net.toLocaleString("en-IN")}</p>)}</section>}
      {user && (
        <div className="card-surface p-5 space-y-3 text-xs">
          <h2 className="font-bold text-sm">Farm ledger · {year}</h2>
          {issue && <p role="alert">{issue}</p>}
          <p className="text-sm">Income ₹{total("FARM_INCOME").toLocaleString("en-IN")} · Expenses ₹{total("FARM_EXPENSE").toLocaleString("en-IN")} · Net ₹{(total("FARM_INCOME")-total("FARM_EXPENSE")).toLocaleString("en-IN")}</p>
          <div className="flex flex-wrap gap-2">
            <select aria-label="Entry type" className="p-2 border rounded bg-[var(--bg-surface)]" value={entryType} onChange={e=>setEntryType(e.target.value)}><option value="FARM_EXPENSE">Expense</option><option value="FARM_INCOME">Income</option></select>
            <input aria-label="Entry date" type="date" className="p-2 border rounded bg-transparent" value={entryDate} onChange={e=>setEntryDate(e.target.value)}/>
          </div>
          <div className="flex flex-wrap gap-2">
            <input placeholder="Entry description" value={entryTitle} onChange={(e) => setEntryTitle(e.target.value)} className="flex-1 min-w-[180px] border rounded px-3 py-1.5 bg-transparent" />
            <input type="number" value={entryAmt} onChange={(e) => setEntryAmt(Number(e.target.value))} className="w-32 border rounded px-3 py-1.5 bg-transparent" />
            <button disabled={!entryDate||entryAmt<=0||entryTitle.trim().length<2} onClick={()=>{setIssue("");addFarmExpense().catch(e=>setIssue(e.message))}} className="px-3 py-1.5 rounded bg-navy-900 text-white font-semibold inline-flex items-center gap-1">
              <Plus className="h-3.5 w-3.5" /> {entryType==="FARM_EXPENSE"?"Add Expense":"Add Income"}
            </button>
          </div>
          <div className="space-y-1.5">
            {annual.filter(e=>e.domain_type===entryType).map((en) => (
              <div key={en.id} className="rounded border border-[var(--border-subtle)] p-2 flex justify-between items-center">
                <span><strong>{en.title}</strong> ({en.entry_date}) — ₹{Number(en.amount_inr).toLocaleString("en-IN")}</span>
                <button onClick={() => deleteEntry(en.id)} aria-label="Delete farm entry" className="text-rose-600 p-1"><Trash2 className="h-3.5 w-3.5" /></button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
