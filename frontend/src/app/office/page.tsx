"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { t } from "@/lib/i18n";
import { useApp } from "@/context/AppContext";
import { apiFetch, getApiBase, getStoredToken } from "@/lib/api";

const base = "/api/v5";
type Doc = {id?:number;version?:number;updated_at?:string; title:string; doc_kind:string; content_json:{markdown?:string;grid?:string[][]}; permission?:string};
const blank:Doc = {title:"", doc_kind:"WORD_DOC", content_json:{}};
const tabs = ["Editor","Access","Redact PDF","Jobs","Check a claim","Version history"];

async function download(path:string, filename:string, body?:FormData) {
  const token = getStoredToken();
  const response = await fetch(getApiBase()+base+path, {
    method:body ? "POST":"GET", body, credentials:"include",
    headers:token ? {Authorization:"Bearer "+token} : {},
  });
  if (!response.ok) throw new Error("Download failed. Check the file and your access.");
  const link = document.createElement("a");
  link.href = URL.createObjectURL(await response.blob());
  link.download = filename;
  link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),30000);
}

export default function Office() {
  const {user,loading} = useApp();
  if (loading) return <p>Loading…</p>;
  return user ? <Workspace key={user.email}/> : <Link href="/login">Sign in to open your office</Link>;
}

