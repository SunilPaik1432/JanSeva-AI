"use client";

import React, { useEffect, useState } from "react";
import { Award, Calculator, Compass, ExternalLink, FileCheck2 } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/context/AppContext";

export default function CitizenServicesPage() {
  const { user } = useApp();
  const [services, setServices] = useState<any[]>([]);
  const [events, setEvents] = useState<any[]>([]);
  const [activeEvent, setActiveEvent] = useState<string>("starting_business");
  const [eventPack, setEventPack] = useState<any>(null);
  const [readiness, setReadiness] = useState<any>(null);
  const [costInfo, setCostInfo] = useState<any>(null);

  useEffect(() => {
    apiFetch("/api/citizen-services").then(setServices).catch(() => {});
    apiFetch("/api/life-events").then(setEvents).catch(() => {});
    apiFetch("/api/services/cost-estimate", {
      method: "POST",
      body: JSON.stringify({ scheme_slugs: ["udyam-registration", "national-career-service", "pm-mudra-yojana", "rti-online"] }),
    }).then(setCostInfo).catch(() => {});
  }, []);

  useEffect(() => {
    apiFetch(`/api/life-events/${activeEvent}`).then(setEventPack).catch(() => {});
  }, [activeEvent]);

  const checkReadiness = async () => {
    if (!user) return;
    const res = await apiFetch("/api/readiness-score");
    setReadiness(res);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold inline-flex items-center gap-2">
          <Compass className="h-6 w-6 text-teal-600" /> Citizen Services Marketplace, Certificates & Life Events
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          Verified informational directory for Maharashtra & Central certificates, life-event bundles, readiness score, and portal fees.
        </p>
      </div>

      {user && (
        <div className="card-surface rounded-xl p-5 space-y-3">
          <div className="flex flex-wrap justify-between items-center gap-3">
            <div>
              <h2 className="font-bold text-base inline-flex items-center gap-2"><Award className="h-4 w-4 text-teal-600" /> Citizen Readiness Score</h2>
              <p className="text-xs text-slate-500">Measures preparation completeness (profile, eligibility, checklists, documents)—never predicts approval.</p>
            </div>
            <button onClick={checkReadiness} className="px-4 py-2 rounded-lg bg-teal-600 text-white text-xs font-semibold">
              Compute Readiness Score
            </button>
          </div>
          {readiness && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2 border-t border-slate-200 dark:border-slate-800 text-xs">
              <div>
                <div className="text-3xl font-bold text-teal-600">{readiness.total_score} / 100</div>
                <p className="text-slate-500 mt-1">{readiness.disclaimer}</p>
              </div>
              <ul className="space-y-1 list-disc pl-4">
                {(readiness.action_items || []).map((a: string, i: number) => <li key={i}>{a}</li>)}
              </ul>
            </div>
          )}
        </div>
      )}

      <div className="card-surface rounded-xl p-5 space-y-4">
        <h2 className="font-bold text-base">Life Event Assistant</h2>
        <div className="flex flex-wrap gap-2">
          {events.map((ev) => (
            <button
              key={ev.key}
              onClick={() => setActiveEvent(ev.key)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold border ${activeEvent === ev.key ? "bg-navy-900 text-white border-navy-900" : "border-slate-300 dark:border-slate-700"}`}
            >
              {ev.title}
            </button>
          ))}
        </div>
        {eventPack && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-2">
              <h3 className="font-bold text-xs uppercase text-slate-500">Recommended Schemes</h3>
              {(eventPack.schemes || []).map((s: any) => (
                <div key={s.slug} className="rounded-lg border border-slate-200 dark:border-slate-800 p-3 text-xs">
                  <div className="font-bold">{s.short_name}</div>
                  <p className="text-slate-500 mt-0.5">{s.benefit_summary}</p>
                </div>
              ))}
            </div>
            <div className="space-y-2">
              <h3 className="font-bold text-xs uppercase text-slate-500">Recommended Official Services / Certificates</h3>
              {(eventPack.services || []).map((sv: any) => (
                <div key={sv.slug} className="rounded-lg border border-slate-200 dark:border-slate-800 p-3 text-xs flex justify-between items-center">
                  <div>
                    <div className="font-bold">{sv.name}</div>
                    <p className="text-slate-500">{sv.official_fee_display}</p>
                  </div>
                  <a href={sv.official_portal} target="_blank" rel="noreferrer" className="text-teal-600 underline shrink-0">Open</a>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {services.map((s) => (
          <div key={s.id} className="card-surface rounded-xl p-4 flex flex-col justify-between gap-3">
            <div className="space-y-1.5">
              <div className="flex justify-between items-start gap-2">
                <h3 className="font-bold text-sm inline-flex items-center gap-1.5"><FileCheck2 className="h-4 w-4 text-teal-600 shrink-0" /> {s.name}</h3>
                <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-100 text-emerald-800 font-bold">{s.verification_status}</span>
              </div>
              <p className="text-xs text-slate-500">{s.category} • {s.state}</p>
              <p className="text-xs"><strong>Official Fee:</strong> {s.official_fee_display}</p>
              <p className="text-xs"><strong>Processing:</strong> {s.processing_time_display}</p>
              <ul className="text-[11px] text-slate-600 dark:text-slate-400 list-disc pl-4 pt-1">
                {(s.steps || []).slice(0, 3).map((st: string, i: number) => <li key={i}>{st}</li>)}
              </ul>
            </div>
            <a href={s.official_portal} target="_blank" rel="noreferrer" className="text-xs text-teal-600 font-semibold inline-flex items-center gap-1 hover:underline pt-2 border-t border-slate-100 dark:border-slate-800">
              Official Portal <ExternalLink className="h-3 w-3" />
            </a>
          </div>
        ))}
      </div>

      {costInfo && (
        <div className="card-surface rounded-xl p-5 space-y-2 text-xs">
          <h2 className="font-bold text-sm inline-flex items-center gap-1.5"><Calculator className="h-4 w-4 text-teal-600" /> Official Portal Fee Reference</h2>
          <p className="text-amber-700 dark:text-amber-400">{costInfo.warning}</p>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2 pt-2">
            {(costInfo.items || []).map((it: any) => (
              <div key={it.slug} className="rounded border border-slate-200 dark:border-slate-800 p-2.5 flex justify-between">
                <span><strong>{it.slug}</strong>: {it.notes}</span>
                <span className="font-bold shrink-0 ml-2">{it.fee_inr !== null ? `₹${it.fee_inr}` : "Varies"}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
