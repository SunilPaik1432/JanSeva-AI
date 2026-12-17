"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { CheckSquare, Package, Plus, ShoppingCart } from "lucide-react";
import { Records } from "./Records";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { MetricTile, PageHeader } from "@/components/ui/EnterpriseUI";

export default function SmallBusinessErpPage() {
  const router = useRouter();
  const { user, loading } = useApp();
  const [dash, setDash] = useState<any>(null);
  const [tasks, setTasks] = useState<any[]>([]);
  const [err, setErr] = useState<string | null>(null);

  const [purchase,setPurchase]=useState("");
  const [category,setCategory]=useState("");
  const [tax,setTax]=useState(0);
  const [sku, setSku] = useState("");
  const [prodName, setProdName] = useState("");
  const [qty, setQty] = useState(20);
  const [sellPrice, setSellPrice] = useState(60);

  const [selProdId, setSelProdId] = useState<number>(0);
  const [saleQty, setSaleQty] = useState(2);
  const [taskTitle, setTaskTitle] = useState("");

  const loadAll = useCallback(async () => {
    const [d, t] = await Promise.all([apiFetch("/api/v4/erp/dashboard"), apiFetch("/api/v4/erp/tasks-notes")]);
    setDash(d);
    setTasks(t);
    if (d?.products?.length && !selProdId) setSelProdId(d.products[0].id);
  }, [selProdId]);

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
      return;
    }
    if (user) loadAll().catch(e=>setErr(e.message));
  }, [user, loading, router, loadAll]);

  const addProduct = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr(null);
    try {await apiFetch("/api/v4/erp/products", {
      method: "POST",
      body: JSON.stringify({ sku, name: prodName, category, quantity: qty, purchase_price_inr: Number(purchase), selling_price_inr: sellPrice, reorder_threshold: 5 }),
    });
    await loadAll();setSku("");setProdName("");
    }catch(e){setErr(e instanceof Error?e.message:"Could not save product")}
  };

  const recordSale = async () => {
    if (!selProdId) return;
    setErr(null);
    try {
      const target = (dash?.products || []).find((p: any) => p.id === selProdId);
      if(!target)throw new Error("Choose an available product.");
      await apiFetch("/api/v4/erp/transactions", {
        method: "POST",
        body: JSON.stringify({ tx_type: "SALE", product_id: selProdId, quantity: saleQty, unit_price_inr: target.selling_price_inr, tax_percent: tax }),
      });
      await loadAll();
    } catch (e: any) {
      setErr(e?.message || "Sale failed");
    }
  };

  const addTask = async () => {
    await apiFetch("/api/v4/erp/tasks-notes", {
      method: "POST",
      body: JSON.stringify({ item_type: "TASK", title: taskTitle, priority: "HIGH" }),
    });
    setTasks(await apiFetch("/api/v4/erp/tasks-notes"));
  };

  if (loading || !user) return <div className="py-12 text-center text-sm">Loading Connected Business ERP...</div>;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Business overview"
        subtitle="Track sales, stock and spending across your business."
        icon={Package}
        badge="Business Suite"
      />

      {dash && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <MetricTile label="Total POS Sales" value={`₹${dash.kpis.total_sales_inr.toLocaleString("en-IN")}`} accent="emerald" />
          <MetricTile label="Inventory Valuation" value={`₹${dash.kpis.inventory_valuation_inr.toLocaleString("en-IN")}`} accent="navy" />
          <MetricTile label="Est. Monthly Payroll" value={`₹${dash.kpis.estimated_monthly_payroll_inr.toLocaleString("en-IN")}`} accent="teal" />
          <MetricTile label="Low-Stock Alerts" value={dash.kpis.low_stock_alerts.length} accent="amber" />
        </div>
      )}

      {dash && <>
        <div className="grid grid-cols-2 gap-4"><MetricTile label="Purchases" value={"₹"+dash.kpis.total_purchases_inr.toLocaleString("en-IN")} accent="navy"/><MetricTile label="Expenses" value={"₹"+dash.kpis.total_expenses_inr.toLocaleString("en-IN")} accent="amber"/></div>
        {dash.kpis.low_stock_alerts.length>0 && <p className="card-surface p-3 text-sm">Reorder soon · {dash.kpis.low_stock_alerts.join(", ")}</p>}
        <Records data={dash} reload={loadAll}/>
      </>}
      {err && <div className="rounded-lg border border-rose-300 bg-rose-50 text-rose-800 px-3 py-2 text-xs">{err}</div>}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <form onSubmit={addProduct} className="card-surface p-5 space-y-4 text-sm">
          <h2 className="font-bold text-sm inline-flex items-center gap-1.5"><Plus className="h-4 w-4 text-teal-600" /> Add inventory</h2>
          <div className="grid grid-cols-2 gap-2">
            <input required value={category} onChange={e=>setCategory(e.target.value)} placeholder="Category" className="border rounded p-2 bg-transparent"/>
            <input type="number" min="0" step="0.01" required value={purchase} onChange={e=>setPurchase(e.target.value)} placeholder="Unit cost" className="border rounded p-2 bg-transparent"/>
            <input required value={sku} onChange={(e) => setSku(e.target.value)} placeholder="SKU" className="border rounded p-2 bg-transparent" />
            <input required value={prodName} onChange={(e) => setProdName(e.target.value)} placeholder="Product Name" className="border rounded p-2 bg-transparent" />
            <input type="number" min={0} aria-label="Opening quantity" value={qty} onChange={(e) => setQty(Number(e.target.value))} placeholder="Opening Qty" className="border rounded p-2 bg-transparent" />
            <input type="number" min={0} step="0.01" aria-label="Selling price" value={sellPrice} onChange={(e) => setSellPrice(Number(e.target.value))} placeholder="Unit Sell Price" className="border rounded p-2 bg-transparent" />
          </div>
          <button type="submit" className="px-4 py-2 rounded-lg bg-navy-900 text-white font-semibold">Add SKU to Inventory</button>
        </form>

        <div className="card-surface p-5 space-y-4 text-sm">
          <h2 className="font-bold text-sm inline-flex items-center gap-1.5"><ShoppingCart className="h-4 w-4 text-teal-600" /> Record a sale</h2>
          <div className="flex flex-wrap gap-2">
            <label>Tax (%) <input type="number" value={tax} min={0} max={50} className="border rounded p-2 bg-transparent w-16" onChange={e=>setTax(Number(e.target.value))}/></label>
            <select aria-label="Sale product" value={selProdId} onChange={(e) => setSelProdId(Number(e.target.value))} className="min-w-0 max-w-full flex-1 border rounded p-2 bg-transparent">
              {(dash?.products || []).map((p: any) => <option key={p.id} value={p.id}>{p.name} (Stock: {p.quantity})</option>)}
            </select>
            <input type="number" aria-label="Sale quantity" min="1" value={saleQty} onChange={(e) => setSaleQty(Number(e.target.value))} className="w-24 border rounded p-2 bg-transparent" />
            <button onClick={recordSale} disabled={!selProdId||saleQty<=0||tax<0||tax>50} className="px-4 py-2 rounded-lg bg-teal-600 text-white font-semibold disabled:opacity-50">Record Sale</button>
          </div>
          <div className="space-y-1.5 max-h-48 overflow-y-auto pt-2">
            {(dash?.transactions || []).map((tx: any) => (
              <div key={tx.id} className="rounded border border-[var(--border-subtle)] p-2 flex justify-between">
                <span>[{tx.tx_type}] Qty {tx.quantity}</span>
                <strong className="tabular-nums">₹{Number(tx.total_inr).toLocaleString("en-IN")}</strong>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="card-surface p-5 space-y-4 text-sm">
        <h2 className="font-bold text-sm inline-flex items-center gap-1.5"><CheckSquare className="h-4 w-4 text-teal-600" /> Task board</h2>
        <div className="flex gap-2">
          <input value={taskTitle} onChange={(e) => setTaskTitle(e.target.value)} className="flex-1 border rounded px-3 py-1.5 bg-transparent" />
          <button onClick={addTask} className="px-3 py-1.5 rounded bg-navy-900 text-white font-semibold">Add Task</button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-2">
          {tasks.map((t) => (
            <div key={t.id} className="rounded border border-[var(--border-subtle)] p-2.5 flex justify-between items-center">
              <span className={t.status === "DONE" ? "line-through text-[var(--text-muted)]" : "font-medium"}>{t.title}</span>
              {t.status !== "DONE" && (
                <button
                  onClick={async () => {
                    await apiFetch(`/api/v4/erp/tasks-notes/${t.id}?status_value=DONE`, { method: "PATCH" });
                    setTasks(await apiFetch("/api/v4/erp/tasks-notes"));
                  }}
                  className="text-teal-600 underline shrink-0 ml-2"
                >
                  Done
                </button>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
