"use client";

import React, { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { ExternalLink, FileSearch, Globe } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/context/AppContext";

export default function ResearchStudioPage() {
  const router = useRouter();
  const { user, loading } = useApp();
  const [sessions, setSessions] = useState<any[]>([]);
  const [query, setQuery] = useState("PM MUDRA Yojana eligibility");
  const [officialUrl, setOfficialUrl] = useState("https://www.myscheme.gov.in");
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    const res = await apiFetch("/api/research");
    setSessions(res);
  }, []);

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
      return;
    }
    if (user) load();
  }, [user, loading, router, load]);

  const runSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    try {
      await apiFetch("/api/research/search", {
        method: "POST",
        body: JSON.stringify({ query, official_url: officialUrl.trim() || null }),
      });
      await load();
    } finally {
      setBusy(false);
    }
  };

  if (loading || !user) return <div className="py-12 text-center text-sm text-slate-500">Loading Research Studio...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold inline-flex items-center gap-2">
          <FileSearch className="h-6 w-6 text-teal-600" /> JanSeva Live Research Studio
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          Search curated scheme knowledge combined with SSRF-protected official `.gov.in` portal verification. Non-official domains and private IPs are blocked.
        </p>
      </div>

      <form onSubmit={runSearch} className="card-surface rounded-xl p-5 grid grid-cols-1 md:grid-cols-5 gap-3 items-end text-sm">
        <div className="md:col-span-2">
          <label className="block text-xs font-semibold mb-1">Research Query</label>
          <input required value={query} onChange={(e) => setQuery(e.target.value)} className="w-full rounded-lg border px-3 py-2 bg-transparent" />
        </div>
        <div className="md:col-span-2">
          <label className="block text-xs font-semibold mb-1">Approved Official URL (Optional)</label>
          <input value={officialUrl} onChange={(e) => setOfficialUrl(e.target.value)} placeholder="https://www.myscheme.gov.in" className="w-full rounded-lg border px-3 py-2 bg-transparent" />
        </div>
        <button type="submit" disabled={busy} className="px-4 py-2 rounded-lg bg-navy-900 text-white font-semibold inline-flex items-center justify-center gap-1.5">
          <Globe className="h-4 w-4" /> {busy ? "Researching..." : "Run Research"}
        </button>
      </form>

      <div className="space-y-4">
        {sessions.map((s) => (
          <div key={s.id} className="card-surface rounded-xl p-5 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="font-bold text-lg">{s.title}</h2>
              <span className="text-xs rounded-full bg-teal-50 dark:bg-teal-900/40 text-teal-700 dark:text-teal-200 px-2.5 py-0.5 font-semibold uppercase border border-teal-200 dark:border-teal-700/60">
                Mode: {s.mode}
              </span>
            </div>
            <p className="text-xs text-slate-600 dark:text-slate-400">{s.summary}</p>
            {s.conflict_notes && <p className="text-xs text-amber-700">{s.conflict_notes}</p>}

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {(s.findings || []).map((f: any) => (
                <div key={f.id} className="rounded-lg border p-3 text-xs space-y-1">
                  <div className="flex justify-between font-bold">
                    <span>{f.heading}</span>
                    <span className={f.is_live ? "text-emerald-600" : "text-slate-500"}>
                      {f.is_live ? "LIVE" : "CURATED"}
                    </span>
                  </div>
                  <p className="text-slate-600 dark:text-slate-300 line-clamp-3">{f.content}</p>
                  {f.source_url && (
                    <a href={f.source_url} target="_blank" rel="noreferrer" className="text-teal-600 underline inline-flex items-center gap-1">
                      {f.source_url} <ExternalLink className="h-3 w-3" />
                    </a>
                  )}
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
