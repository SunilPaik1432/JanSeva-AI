"use client";

import React, { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import {
  AlertTriangle,
  Bookmark,
  ExternalLink,
  FolderPlus,
  ListPlus,
  ShieldCheck,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { VerificationBadge } from "@/components/StatusBadges";

export default function SchemeDetailPage() {
  const params = useParams<{ slug: string }>();
  const router = useRouter();
  const { user } = useApp();
  const [scheme, setScheme] = useState<any>(null);
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    if (!params?.slug) return;
    apiFetch(`/api/schemes/${params.slug}`)
      .then(setScheme)
      .catch((e) => setErr(e?.message || "Scheme not found"));
  }, [params?.slug]);

  const handleSave = async () => {
    if (!user) return router.push("/login");
    await apiFetch("/api/saved-schemes", { method: "POST", body: JSON.stringify({ scheme_id: scheme.id }) });
    setMsg("Saved to your citizen workspace.");
  };

  const handleCreateChecklist = async () => {
    if (!user) return router.push("/login");
    await apiFetch("/api/checklists", { method: "POST", body: JSON.stringify({ scheme_id: scheme.id }) });
    setMsg("Document checklist created! Opening Document Center...");
    router.push("/documents");
  };

  const handleTrackApp = async () => {
    if (!user) return router.push("/login");
    await apiFetch("/api/applications", {
      method: "POST",
      body: JSON.stringify({ scheme_id: scheme.id, status: "PLANNING" }),
    });
    setMsg("User-managed application tracker created!");
    router.push("/applications");
  };

  if (err) return <div className="card-surface rounded-xl p-6 text-rose-600">{err}</div>;
  if (!scheme) return <div className="py-12 text-center text-sm text-slate-500">Loading scheme details...</div>;

  return (
    <div className="space-y-6">
      {scheme.verification_status !== "VERIFIED" && (
        <div className="rounded-xl border border-amber-300 bg-amber-50 dark:bg-amber-950/40 p-4 flex items-start gap-3 text-sm text-amber-900 dark:text-amber-200">
          <AlertTriangle className="h-5 w-5 shrink-0 mt-0.5" />
          <div>
            <p className="font-bold">Verification Warning ({scheme.verification_status})</p>
            <p>{scheme.uncertainty_notes || "This record has not been fully verified. Confirm directly on official government portals."}</p>
          </div>
        </div>
      )}

      {msg && (
        <div className="rounded-xl bg-emerald-50 border border-emerald-200 px-4 py-3 text-sm text-emerald-800">
          {msg}
        </div>
      )}

      <div className="card-surface rounded-2xl p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <span className="text-xs font-semibold uppercase text-teal-600">
            {scheme.jurisdiction === "state" ? `${scheme.state_name} State Scheme` : "Central Government Scheme"} • {scheme.category?.name}
          </span>
          <VerificationBadge status={scheme.verification_status} />
        </div>
        <h1 className="text-2xl md:text-3xl font-bold">{scheme.official_name}</h1>
        <p className="text-sm text-slate-500">Responsible Authority: {scheme.responsible_authority}</p>
        <p className="text-sm md:text-base leading-relaxed">{scheme.detailed_description}</p>

        <div className="flex flex-wrap gap-2 pt-2">
          {scheme.official_application_url && (
            <a
              href={scheme.official_application_url}
              target="_blank"
              rel="noreferrer"
              className="px-4 py-2 rounded-lg bg-teal-600 hover:bg-teal-500 text-white text-sm font-semibold inline-flex items-center gap-1.5"
            >
              Visit Official Portal <ExternalLink className="h-4 w-4" />
            </a>
          )}
          <Link
            href="/eligibility"
            className="px-4 py-2 rounded-lg bg-navy-900 hover:bg-navy-800 text-white text-sm font-semibold"
          >
            Check Eligibility
          </Link>
          <button
            onClick={handleSave}
            className="px-4 py-2 rounded-lg border border-slate-300 dark:border-slate-700 text-sm font-semibold inline-flex items-center gap-1.5"
          >
            <Bookmark className="h-4 w-4" /> Save Scheme
          </button>
          <button
            onClick={handleCreateChecklist}
            className="px-4 py-2 rounded-lg border border-slate-300 dark:border-slate-700 text-sm font-semibold inline-flex items-center gap-1.5"
          >
            <FolderPlus className="h-4 w-4" /> Create Document Checklist
          </button>
          <button
            onClick={handleTrackApp}
            className="px-4 py-2 rounded-lg border border-slate-300 dark:border-slate-700 text-sm font-semibold inline-flex items-center gap-1.5"
          >
            <ListPlus className="h-4 w-4" /> Track Application
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <section className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold text-lg">Benefits & Financial Limits</h2>
          <p className="text-sm">{scheme.benefit_summary}</p>
          <div className="space-y-2">
            {(scheme.benefits || []).map((b: any) => (
              <div key={b.id} className="rounded-lg bg-slate-50 dark:bg-navy-900 p-3 text-sm">
                <div className="flex justify-between font-semibold">
                  <span>{b.title}</span>
                  <span className="text-teal-600">{b.amount_or_limit || "Unknown"}</span>
                </div>
                <p className="text-xs text-slate-600 dark:text-slate-400 mt-1">{b.details}</p>
              </div>
            ))}
          </div>
        </section>

        <section className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold text-lg">Eligibility Rules & Exclusions</h2>
          <ul className="space-y-2 text-sm">
            {(scheme.eligibility_rules || []).map((r: any) => (
              <li key={r.id} className="rounded-lg border border-slate-200 dark:border-slate-800 p-2.5">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-medium">{r.description}</span>
                  <span className="text-[11px] font-semibold text-slate-500">
                    {r.is_verified ? "Verified Rule" : "Unverified"}
                  </span>
                </div>
              </li>
            ))}
          </ul>
          {scheme.exclusions?.length > 0 && (
            <div className="pt-2">
              <h3 className="text-xs font-bold uppercase text-rose-600 mb-1">Important Exclusions</h3>
              <ul className="list-disc pl-5 text-xs space-y-1 text-slate-600 dark:text-slate-400">
                {scheme.exclusions.map((ex: string, idx: number) => (
                  <li key={idx}>{ex}</li>
                ))}
              </ul>
            </div>
          )}
        </section>

        <section className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold text-lg">Required Documents</h2>
          <ul className="space-y-2 text-sm">
            {(scheme.required_documents || []).map((d: any) => (
              <li key={d.id} className="rounded-lg bg-slate-50 dark:bg-navy-900 p-2.5">
                <div className="flex justify-between">
                  <span className="font-medium">{d.document_name}</span>
                  <span className="text-xs text-teal-600 font-semibold">
                    {d.is_mandatory ? "Mandatory" : "Optional"}
                  </span>
                </div>
                {d.notes && <p className="text-xs text-slate-500 mt-0.5">{d.notes}</p>}
              </li>
            ))}
          </ul>
        </section>

        <section className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold text-lg">Application Procedure & Official Sources</h2>
          <div className="space-y-2">
            {(scheme.application_steps || []).map((st: any) => (
              <div key={st.id} className="text-sm border-l-2 border-teal-600 pl-3 py-1">
                <p className="font-semibold">Step {st.step_number}: {st.title}</p>
                <p className="text-xs text-slate-600 dark:text-slate-400">{st.description}</p>
              </div>
            ))}
          </div>

          <div className="pt-3 border-t border-slate-200 dark:border-slate-800 space-y-2">
            <h3 className="text-sm font-bold inline-flex items-center gap-1.5">
              <ShieldCheck className="h-4 w-4 text-emerald-600" /> Traceable Official Sources
            </h3>
            {(scheme.sources || []).map((src: any) => (
              <div key={src.id} className="text-xs rounded-lg border border-slate-200 dark:border-slate-800 p-2.5 space-y-1">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold">{src.source_title}</span>
                  <VerificationBadge status={src.verification_status} />
                </div>
                <a href={src.source_url} target="_blank" rel="noreferrer" className="text-teal-600 underline break-all">
                  {src.source_url}
                </a>
                {src.excerpt && <p className="text-slate-500">{src.excerpt}</p>}
              </div>
            ))}
            {scheme.uncertainty_notes && (
              <p className="text-xs text-amber-700 dark:text-amber-300">Uncertainty Note: {scheme.uncertainty_notes}</p>
            )}
          </div>
        </section>
      </div>
    </div>
  );
}
