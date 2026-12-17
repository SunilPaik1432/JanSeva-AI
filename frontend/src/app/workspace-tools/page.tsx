"use client";

import React, { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { CheckCircle2, FileEdit, MailCheck, Wrench } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/context/AppContext";

export default function WorkspaceToolsPage() {
  const router = useRouter();
  const { user, loading, lang } = useApp();
  const [schemes, setSchemes] = useState<any[]>([]);
  const [drafts, setDrafts] = useState<any[]>([]);
  const [formSchemeId, setFormSchemeId] = useState("");

  const [gType, setGType] = useState("status_follow_up");
  const [gAuthority, setGAuthority] = useState("District Industries Centre (DIC), Pune");
  const [gScheme, setGScheme] = useState("CMEGP Maharashtra");
  const [gRef, setGRef] = useState("");
  const [gFacts, setGFacts] = useState("");
  const [gResult, setGResult] = useState<any>(null);

  const [draftErr, setDraftErr] = useState<string | null>(null);

  const load = useCallback(async () => {
    const [s, d] = await Promise.all([apiFetch("/api/schemes?page_size=30"), apiFetch("/api/forms")]);
    setSchemes(s.items || []);
    setDrafts(d);
  }, []);

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
      return;
    }
    if (user) load();
  }, [user, loading, router, load]);

  const createFormDraft = async () => {
    setDraftErr(null);
    try {
      await apiFetch("/api/forms/drafts", {
        method: "POST",
        body: JSON.stringify({ scheme_id: formSchemeId ? Number(formSchemeId) : null }),
      });
      await load();
    } catch (e: any) {
      setDraftErr(e?.message || "Failed to create draft");
    }
  };

  const confirmDraft = async (d: any) => {
    await apiFetch(`/api/forms/drafts/${d.id}`, {
      method: "PATCH",
      body: JSON.stringify({ fields_json: d.fields_json, user_reviewed: true }),
    });
    load();
  };

  const buildGrievance = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await apiFetch("/api/grievance/draft", {
      method: "POST",
      body: JSON.stringify({
        draft_type: gType,
        language: lang,
        authority_name: gAuthority,
        scheme_name: gScheme,
        reference_number: gRef || null,
        facts: gFacts,
        use_ai: false,
      }),
    });
    setGResult(res);
  };

  if (loading || !user) return <div className="py-12 text-center text-sm text-slate-500">Loading Form & Grievance Assistants...</div>;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold inline-flex items-center gap-2">
          <Wrench className="h-6 w-6 text-teal-600" /> AI Form Assistant & Grievance Drafter
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          Prepare structured form drafts and citizen inquiry letters using user-confirmed facts only. JanSeva AI never submits forms or sends letters automatically.
        </p>
      </div>

      {/* Form Assistant */}
      <section className="card-surface rounded-xl p-5 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <h2 className="font-bold text-lg inline-flex items-center gap-2">
            <FileEdit className="h-5 w-5 text-navy-900 dark:text-teal-400" /> AI Form Preparation Assistant
          </h2>
          <div className="flex gap-2">
            <select value={formSchemeId} onChange={(e) => setFormSchemeId(e.target.value)} className="rounded-lg border px-3 py-2 text-sm bg-white dark:bg-navy-950">
              <option value="">General Citizen Form</option>
              {schemes.map((s) => (
                <option key={s.id} value={s.id}>{s.short_name}</option>
              ))}
            </select>
            <button onClick={createFormDraft} className="px-4 py-2 rounded-lg bg-navy-900 text-white text-sm font-semibold">
              Prepare Draft Fields
            </button>
          </div>
        </div>

        <div className="space-y-3">
          {draftErr && <p className="text-xs text-rose-600">{draftErr}</p>}
          {drafts.map((d) => (
            <div key={d.id} className="rounded-lg border p-4 space-y-2 text-xs">
              <div className="flex justify-between items-center">
                <span className="font-bold text-sm">{d.title}</span>
                {d.user_reviewed ? (
                  <span className="text-emerald-600 font-semibold inline-flex items-center gap-1">
                    <CheckCircle2 className="h-3.5 w-3.5" /> Reviewed
                  </span>
                ) : (
                  <button onClick={() => confirmDraft(d)} className="px-3 py-1 rounded bg-teal-600 text-white font-semibold">
                    Confirm Reviewed
                  </button>
                )}
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                {d.fields_json.map((f: any) => (
                  <div key={f.field_key} className="rounded bg-slate-50 dark:bg-navy-900 p-2">
                    <div className="flex justify-between font-semibold">
                      <span>{f.label}</span>
                      <span className="text-[10px] text-teal-600">{f.provenance}</span>
                    </div>
                    <p className="mt-0.5">{f.suggested_value || "(Missing — confirm manually)"}</p>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Grievance & Inquiry Letter Drafter */}
      <section className="card-surface rounded-xl p-5 space-y-4">
        <h2 className="font-bold text-lg inline-flex items-center gap-2">
          <MailCheck className="h-5 w-5 text-teal-600" /> Grievance & Application Follow-Up Letter Drafter ({lang.toUpperCase()})
        </h2>
        <form onSubmit={buildGrievance} className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
          <div>
            <label className="block text-xs font-semibold mb-1">Letter Type</label>
            <select value={gType} onChange={(e) => setGType(e.target.value)} className="w-full rounded-lg border px-3 py-2 bg-white dark:bg-navy-950">
              <option value="status_follow_up">Application Status Follow-Up</option>
              <option value="document_correction">Document Correction Request</option>
              <option value="loan_follow_up">Bank Loan Follow-Up</option>
              <option value="general_grievance">General Grievance Inquiry</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">Authority / Office</label>
            <input required value={gAuthority} onChange={(e) => setGAuthority(e.target.value)} className="w-full rounded-lg border px-3 py-2 bg-transparent" />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">Scheme Name</label>
            <input required value={gScheme} onChange={(e) => setGScheme(e.target.value)} className="w-full rounded-lg border px-3 py-2 bg-transparent" />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">Application Reference (Optional)</label>
            <input value={gRef} onChange={(e) => setGRef(e.target.value)} placeholder="Your own portal reference" className="w-full rounded-lg border px-3 py-2 bg-transparent" />
          </div>
          <div className="md:col-span-2">
            <label className="block text-xs font-semibold mb-1">Factual Summary Provided by You</label>
            <textarea required rows={3} value={gFacts} onChange={(e) => setGFacts(e.target.value)} placeholder="Describe dates and factual status..." className="w-full rounded-lg border p-2.5 bg-transparent" />
          </div>
          <div>
            <button type="submit" className="px-5 py-2 rounded-lg bg-navy-900 text-white font-semibold">Generate Editable Draft</button>
          </div>
        </form>
        {gResult && (
          <div className="space-y-2 pt-2">
            <textarea readOnly rows={8} value={gResult.draft_text} className="w-full rounded-lg border bg-slate-50 dark:bg-navy-900 p-3 text-xs font-mono" />
            <p className="text-[11px] text-amber-700 dark:text-amber-300">{gResult.disclaimer}</p>
          </div>
        )}
      </section>
    </div>
  );
}
