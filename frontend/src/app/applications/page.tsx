"use client";

import React, { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { ListChecks, Plus, Trash2 } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/context/AppContext";

const STATUSES = [
  "PLANNING",
  "DOCUMENTS_PENDING",
  "READY_TO_APPLY",
  "SUBMITTED_BY_USER",
  "UNDER_REVIEW",
  "ADDITIONAL_INFORMATION_REQUIRED",
  "APPROVED_BY_AUTHORITY",
  "REJECTED_BY_AUTHORITY",
  "CLOSED",
];

export default function ApplicationsPage() {
  const router = useRouter();
  const { user, loading } = useApp();
  const [apps, setApps] = useState<any[]>([]);
  const [schemes, setSchemes] = useState<any[]>([]);
  const [schemeId, setSchemeId] = useState("");
  const [refNo, setRefNo] = useState("");
  const [notes, setNotes] = useState("");

  const load = useCallback(async () => {
    const [a, s] = await Promise.all([apiFetch("/api/applications"), apiFetch("/api/schemes?page_size=30")]);
    setApps(a);
    setSchemes(s.items || []);
  }, []);

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
      return;
    }
    if (user) load();
  }, [user, loading, router, load]);

  const createApp = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!schemeId) return;
    await apiFetch("/api/applications", {
      method: "POST",
      body: JSON.stringify({
        scheme_id: Number(schemeId),
        reference_number: refNo || null,
        notes: notes || null,
        status: "PLANNING",
      }),
    });
    setRefNo("");
    setNotes("");
    load();
  };

  const updateStatus = async (id: number, status: string) => {
    await apiFetch(`/api/applications/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
    load();
  };

  const deleteApp = async (id: number) => {
    await apiFetch(`/api/applications/${id}`, { method: "DELETE" });
    load();
  };

  if (loading || !user) return <div className="py-12 text-center text-sm text-slate-500">Loading Applications...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold inline-flex items-center gap-2">
          <ListChecks className="h-6 w-6 text-teal-600" /> User-Managed Application Tracker
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          All statuses below are manually tracked by you. JanSeva AI does not submit applications to government portals or auto-sync government status.
        </p>
      </div>

      <form onSubmit={createApp} className="card-surface rounded-xl p-5 grid grid-cols-1 md:grid-cols-4 gap-3 items-end">
        <div>
          <label className="block text-xs font-semibold mb-1">Scheme</label>
          <select
            required
            value={schemeId}
            onChange={(e) => setSchemeId(e.target.value)}
            className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 px-3 py-2 text-sm"
          >
            <option value="">Choose scheme...</option>
            {schemes.map((s) => (
              <option key={s.id} value={s.id}>{s.short_name}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-xs font-semibold mb-1">Official Reference (Optional)</label>
          <input
            type="text"
            value={refNo}
            onChange={(e) => setRefNo(e.target.value)}
            placeholder="e.g. PORTAL-REF-2026"
            className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label className="block text-xs font-semibold mb-1">Personal Notes</label>
          <input
            type="text"
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            placeholder="Next step or deadline note"
            className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm"
          />
        </div>
        <button type="submit" className="px-4 py-2 rounded-lg bg-navy-900 text-white text-sm font-semibold inline-flex items-center justify-center gap-1.5">
          <Plus className="h-4 w-4" /> Add Tracker
        </button>
      </form>

      <div className="space-y-4">
        {apps.map((app) => (
          <div key={app.id} className="card-surface rounded-xl p-5 space-y-3">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <div className="flex items-center gap-2">
                  <h2 className="font-bold text-lg">{app.scheme_name}</h2>
                  <span className="text-[11px] rounded-full bg-slate-100 dark:bg-navy-900 px-2 py-0.5 font-semibold">
                    User-Managed
                  </span>
                </div>
                <p className="text-xs text-slate-500">
                  Ref: {app.reference_number || "Not added"} {app.notes ? `• ${app.notes}` : ""}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <select
                  aria-label="Application Status"
                  value={app.status}
                  onChange={(e) => updateStatus(app.id, e.target.value)}
                  className="rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 px-3 py-1.5 text-xs font-semibold"
                >
                  {STATUSES.map((st) => (
                    <option key={st} value={st}>{st}</option>
                  ))}
                </select>
                <button onClick={() => deleteApp(app.id)} className="p-2 text-rose-600 hover:bg-rose-50 rounded-lg">
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </div>

            {app.history?.length > 0 && (
              <div className="border-t border-slate-200 dark:border-slate-800 pt-2.5 space-y-1 text-xs">
                <p className="font-semibold text-slate-500">Status History</p>
                {app.history.map((h: any) => (
                  <div key={h.id} className="flex justify-between text-slate-600 dark:text-slate-400">
                    <span>
                      {h.previous_status ? `${h.previous_status} → ` : ""}
                      <strong>{h.new_status}</strong> ({h.note})
                    </span>
                    <span>{new Date(h.changed_at).toLocaleDateString()}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
