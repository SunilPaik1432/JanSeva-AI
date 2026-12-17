"use client";

import React, { useEffect, useState, useCallback } from "react";
import Link from "next/link";
import { Bookmark, BookmarkCheck, GitCompare, Search, X } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { VerificationBadge } from "@/components/StatusBadges";

export default function SchemesExplorerPage() {
  const { user, lang } = useApp();
  const [schemes, setSchemes] = useState<any[]>([]);
  const [categories, setCategories] = useState<any[]>([]);
  const [total, setTotal] = useState(0);
  const [q, setQ] = useState("");
  const [category, setCategory] = useState("");
  const [jurisdiction, setJurisdiction] = useState("");
  const [verificationStatus, setVerificationStatus] = useState("");
  const [sort] = useState("verified_first");
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [compareIds, setCompareIds] = useState<number[]>([]);
  const [compareData, setCompareData] = useState<any[] | null>(null);

  useEffect(() => {
    if (typeof window !== "undefined") {
      const sp = new URLSearchParams(window.location.search);
      const initQ = sp.get("q");
      if (initQ) setQ(initQ);
    }
    apiFetch("/api/schemes/categories").then(setCategories).catch(() => {});
  }, []);

  const loadSchemes = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (q.trim()) params.set("q", q.trim());
      if (category) params.set("category", category);
      if (jurisdiction) params.set("jurisdiction", jurisdiction);
      if (verificationStatus) params.set("verification_status", verificationStatus);
      params.set("sort", sort);
      params.set("page", String(page));
      params.set("page_size", "9");
      const res = await apiFetch(`/api/schemes/search?${params.toString()}`);
      setSchemes(res.items || []);
      setTotal(res.total || 0);
    } finally {
      setLoading(false);
    }
  }, [q, category, jurisdiction, verificationStatus, sort, page]);

  useEffect(() => {
    loadSchemes();
  }, [loadSchemes]);

  const toggleSave = async (schemeId: number, currentlySaved: boolean) => {
    if (!user) return;
    if (currentlySaved) {
      await apiFetch(`/api/saved-schemes/${schemeId}`, { method: "DELETE" });
    } else {
      await apiFetch("/api/saved-schemes", { method: "POST", body: JSON.stringify({ scheme_id: schemeId }) });
    }
    loadSchemes();
  };

  const toggleCompare = (id: number) => {
    setCompareIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : prev.length < 4 ? [...prev, id] : prev
    );
  };

  const runCompare = async () => {
    if (compareIds.length < 2) return;
    const res = await apiFetch("/api/schemes/compare", {
      method: "POST",
      body: JSON.stringify({ scheme_ids: compareIds }),
    });
    setCompareData(res.schemes);
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold">Government Scheme Explorer</h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Search verified central and state schemes with official source citations ({total} matches).
          </p>
        </div>
        {compareIds.length >= 2 && (
          <button
            onClick={runCompare}
            className="px-4 py-2 rounded-lg bg-navy-900 text-white text-sm font-semibold inline-flex items-center gap-2"
          >
            <GitCompare className="h-4 w-4" /> Compare Selected ({compareIds.length})
          </button>
        )}
      </div>

      {/* Filters */}
      <div className="card-surface rounded-xl p-4 grid grid-cols-1 md:grid-cols-5 gap-3">
        <div className="md:col-span-2 relative">
          <Search className="h-4 w-4 text-slate-400 absolute left-3 top-3" />
          <input
            type="text"
            value={q}
            onChange={(e) => {
              setPage(1);
              setQ(e.target.value);
            }}
            placeholder="Search MUDRA, PMEGP, PM-KISAN, student, farmer..."
            className="w-full pl-9 pr-3 py-2 rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent text-sm"
          />
        </div>
        <select
          aria-label="Category Filter"
          value={category}
          onChange={(e) => {
            setPage(1);
            setCategory(e.target.value);
          }}
          className="rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 px-3 py-2 text-sm"
        >
          <option value="">All Categories</option>
          {categories.map((c) => (
            <option key={c.slug} value={c.slug}>
              {lang === "hi" && c.name_hi ? c.name_hi : lang === "mr" && c.name_mr ? c.name_mr : c.name}
            </option>
          ))}
        </select>
        <select
          aria-label="Jurisdiction Filter"
          value={jurisdiction}
          onChange={(e) => {
            setPage(1);
            setJurisdiction(e.target.value);
          }}
          className="rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 px-3 py-2 text-sm"
        >
          <option value="">Central & State</option>
          <option value="central">Central Government</option>
          <option value="state">State (Maharashtra)</option>
        </select>
        <select
          aria-label="Verification Filter"
          value={verificationStatus}
          onChange={(e) => {
            setPage(1);
            setVerificationStatus(e.target.value);
          }}
          className="rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 px-3 py-2 text-sm"
        >
          <option value="">All Verification States</option>
          <option value="VERIFIED">VERIFIED Only</option>
          <option value="UNVERIFIED">UNVERIFIED Flagged</option>
        </select>
      </div>

      {/* Results Grid */}
      {loading ? (
        <div className="py-12 text-center text-sm text-slate-500">Searching scheme database...</div>
      ) : schemes.length === 0 ? (
        <div className="card-surface rounded-xl p-8 text-center space-y-2">
          <p className="font-semibold">No matching schemes found</p>
          <p className="text-sm text-slate-500">Try clearing filters or searching broader keywords.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {schemes.map((s) => {
            const tr = s.translations?.[lang] || {};
            const title = tr.short_name || s.short_name;
            const desc = tr.short_description || s.short_description;
            const selectedCompare = compareIds.includes(s.id);
            return (
              <div key={s.id} className="card-surface rounded-xl p-5 flex flex-col justify-between gap-4">
                <div className="space-y-2.5">
                  <div className="flex items-start justify-between gap-2">
                    <span className="text-[11px] font-semibold uppercase tracking-wide text-teal-600 dark:text-teal-400">
                      {s.jurisdiction === "state" ? `${s.state_name} State` : "Central Govt"} • {s.category?.name}
                    </span>
                    <VerificationBadge status={s.verification_status} />
                  </div>
                  <h2 className="font-bold text-lg leading-snug">{title}</h2>
                  <p className="text-xs text-slate-500">{s.official_name}</p>
                  <p className="text-sm text-slate-600 dark:text-slate-300 line-clamp-3">{desc}</p>
                  {s.financial_limit_display && (
                    <div className="text-xs font-medium bg-slate-50 dark:bg-navy-900 rounded-lg px-2.5 py-1.5">
                      Benefit / Limit: {s.financial_limit_display}
                    </div>
                  )}
                </div>

                <div className="space-y-2 pt-2 border-t border-slate-100 dark:border-slate-800">
                  <div className="flex items-center justify-between gap-2">
                    <Link
                      href={`/schemes/${s.slug}`}
                      className="flex-1 text-center py-2 rounded-lg bg-navy-900 hover:bg-navy-800 text-white text-xs font-semibold"
                    >
                      View Details
                    </Link>
                    <button
                      type="button"
                      onClick={() => toggleCompare(s.id)}
                      className={`px-3 py-2 rounded-lg border text-xs font-semibold ${
                        selectedCompare
                          ? "bg-teal-600 text-white border-teal-600"
                          : "border-slate-300 dark:border-slate-700"
                      }`}
                    >
                      {selectedCompare ? "Selected" : "Compare"}
                    </button>
                    {user && (
                      <button
                        type="button"
                        aria-label="Save Scheme"
                        onClick={() => toggleSave(s.id, s.is_saved)}
                        className="p-2 rounded-lg border border-slate-300 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-navy-900"
                      >
                        {s.is_saved ? (
                          <BookmarkCheck className="h-4 w-4 text-teal-600" />
                        ) : (
                          <Bookmark className="h-4 w-4" />
                        )}
                      </button>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Pagination */}
      {total > 9 && (
        <div className="flex items-center justify-center gap-3">
          <button
            disabled={page <= 1}
            onClick={() => setPage((p) => p - 1)}
            className="px-3 py-1.5 rounded-lg border text-sm disabled:opacity-40"
          >
            Previous
          </button>
          <span className="text-sm">Page {page}</span>
          <button
            disabled={page * 9 >= total}
            onClick={() => setPage((p) => p + 1)}
            className="px-3 py-1.5 rounded-lg border text-sm disabled:opacity-40"
          >
            Next
          </button>
        </div>
      )}

      {/* Comparison Modal */}
      {compareData && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="bg-white dark:bg-navy-950 rounded-2xl max-w-4xl w-full max-h-[85vh] overflow-auto p-6 space-y-4 border border-slate-200 dark:border-slate-800">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-bold">Scheme Comparison</h2>
              <button onClick={() => setCompareData(null)} className="p-1.5 rounded-lg hover:bg-slate-100 dark:hover:bg-navy-900">
                <X className="h-5 w-5" />
              </button>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm border-collapse">
                <thead>
                  <tr className="border-b dark:border-slate-800 text-left">
                    <th className="p-2">Attribute</th>
                    {compareData.map((s) => (
                      <th key={s.id} className="p-2 font-bold">{s.short_name}</th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y dark:divide-slate-800 text-xs">
                  <tr>
                    <td className="p-2 font-semibold">Verification</td>
                    {compareData.map((s) => (
                      <td key={s.id} className="p-2"><VerificationBadge status={s.verification_status} /></td>
                    ))}
                  </tr>
                  <tr>
                    <td className="p-2 font-semibold">Jurisdiction</td>
                    {compareData.map((s) => (
                      <td key={s.id} className="p-2">{s.jurisdiction} {s.state_name || ""}</td>
                    ))}
                  </tr>
                  <tr>
                    <td className="p-2 font-semibold">Financial Limit</td>
                    {compareData.map((s) => (
                      <td key={s.id} className="p-2">{s.financial_limit_display || "See official portal"}</td>
                    ))}
                  </tr>
                  <tr>
                    <td className="p-2 font-semibold">Benefits</td>
                    {compareData.map((s) => (
                      <td key={s.id} className="p-2">{s.benefit_summary}</td>
                    ))}
                  </tr>
                  <tr>
                    <td className="p-2 font-semibold">Official Portal</td>
                    {compareData.map((s) => (
                      <td key={s.id} className="p-2">
                        {s.official_application_url && (
                          <a href={s.official_application_url} target="_blank" rel="noreferrer" className="text-teal-600 underline">
                            {s.official_application_url}
                          </a>
                        )}
                      </td>
                    ))}
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
