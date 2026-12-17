import { FormEvent, useState } from "react";
import Link from "next/link";
import { apiFetch } from "@/lib/api";

const views = {
  Inventory:["products","sku","name","quantity","selling_price_inr"],
  Sales:["transactions","created_at","quantity","total_inr","notes"],
  Purchases:["transactions","created_at","quantity","total_inr","notes"],
  Expenses:["transactions","created_at","notes","total_inr"],
  Customers:["parties","name","balance_inr"],
  Suppliers:["parties","name","balance_inr"],
  Employees:["employees","name","role_title","attendance_days","leave_days","monthly_salary_inr"],
  Assets:["assets","asset_name","method","purchase_cost_inr","annual_depreciation_estimate_inr"],
};
type View=keyof typeof views;
const tx:Partial<Record<View,string>>={Sales:"SALE",Purchases:"PURCHASE",Expenses:"EXPENSE"};
const party:Partial<Record<View,string>>={Customers:"CUSTOMER",Suppliers:"SUPPLIER"};
const money=new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR"});
type Row=Record<string,string|number>;

export function Records({data,reload}:{data:Record<string,Row[]>;reload:()=>Promise<void>}){
  const [view,setView]=useState<View>("Inventory");
  const [query,search]=useState("");
  const [page,go]=useState(0);
  const [feedback,show]=useState("");
  const [busy,setBusy]=useState(false);
  const [resource,...fields]=views[view];
  const rows=data[resource].filter(r=>(!tx[view]||r.tx_type===tx[view])&&(!party[view]||r.party_type===party[view])&&fields.some(f=>String(r[f]??"").toLowerCase().includes(query.toLowerCase())));
  const offset=page*8;
  async function create(event:FormEvent<HTMLFormElement>){
    event.preventDefault();
    const form=event.currentTarget;
    const values=Object.fromEntries(new FormData(form));
    if(!values.party_id)delete values.party_id;
    setBusy(true);show("");
    try{
      await apiFetch("/api/v4/erp/"+resource,{method:"POST",body:JSON.stringify({...values,party_type:party[view],tx_type:tx[view]})});
      form.reset();go(0);search("");show("Saved.");
      try{await reload()}catch{show("Saved. Refresh to reload records.")}
    }catch(e){show(e instanceof Error?e.message:"Could not save")}
    finally{setBusy(false)}
  }
  const amount=(name:string,label:string,min=0,max?:number,step=0.01)=><label>{label}<input type="number" required name={name} min={min} max={max} step={step}/></label>;
  return <section className="office card-surface p-4 sm:p-5 min-w-0 space-y-4">
    <nav className="flex flex-wrap gap-2">{(Object.keys(views) as View[]).map(k=>
      <button type="button" key={k} disabled={busy} aria-pressed={view===k} onClick={()=>{setView(k);go(0);search("");show("")}}>{k}</button>)}
      <Link href="/business" className="self-center text-sm font-semibold underline">Accounting & reports</Link>
    </nav>
    <div className="flex flex-wrap items-center gap-3">
      <h2 className="me-auto">{view} · {rows.length}</h2>
      <div><input aria-label="Filter records" type="search" placeholder="Search records" value={query} onChange={e=>{search(e.target.value);go(0)}}/></div>
    </div>
    {resource==="transactions" && <p className="text-sm">Filtered from the 30 most recent transactions.</p>}
    {view!=="Inventory" && <details key={view} className="p-3 bg-[var(--bg-surface-muted)] rounded-xl text-sm">
      <summary className="cursor-pointer font-semibold">Add record</summary>
      <form className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-3 items-end" onSubmit={create}>
        {tx[view] && <>
          {view!=="Expenses" && <label>Product<select required name="product_id"><option value="">Choose product</option>{data.products.map(p=><option key={p.id} value={p.id}>{p.name}</option>)}</select></label>}
          {view!=="Expenses" && <label>{view==="Sales"?"Customer":"Supplier"}<select name="party_id"><option value="">No party</option>{data.parties.filter(p=>p.party_type===(view==="Sales"?"CUSTOMER":"SUPPLIER")).map(p=><option key={p.id} value={p.id}>{p.name}</option>)}</select></label>}
          {amount("quantity","Quantity",0.001,undefined,0.001)}
          {amount("unit_price_inr","Unit price (₹)")}
          {amount("tax_percent","Tax (%)",0,50)}
          <label>Notes<input name="notes" maxLength={200}/></label>
        </>}
        {(party[view]||view==="Employees") && <label>Name<input required name="name" maxLength={180}/></label>}
        {view==="Employees" && <>
          <label>Role<input required name="role_title"/></label><label>Joining date<input required type="date" name="joining_date"/></label>
          {amount("monthly_salary_inr","Monthly salary (₹)")}{amount("attendance_days","Attendance",0,31,1)}{amount("leave_days","Leave",0,31,1)}
        </>}
        {view==="Assets" && <>
          <label>Asset<input required name="asset_name"/></label><label>Purchase date<input required type="date" name="purchase_date"/></label>
          {amount("purchase_cost_inr","Cost (₹)",0.01)}{amount("useful_life_years","Useful life in years",1,50,1)}
          {amount("residual_value_inr","Residual value (₹)")}<label>Method<select name="depreciation_method"><option>SLM</option><option>WDV</option></select></label>
        </>}
        <button disabled={busy}>Save record</button>
      </form>
    </details>}
    <p role="status">{feedback}</p>
    <div className="overflow-x-auto"><table className="w-full text-sm text-start">
      <thead className="bg-[var(--bg-surface-muted)]"><tr>{fields.map(f=><th className="text-start capitalize p-3" key={f}>{f.replaceAll("_"," ")}</th>)}</tr></thead>
      <tbody>{rows.slice(offset,offset+8).map(row=><tr key={row.id} className="border-b border-[var(--border-subtle)]">{fields.map(f=><td key={f} className="p-3 tabular-nums">{f.endsWith("_inr")?money.format(Number(row[f])):f==="created_at"?new Date(row[f]).toLocaleDateString("en-IN"):row[f]??"—"}</td>)}</tr>)}</tbody>
    </table></div>
    {!rows.length && <p className="text-sm">{query?"No matching records.":"No records to show."}</p>}
    {rows.length>8 && <div className="flex items-center justify-end gap-2"><button disabled={!page} onClick={()=>go(page-1)}>Previous</button>{page+1}<button disabled={offset+8>=rows.length} onClick={()=>go(page+1)}>Next</button></div>}
  </section>;
}