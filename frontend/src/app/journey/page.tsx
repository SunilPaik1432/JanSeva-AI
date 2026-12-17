"use client";

import React, { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { Plus, Route } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/context/AppContext";

export default function CitizenJourneyPage() {
  const router = useRouter();
  const { user, loading } = useApp();
  const [journeys, setJourneys] = useState<any[]>([]);
  const [schemes, setSchemes] = useState<any[]>([]);
  const [schemeId, setSchemeId] = useState("");

  const load = useCallback(async () => {
    const [j, s] = await Promise.all([apiFetch("/api/journeys"), apiFetch("/api/schemes?page_size=30")]);
    setJourneys(j);
    setSchemes(s.items || []);
  }, []);

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
      return;
    }
    if (user) load();
  }, [user, loading, router, load]);

  const createJourney = async () => {
    await apiFetch("/api/journeys", {
      method: "POST",
      body: JSON.stringify({ scheme_id: schemeId ? Number(schemeId) : null }),
    });
    load();
  };

  const toggleStep = async (journeyId: number, stepId: number, currentStatus: string) => {
    const next = currentStatus === "COMPLETED" ? "PENDING" : "COMPLETED";
    await apiFetch(`/api/journeys/${journeyId}/steps/${stepId}`, {
      method: "PATCH",
      body: JSON.stringify({ status: next }),
    });
    load();
  };

  if (loading || !user) return <div className="py-12 text-center text-sm text-slate-500">Loading My JanSeva Journey...</div>;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold inline-flex items-center gap-2">
            <Route className="h-6 w-6 text-teal-600" /> My JanSeva Journey
          </h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Guided 10-stage citizen preparation timeline. Official submissions happen manually on government portals.
          </p>
        </div>
        <div className="flex gap-2">
          <select
            value={schemeId}
            onChange={(e) => setSchemeId(e.target.value)}
            className="rounded-lg border px-3 py-2 text-sm bg-white dark:bg-navy-950"
          >
            <option value="">General Journey...</option>
            {schemes.map((s) => (
              <option key={s.id} value={s.id}>{s.short_name}</option>
            ))}
          </select>
          <button onClick={createJourney} className="px-4 py-2 rounded-lg bg-navy-900 text-white text-sm font-semibold inline-flex items-center gap-1.5">
            <Plus className="h-4 w-4" /> Start Journey
          </button>
        </div>
      </div>

      {journeys.length === 0 ? (
        <div className="card-surface rounded-xl p-8 text-center text-sm text-slate-500">
          No active preparation journeys yet. Select a scheme above to start a guided 10-stage journey.
        </div>
      ) : (
        <div className="space-y-5">
          {journeys.map((j) => {
            const done = j.steps.filter((s: any) => s.status === "COMPLETED").length;
            return (
              <div key={j.id} className="card-surface rounded-xl p-5 space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <h2 className="font-bold text-lg">{j.title}</h2>
                    <p className="text-xs text-slate-500">Completed {done} of {j.steps.length} stages</p>
                  </div>
                  <span className="text-xs font-bold text-teal-600">Stage {j.current_stage} / 10</span>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
                  {j.steps.map((st: any) => (
                    <button
                      key={st.id}
                      onClick={() => toggleStep(j.id, st.id, st.status)}
                      className={`text-left rounded-lg border p-3 text-xs transition-colors ${
                        st.status === "COMPLETED"
                          ? "bg-emerald-50/70 border-emerald-300 dark:bg-emerald-950/30"
                          : "border-slate-200 dark:border-slate-800 hover:border-teal-500"
                      }`}
                    >
                      <div className="flex justify-between font-bold">
                        <span>{st.stage_number}. {st.title}</span>
                        <span>{st.status}</span>
                      </div>
                      <p className="text-slate-600 dark:text-slate-400 mt-1">{st.description}</p>
                    </button>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
