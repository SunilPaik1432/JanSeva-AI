"use client";

import React, { useEffect, useState } from "react";
import { GitBranch, Network, Search, ShieldAlert } from "lucide-react";
import { apiFetch } from "@/lib/api";

export default function KnowledgeGraphPage() {
  const [query, setQuery] = useState("");
  const [entityType, setEntityType] = useState("");
  const [graph, setGraph] = useState<any>({ nodes: [], edges: [] });
  const [schemes, setSchemes] = useState<any[]>([]);
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [conflictResult, setConflictResult] = useState<any>(null);

  const loadGraph = async (qStr = query, eType = entityType) => {
    const params = new URLSearchParams();
    if (qStr.trim()) params.set("q", qStr.trim());
    if (eType) params.set("entity_type", eType);
    const res = await apiFetch(`/api/knowledge-graph?${params.toString()}`);
    setGraph(res);
  };

  useEffect(() => {
    apiFetch("/api/knowledge-graph").then(setGraph).catch(() => {});
    apiFetch("/api/schemes?page_size=40").then((res) => setSchemes(res.items || []));
  }, []);

  const toggleScheme = (id: number) => {
    setSelectedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id].slice(-5)));
  };

  const analyzeConflicts = async () => {
    if (selectedIds.length === 0) return;
    const res = await apiFetch("/api/knowledge-graph/conflicts", {
      method: "POST",
      body: JSON.stringify({ scheme_ids: selectedIds }),
    });
    setConflictResult(res);
  };

  const nodeMap: Record<number, any> = {};
  for (const n of graph.nodes || []) nodeMap[n.id] = n;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold inline-flex items-center gap-2">
          <Network className="h-6 w-6 text-teal-600" /> Government Knowledge Graph & Scheme Dependency Explorer
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          Source-linked entities connecting government schemes, administering ministries, applicable jurisdictions, and document requirements.
        </p>
      </div>

      <div className="card-surface rounded-xl p-4 flex flex-wrap gap-3 items-center">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search node (e.g. MUDRA, Maharashtra, MSME, Aadhaar)..."
          className="flex-1 min-w-[220px] rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm"
        />
        <select
          value={entityType}
          onChange={(e) => setEntityType(e.target.value)}
          className="rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm"
        >
          <option value="">All Entity Types</option>
          <option value="scheme">Schemes</option>
          <option value="department">Ministries / Departments</option>
          <option value="state">Jurisdictions / States</option>
          <option value="document">Required Documents</option>
        </select>
        <button
          onClick={() => loadGraph(query, entityType)}
          className="px-4 py-2 rounded-lg bg-teal-600 hover:bg-teal-500 text-white text-sm font-semibold inline-flex items-center gap-1.5"
        >
          <Search className="h-4 w-4" /> Explore Graph
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold text-base">Entities Matched ({graph.nodes?.length || 0})</h2>
          <div className="max-h-96 overflow-y-auto space-y-2">
            {(graph.nodes || []).map((n: any) => (
              <div key={n.id} className="rounded-lg border border-slate-200 dark:border-slate-800 p-2.5 text-xs flex justify-between gap-2">
                <div>
                  <span className="uppercase font-bold text-[10px] text-teal-600">{n.entity_type}</span>
                  <p className="font-semibold text-sm">{n.name}</p>
                  {n.source_url && (
                    <a href={n.source_url} target="_blank" rel="noreferrer" className="text-slate-500 underline break-all">
                      {n.source_url}
                    </a>
                  )}
                </div>
                <span className="text-[10px] px-2 py-0.5 rounded bg-slate-100 dark:bg-navy-900 h-fit">{n.verification_status}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold text-base inline-flex items-center gap-2">
            <GitBranch className="h-4 w-4 text-teal-600" /> Source-Linked Relationships ({graph.edges?.length || 0})
          </h2>
          <div className="max-h-96 overflow-y-auto space-y-2">
            {(graph.edges || []).map((e: any) => (
              <div key={e.id} className="rounded-lg border border-slate-200 dark:border-slate-800 p-2.5 text-xs space-y-1">
                <div className="flex flex-wrap items-center gap-1.5">
                  <span className="font-semibold">{nodeMap[e.source]?.name || `#${e.source}`}</span>
                  <span className="px-1.5 py-0.5 rounded bg-teal-50 dark:bg-navy-900 text-teal-700 dark:text-teal-300 font-mono text-[10px]">
                    {e.relation_type}
                  </span>
                  <span className="font-semibold">{nodeMap[e.target]?.name || `#${e.target}`}</span>
                </div>
                <div className="text-[11px] text-slate-500">
                  Inferred: {e.is_inferred ? "Yes" : "No (Direct Catalog Evidence)"}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="card-surface rounded-xl p-5 space-y-4">
        <div className="flex flex-wrap justify-between items-center gap-3">
          <div>
            <h2 className="font-bold text-base inline-flex items-center gap-2">
              <ShieldAlert className="h-4 w-4 text-amber-600" /> Scheme Dependency, Overlapping Document & Conflict Analyzer
            </h2>
            <p className="text-xs text-slate-500">Select up to 5 schemes to inspect shared documents, prerequisites, and official exclusions.</p>
          </div>
          <button
            onClick={analyzeConflicts}
            disabled={selectedIds.length === 0}
            className="px-4 py-2 rounded-lg bg-navy-900 text-white text-xs font-semibold disabled:opacity-50"
          >
            Analyze Selected ({selectedIds.length})
          </button>
        </div>

        <div className="flex flex-wrap gap-2">
          {schemes.map((s) => (
            <button
              key={s.id}
              onClick={() => toggleScheme(s.id)}
              className={`px-2.5 py-1 rounded-lg border text-xs ${selectedIds.includes(s.id) ? "bg-teal-600 text-white border-teal-600" : "border-slate-300 dark:border-slate-700"}`}
            >
              {s.short_name}
            </button>
          ))}
        </div>

        {conflictResult && (
          <div className="space-y-3 pt-2 border-t border-slate-200 dark:border-slate-800">
            <h3 className="font-bold text-sm">Analysis Findings</h3>
            {(conflictResult.findings || []).map((f: any, i: number) => (
              <div key={i} className="rounded-lg border border-amber-200 dark:border-amber-800 bg-amber-50/50 dark:bg-navy-900 p-3 text-xs">
                <span className="font-bold">[{f.severity} • {f.type}] {f.scheme}: </span>
                <span>{f.message}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
