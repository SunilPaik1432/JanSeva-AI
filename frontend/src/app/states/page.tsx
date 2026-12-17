"use client";

import React, { useEffect, useState } from "react";
import { ExternalLink, Globe, PhoneCall, ShieldCheck } from "lucide-react";
import { apiFetch } from "@/lib/api";

export default function StatesDirectoryPage() {
  const [data, setData] = useState<any>(null);
  const [filterType, setFilterType] = useState<"ALL" | "State" | "Union Territory">("ALL");
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiFetch("/api/states-directory")
      .then(setData)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="py-12 text-center text-sm text-slate-500">Loading All-India Directory...</div>;

  const list = (data?.jurisdictions || []).filter((j: any) => {
    if (filterType !== "ALL" && j.type !== filterType) return false;
    if (query.trim() && !j.name.toLowerCase().includes(query.trim().toLowerCase())) return false;
    return true;
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold inline-flex items-center gap-2">
            <Globe className="h-6 w-6 text-teal-600" /> All-India States & Union Territories Directory
          </h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Official portals for {data?.total_states || 28} States & {data?.total_union_territories || 8} Union Territories. Central catalog schemes: {data?.central_catalog_count || 0}.
          </p>
        </div>
        <div className="flex gap-2">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Filter State or UT..."
            className="rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-1.5 text-sm"
          />
          <select
            value={filterType}
            onChange={(e) => setFilterType(e.target.value as any)}
            className="rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-2.5 py-1.5 text-sm"
          >
            <option value="ALL">All ({data?.jurisdictions?.length || 36})</option>
            <option value="State">States (28)</option>
            <option value="Union Territory">UTs (8)</option>
          </select>
        </div>
      </div>

      <div className="rounded-xl bg-teal-50 dark:bg-navy-900 border border-teal-200 dark:border-teal-800 p-3 text-xs text-teal-900 dark:text-teal-200">
        <strong>Coverage Transparency:</strong> Maharashtra has curated state scheme coverage in addition to all Central schemes. Other States & UTs display Central catalog applicability plus direct official State/UT portal links so no regional rules are fabricated.
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {list.map((st: any) => (
          <div key={st.code} className="card-surface rounded-xl p-4 flex flex-col justify-between gap-3">
            <div className="space-y-1.5">
              <div className="flex items-center justify-between gap-2">
                <h2 className="font-bold text-base">{st.name}</h2>
                <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${st.coverage === "PRIMARY_CURATED" ? "bg-emerald-100 text-emerald-800" : "bg-slate-100 text-slate-700"}`}>
                  {st.type} • {st.code}
                </span>
              </div>
              <p className="text-xs text-slate-600 dark:text-slate-400">{st.notes}</p>
              <div className="text-xs text-slate-500 pt-1">
                Central Schemes: <strong>{st.central_applicable_count}</strong> • Curated State Schemes: <strong>{st.state_specific_catalog_count}</strong>
              </div>
            </div>
            <div className="flex flex-wrap gap-2 pt-2 border-t border-slate-100 dark:border-slate-800 text-xs">
              <a href={st.portal} target="_blank" rel="noreferrer" className="text-teal-600 font-semibold inline-flex items-center gap-1 hover:underline">
                State Portal <ExternalLink className="h-3 w-3" />
              </a>
              <a href={st.services_portal} target="_blank" rel="noreferrer" className="text-navy-700 dark:text-slate-300 font-semibold inline-flex items-center gap-1 hover:underline">
                Citizen Services <ExternalLink className="h-3 w-3" />
              </a>
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold text-base inline-flex items-center gap-2">
            <PhoneCall className="h-4 w-4 text-teal-600" /> Verified National & Cyber Helplines
          </h2>
          <div className="space-y-2">
            {(data?.helplines || []).map((h: any, idx: number) => (
              <div key={idx} className="rounded-lg border border-slate-200 dark:border-slate-800 p-3 text-xs flex justify-between items-start gap-2">
                <div>
                  <p className="font-bold">{h.name} <span className="text-teal-600">({h.number})</span></p>
                  <p className="text-slate-500">{h.notes}</p>
                </div>
                <a href={h.portal} target="_blank" rel="noreferrer" className="text-teal-600 shrink-0 underline">Portal</a>
              </div>
            ))}
          </div>
        </div>

        <div className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold text-base inline-flex items-center gap-2">
            <ShieldCheck className="h-4 w-4 text-teal-600" /> Official Open Data, Union Budget & Policy Portals
          </h2>
          <p className="text-xs text-slate-500">{data?.open_data_budget?.disclaimer}</p>
          <div className="space-y-2">
            {(data?.open_data_budget?.portals || []).map((p: any, idx: number) => (
              <div key={idx} className="rounded-lg border border-slate-200 dark:border-slate-800 p-3 text-xs flex justify-between items-center gap-2">
                <div>
                  <p className="font-bold">{p.title}</p>
                  <p className="text-slate-500">{p.authority} • {p.category}</p>
                </div>
                <a href={p.url} target="_blank" rel="noreferrer" className="text-teal-600 font-semibold inline-flex items-center gap-1 hover:underline shrink-0">
                  Open <ExternalLink className="h-3 w-3" />
                </a>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