function Workspace(){
  const {lang}=useApp();
  const [tab,select] = useState(tabs[0]);
  const [query,search]=useState("");
  const [filter,changeFilter]=useState("");
  const [docs,setDocs] = useState<Doc[]>([]);
  const [doc,setDoc] = useState(blank);
  const [shares,setShares] = useState<{id:number; resource_id:number;resource_type:string;target_email:string;is_revoked:boolean}[]>([]);
  const [jobs,setJobs] = useState<{job_uuid:string;job_type:string;status:string;progress_pct:number;attempts:number}[]>([]);
  const [message,show] = useState("");
  const [busy,setBusy] = useState(false);
  const [versions,setVersions] = useState<{id:number;version_number:number;title:string;doc_kind:string;change_summary?:string;sha256:string;created_at:string;content_json:any}[]>([]);
  const [versionDocId,setVersionDocId] = useState<number | "">("");
  const [compareLeft,setCompareLeft] = useState<number | "">("");
  const [compareRight,setCompareRight] = useState<number | "">("");
  const [versionDiff,setVersionDiff] = useState<any>(null);
  const [versionInfo,setVersionInfo] = useState("");
  const sheet = doc.doc_kind==="SPREADSHEET";
  const grid = doc.content_json.grid ?? [["","",""],["","",""],["","",""]];
  const readOnly = doc.permission==="READ_ONLY";
  const post = (path:string,data={})=>apiFetch(base+path,{method:"POST",body:JSON.stringify(data)});
  async function load(){
    const [documents,access,history] = await Promise.all(["/workspace-docs","/shares","/jobs"].map(p=>apiFetch(base+p)));
    setDocs(documents); setShares(access); setJobs(history);
    return documents as Doc[];
  }
  async function loadVersions(docId:number | "") {
    if(!docId){setVersions([]);setVersionDiff(null);return;}
    const res = await apiFetch(`/api/v6/documents/workspace/${docId}/versions`);
    const list = res.versions || [];
    setVersions(list);
    setVersionDocId(docId);
    setVersionDiff(null);
    setVersionInfo("");
    if(list.length>=2){
      setCompareLeft(list[1].version_number);
      setCompareRight(list[0].version_number);
    }else if(list.length===1){
      setCompareLeft(list[0].version_number);
      setCompareRight(list[0].version_number);
    }else{
      setCompareLeft("");setCompareRight("");
    }
  }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(()=>{load().then(list=>{if(list.length && !versionDocId)setVersionDocId(list[0].id!)}).catch(e=>show(e.message))},[]);
  async function openVersionsTab(){
    select(tabs[5]);show("");setVersionInfo("");
    const chosen = doc.id || versionDocId || docs.find(d=>!d.permission||d.permission==="OWNER")?.id;
    if(chosen){try{await loadVersions(chosen)}catch(e){show(e instanceof Error?e.message:"Could not load versions")}}
  }
  async function run(action:()=>Promise<unknown>){
    setBusy(true);show("");
    try {await action()} catch(e){show(e instanceof Error?e.message:"Please try again.")}
    finally{setBusy(false)}
  }
  function changeGrid(next:string[][]){setDoc({...doc,content_json:{grid:next}});show("")}
  return <div className="office space-y-5">
    <header><p className="text-xs font-bold uppercase tracking-widest text-teal-700 dark:text-teal-300">{t(lang,"nav_documents")}</p>
      <h1 className="text-3xl font-semibold tracking-tight mt-1">{t(lang,"office")}</h1></header>
    <nav className="flex flex-wrap gap-2">{tabs.map((name,index)=><button key={name} disabled={busy} aria-pressed={name===tab} onClick={()=>{if(index===5){openVersionsTab()}else{select(name);show("")}}}>{index===5?name:t(lang,["editor","access","redact_pdf","jobs","claim"][index])}</button>)}</nav>
    <fieldset disabled={busy} className="min-w-0">
    {tab===tabs[0] && <div className="grid grid-cols-1 gap-5 md:grid-cols-[13rem_minmax(0,1fr)]">
      <aside className="space-y-2"><button onClick={()=>{setDoc(blank);show("")}}>+ {t(lang,"new_doc")}</button>
      <input type="search" placeholder={t(lang,"find_file")} aria-label={t(lang,"find_file")} value={query} onChange={e=>search(e.target.value)}/>
      <select value={filter} onChange={e=>changeFilter(e.target.value)} aria-label="Filter documents"><option value="">{t(lang,"all_files")}</option><option value="WORD_DOC">{t(lang,"nav_documents")}</option><option value="SPREADSHEET">Spreadsheets</option><option value="shared">{t(lang,"shared")}</option></select>
      {docs.filter(d=>d.title.toLowerCase().includes(query.toLowerCase())&&(!filter||(filter==="shared"?d.permission!=="OWNER":d.doc_kind===filter))).map(d=><button className="block w-full truncate text-start" key={d.id} aria-pressed={doc.id===d.id} onClick={()=>{setDoc(d);show("")}}>{d.title}</button>)}</aside>
      <section className="card-surface min-w-0 p-4 sm:p-5 space-y-4">
        {doc.id && <p className="text-xs text-[var(--text-muted)]">Version {doc.version} · {doc.permission||"OWNER"} {doc.updated_at && " · "+new Date(doc.updated_at).toLocaleString("en-IN")}</p>}
        <input aria-label={t(lang,"title_label")} placeholder={t(lang,"title_label")} value={doc.title} disabled={readOnly} onChange={e=>setDoc({...doc,title:e.target.value})}/>
        {!doc.id && <select aria-label="Document format" value={doc.doc_kind} onChange={e=>setDoc({...doc,doc_kind:e.target.value})}><option value="WORD_DOC">Text document</option><option value="SPREADSHEET">Spreadsheet</option></select>}
        {sheet ? <>
          <p className="text-xs">Use arithmetic or SUM, AVG, MIN and MAX. Example =SUM(A1:B1)</p>
          <div className="overflow-auto"><table><thead><tr><th/>{grid[0]?.map((_,i)=><th key={i}>{String.fromCharCode(65+i)}</th>)}</tr></thead>
          <tbody>{grid.map((row,r)=><tr key={r}><th>{r+1}</th>{row.map((cell,c)=><td key={c}>
            <input className="min-w-20" readOnly={readOnly} aria-label={String.fromCharCode(65+c)+(r+1)} value={cell} onChange={e=>changeGrid(grid.map((line,i)=>i===r?line.map((x,j)=>j===c?e.target.value:x):line))}/>
          </td>)}</tr>)}</tbody></table></div>
          <div className="flex flex-wrap gap-2"><button disabled={readOnly} onClick={()=>changeGrid([...grid,Array(grid[0]?.length||3).fill("")])}>+ Row</button>
          <button disabled={readOnly || grid[0]?.length>=26} onClick={()=>changeGrid(grid.map(r=>[...r,""]))}>+ Column</button>
          <button onClick={()=>run(async()=>show((await post("/spreadsheet/evaluate",{grid})).evaluated_grid.map((row:string[])=>row.join("   |   ")).join("\n")))}>Calculate</button></div>
        </> : <textarea rows={14} readOnly={readOnly} aria-label="Document text" placeholder="Write your document here. Markdown is supported." value={doc.content_json.markdown??""} onChange={e=>setDoc({...doc,content_json:{markdown:e.target.value}})}/>}
        <div className="flex flex-wrap gap-2">
        <button aria-pressed="true" disabled={readOnly||doc.title.trim().length<2} onClick={()=>run(async()=>{
          const saved=await apiFetch(base+"/workspace-docs"+(doc.id?"/"+doc.id:""),{method:doc.id?"PUT":"POST",body:JSON.stringify({...doc,content_json:sheet?{grid}:{markdown:doc.content_json.markdown??""}})});
          setDoc({...doc,...saved,updated_at:undefined}); setVersionDocId(saved.id); show("Saved version "+saved.version);await load();
        })}>{t(lang,"save_doc")}</button>
        {doc.id && <button onClick={()=>run(()=>download("/workspace-docs/"+doc.id+"/export",doc.title+(sheet?".csv":".docx")))}>Export saved {sheet?"CSV":"DOCX"}</button>}</div>
      </section>
    </div>}
    {tab===tabs[1] && <section className="card-surface min-w-0 p-4 sm:p-5 space-y-4">
      <h2>Manage access</h2>
      <form className="space-y-3" onSubmit={e=>{e.preventDefault();const data=new FormData(e.currentTarget);run(async()=>{
        const grant=await post("/shares",{...Object.fromEntries(data),resource_type:"WORKSPACE_DOC",resource_id:Number(data.get("resource_id"))});await load();show(grant.active?"Access granted.":"No active account matched. No access granted.");
      })}}>
        <select required aria-label="Saved document" name="resource_id">{docs.filter(d=>!d.permission||d.permission==="OWNER").map(d=><option key={d.id} value={d.id}>{d.title}</option>)}</select>
        <input required name="target_email" type="email" aria-label="Recipient email" placeholder="Recipient email"/>
        <select name="permission" aria-label="Permission"><option value="READ_ONLY">View</option><option value="EDIT">Edit</option></select><button>Share</button>
      </form>
      {shares.filter(s=>!s.is_revoked).map(s=><p key={s.id}>{s.target_email} · {s.resource_type} #{s.resource_id} <button onClick={()=>run(async()=>{await post("/shares/"+s.id+"/revoke");await load()})}>Revoke</button></p>)}
    </section>}
    {tab===tabs[2] && <form className="card-surface p-5 space-y-4" onSubmit={e=>{e.preventDefault();const data=new FormData(e.currentTarget);run(()=>download("/office/redact-pdf","redacted.pdf",data))}}>
      <h2>Redact a text PDF</h2><p>Up to 5 MB. Rebuilds extracted text and removes images and formatting. Check every page before sharing.</p>
      <input type="file" name="file" accept="application/pdf" required/><input name="custom_terms" aria-label="Words to remove" placeholder="Words to remove, separated by commas"/>
      <label className="block"><input type="checkbox" name="redact_contact" value="true"/> Also remove emails and phone numbers</label><button>Download redacted copy</button>
    </form>}
    {tab===tabs[3] && <section className="card-surface p-5 space-y-3">
      <button onClick={()=>run(async()=>{await post("/jobs",{job_type:"VERIFY_CATALOG_INTEGRITY"});await load()})}>Check catalog integrity</button>
      <button onClick={()=>run(load)}>Refresh</button>
      {jobs.map(j=><p key={j.job_uuid}>{j.job_type} · {j.status} · {j.progress_pct}% · Attempts {j.attempts} {["FAILED","PENDING","QUEUED"].includes(j.status)&&<button onClick={()=>run(async()=>{await post("/jobs/"+j.job_uuid+(j.status==="FAILED"?"/retry":"/cancel"));await load()})}>{j.status==="FAILED"?"Retry":"Cancel"}</button>}</p>)}
    </section>}
    {tab===tabs[5] && <section className="card-surface min-w-0 p-4 sm:p-5 space-y-4" data-testid="version-history-panel">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h2 className="font-semibold text-lg">Version history, comparison &amp; restore</h2>
          <p className="text-xs text-[var(--text-muted)]">Immutable snapshots are recorded whenever you save a workspace document. Compare any two versions or restore an earlier version as a new version.</p>
        </div>
        <div className="min-w-0">
          <label htmlFor="version-doc-select" className="block text-[11px] font-semibold">Document for version history</label>
          <select id="version-doc-select" aria-label="Document for version history" value={versionDocId} onChange={e=>run(async()=>{const id=e.target.value?Number(e.target.value):"";await loadVersions(id)})}>
            <option value="">Select saved document...</option>
            {docs.filter(d=>!d.permission||d.permission==="OWNER").map(d=><option key={d.id} value={d.id}>{d.title} (v{d.version})</option>)}
          </select>
        </div>
      </div>
      {!versionDocId ? <p className="text-sm text-[var(--text-muted)]">Select a saved owned document to view its version history.</p> : versions.length===0 ? <p className="text-sm text-[var(--text-muted)]">No versions recorded yet. Save the document to create the first snapshot.</p> : <>
        {versionInfo && <p role="status" className="text-xs text-emerald-700 dark:text-emerald-300">{versionInfo}</p>}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <div className="space-y-2">
            <h3 className="font-semibold text-sm">Saved versions ({versions.length})</h3>
            <ul className="space-y-2">
              {versions.map(v=><li key={v.id} className="rounded-lg border border-[var(--border-subtle)] p-2.5 text-xs space-y-1">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <strong>v{v.version_number} · {v.title}</strong>
                  <span className="text-[var(--text-muted)]">{new Date(v.created_at).toLocaleString("en-IN")}</span>
                </div>
                <p className="text-[var(--text-muted)]">{v.doc_kind} · {v.change_summary||"Snapshot"}</p>
                <p className="font-mono break-all">SHA-256: {v.sha256}</p>
                <button type="button" aria-label={`Restore version ${v.version_number}`} onClick={()=>run(async()=>{const restored=await apiFetch(`/api/v6/documents/workspace/${versionDocId}/versions/${v.version_number}/restore`,{method:"POST"});setDoc({...doc,...restored,content_json:restored.content_json||{},updated_at:undefined});setVersionInfo(`Restored version ${v.version_number} as new version ${restored.version}.`);await load();await loadVersions(versionDocId)})}>Restore v{v.version_number}</button>
              </li>)}
            </ul>
          </div>
          <div className="space-y-2">
            <h3 className="font-semibold text-sm">Compare versions</h3>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div><label htmlFor="compare-left" className="block font-semibold">From version</label><select id="compare-left" aria-label="From version" value={compareLeft} onChange={e=>setCompareLeft(e.target.value?Number(e.target.value):"")}>{versions.map(v=><option key={v.id} value={v.version_number}>v{v.version_number}</option>)}</select></div>
              <div><label htmlFor="compare-right" className="block font-semibold">To version</label><select id="compare-right" aria-label="To version" value={compareRight} onChange={e=>setCompareRight(e.target.value?Number(e.target.value):"")}>{versions.map(v=><option key={v.id} value={v.version_number}>v{v.version_number}</option>)}</select></div>
            </div>
            <button type="button" disabled={!compareLeft||!compareRight} onClick={()=>run(async()=>{const res=await apiFetch(`/api/v6/documents/workspace/${versionDocId}/versions/compare?left=${compareLeft}&right=${compareRight}`);setVersionDiff(res)})}>Compare versions</button>
            {versionDiff && <div className="space-y-2 text-xs" data-testid="version-diff-result">
              <p><strong>{versionDiff.changed?"Changes detected":"No content differences"}</strong> between v{versionDiff.left_version} and v{versionDiff.right_version}</p>
              <p className="font-mono break-all">v{versionDiff.left_version}: {versionDiff.left_sha256}</p>
              <p className="font-mono break-all">v{versionDiff.right_version}: {versionDiff.right_sha256}</p>
              {versionDiff.field_changes && Object.keys(versionDiff.field_changes).length>0 && <ul className="space-y-1">{Object.entries(versionDiff.field_changes).map(([key,change]:any)=><li key={key} className="rounded border border-[var(--border-subtle)] p-1.5 break-words"><strong>{key}</strong>: {JSON.stringify(change.from)} → {JSON.stringify(change.to)}</li>)}</ul>}
              {versionDiff.diff?.length>0 && <pre className="whitespace-pre-wrap rounded bg-slate-50 dark:bg-navy-900 p-2 overflow-auto max-h-64">{versionDiff.diff.join("\n")}</pre>}
            </div>}
          </div>
        </div>
      </>}
    </section>}
    {tab===tabs[4] && <form className="card-surface p-5 space-y-3" onSubmit={e=>{e.preventDefault();const data=new FormData(e.currentTarget);run(async()=>{const result=await post("/ai/validate-claim",Object.fromEntries(data));show([result.status,result.reason,result.excerpt,...result.supporting_sources].filter(Boolean).join("\n"))})}}>
      <textarea name="claim_text" aria-label="Claim" minLength={4} maxLength={2000} required placeholder="Enter a claim to check against the local catalog"/><button>Find evidence</button>
    </form>}
    </fieldset>
    <p role="status" className="whitespace-pre-wrap break-words">{busy?"Working…":message}</p>
  </div>;
}
