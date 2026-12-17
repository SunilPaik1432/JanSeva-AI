"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { apiFetch, getApiBase } from "@/lib/api";
import { useApp } from "@/context/AppContext";

type Tool={name:string;description:string;parameters:object};

export default function Developer(){
  const {user,loading}=useApp();
  if (loading) return <p>Loading…</p>;
  if(!user) return <Link href="/login">Sign in to view the developer console</Link>;
  return <Tools key={user.email} admin={user.role==="admin"}/>;
}

function Tools({admin}:{admin:boolean}){
  const [registry,setRegistry]=useState<Tool[]>([]);
  const [query,search]=useState("");
  const [diagnostics,setDiagnostics]=useState("");
  const [error,setError]=useState("");
  useEffect(()=>{
    const controller=new AbortController();
    apiFetch("/api/v5/mcp/tools",{signal:controller.signal}).then(r=>setRegistry(r.tools))
      .catch(e=>{if(!controller.signal.aborted)setError(e.message)});
    return ()=>controller.abort();
  },[]);
  return <div className="space-y-5">
    <h1 className="text-2xl font-bold">Developer console</h1>
    <nav className="flex gap-3 flex-wrap text-sm font-semibold text-teal-800 dark:text-teal-200">
      <a href={getApiBase()+"/docs"} target="_blank" rel="noreferrer">API explorer ↗</a>
      <Link href="/security">API keys & SDKs</Link><Link href="/office">My jobs</Link>
      <Link href="/chat">Conversation traces</Link>{admin && <Link href="/admin">Evaluation lab</Link>}
    </nav>
    <section className="card-surface p-4">
      <button onClick={async()=>{try{
        const report=await apiFetch("/api/ai/router-metrics");
        setDiagnostics(report.router?.warm_model||"No warm model");
      }catch(e){setError(e instanceof Error?e.message:"Diagnostics unavailable")}}}>Check model status</button>
      <span className="ms-3 text-sm" role="status">{diagnostics}</span>
    </section>
    {error && <p role="alert">{error}</p>}
    <section className="card-surface p-5 space-y-3">
      <h2 className="font-semibold">MCP registry · {registry.length}</h2>
      <input type="search" aria-label="Find a tool" className="rounded-lg p-2 border bg-transparent w-full" placeholder="Find a tool by name or purpose" value={query} onChange={e=>search(e.target.value)}/>
      {registry.filter(tool=>(tool.name+" "+tool.description).toLowerCase().includes(query.toLowerCase())).map(tool=>
        <details key={tool.name} className="border-t border-[var(--border-subtle)] pt-3 break-words text-sm">
          <summary className="font-semibold cursor-pointer">{tool.name}</summary>
          <p className="py-2">{tool.description}</p><pre className="overflow-auto text-xs">{JSON.stringify(tool.parameters,null,2)}</pre>
        </details>)}
    </section>
  </div>;
}