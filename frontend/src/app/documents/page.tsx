"use client";

import React, { useEffect, useState, useCallback } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { CheckCircle2, FileUp, FolderPlus, Plus, Save, Trash2 } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { t } from "@/lib/i18n";
import { useApp } from "@/context/AppContext";

export default function DocumentCenterPage() {
  const router = useRouter();
  const { user, loading, lang } = useApp();
  const [checklists, setChecklists] = useState<any[]>([]);
  const [query,search]=useState("");
  const [pending,filterPending]=useState(false);
  const [uploads, setUploads] = useState<any[]>([]);
  const [schemes, setSchemes] = useState<any[]>([]);
  const [selectedSchemeId, setSelectedSchemeId] = useState<string>("");
  const [uploading, setUploading] = useState(false);
  const [uploadErr, setUploadErr] = useState<string | null>(null);
  const [ocrDocId, setOcrDocId] = useState<number | null>(null);
  const [ocrEvidence, setOcrEvidence] = useState<any>(null);
  const [ocrRows, setOcrRows] = useState<{ key: string; value: string }[]>([]);
  const [ocrNotes, setOcrNotes] = useState("");
  const [ocrMsg, setOcrMsg] = useState<string | null>(null);
  const [ocrErr, setOcrErr] = useState<string | null>(null);
  const [ocrBusy, setOcrBusy] = useState(false);

  const loadAll = useCallback(async () => {
    const [chks, docs, sch] = await Promise.all([
      apiFetch("/api/checklists"),
      apiFetch("/api/documents"),
      apiFetch("/api/schemes?page_size=30"),
    ]);
    setChecklists(chks);
    setUploads(docs);
    setSchemes(sch.items || []);
  }, []);

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
      return;
    }
    if (user) loadAll();
  }, [user, loading, router, loadAll]);

  const createChecklist = async () => {
    if (!selectedSchemeId) return;
    await apiFetch("/api/checklists", {
      method: "POST",
      body: JSON.stringify({ scheme_id: Number(selectedSchemeId) }),
    });
    loadAll();
  };

  const updateItemStatus = async (checklistId: number, itemId: number, status: string) => {
    await apiFetch(`/api/checklists/${checklistId}/items/${itemId}`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
    loadAll();
  };

  const deleteChecklist = async (id: number) => {
    await apiFetch(`/api/checklists/${id}`, { method: "DELETE" });
    loadAll();
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploadErr(null);
    setUploading(true);
    try {
      const form = new FormData();
      form.append("file", file);
      form.append("document_category", "business");
      form.append("is_synthetic_sample", "true");
      await apiFetch("/api/documents/upload", { method: "POST", body: form });
      loadAll();
    } catch (err: any) {
      setUploadErr(err?.message || "Upload failed");
    } finally {
      setUploading(false);
      e.target.value = "";
    }
  };

  const uploadSyntheticSample = async () => {
    setUploadErr(null);
    setUploading(true);
    try {
      const sampleContent =
        "SYNTHETIC DEMO DOCUMENT - DO NOT USE REAL AADHAAR/PAN\n" +
        "Applicant: Aarav Deshmukh (Synthetic)\n" +
        "Scheme Reference: PMEGP / Udyam Demo\n" +
        "Sample Redaction Test ID: 1234 5678 9012 | Sample PAN Pattern: ABCDE1234F\n" +
        "Domicile: Pune, Maharashtra\n";
      const blob = new Blob([sampleContent], { type: "text/plain" });
      const form = new FormData();
      form.append("file", blob, "synthetic_udyam_sample.txt");
      form.append("document_category", "business");
      form.append("is_synthetic_sample", "true");
      await apiFetch("/api/documents/upload", { method: "POST", body: form });
      await loadAll();
    } catch (err: any) {
      setUploadErr(err?.message || "Sample upload failed");
    } finally {
      setUploading(false);
    }
  };

  const rowsFromFields = (fields: Record<string, any> | undefined) =>
    Object.entries(fields || {}).map(([key, value]) => ({ key, value: String(value ?? "") }));

  const openOcrMapping = async (doc: any) => {
    setOcrErr(null);
    setOcrMsg(null);
    if (ocrDocId === doc.id) {
      setOcrDocId(null);
      setOcrEvidence(null);
      return;
    }
    setOcrDocId(doc.id);
    setOcrEvidence(null);
    setOcrBusy(true);
    try {
      const res = await apiFetch(`/api/v6/documents/${doc.id}/ocr-evidence`);
      setOcrEvidence(res);
      setOcrRows(rowsFromFields(res.fields));
      setOcrNotes(res.extraction?.notes || "");
    } catch (err: any) {
      setOcrErr(err?.message || "Could not load OCR evidence");
    } finally {
      setOcrBusy(false);
    }
  };

  const updateOcrRow = (idx: number, field: "key" | "value", value: string) => {
    setOcrRows((prev) => prev.map((row, i) => (i === idx ? { ...row, [field]: value } : row)));
  };

  const addOcrRow = () => {
    if (ocrRows.length >= 60) {
      setOcrErr("At most 60 fields can be mapped.");
      return;
    }
    setOcrRows((prev) => [...prev, { key: "", value: "" }]);
  };

  const removeOcrRow = (idx: number) => {
    setOcrRows((prev) => prev.filter((_, i) => i !== idx));
  };

  const saveOcrFields = async () => {
    if (!ocrDocId) return;
    setOcrErr(null);
    setOcrMsg(null);
    const fields: Record<string, string> = {};
    for (const row of ocrRows) {
      const key = row.key.trim();
      if (!key) continue;
      if (row.value.length > 500) {
        setOcrErr(`Value for "${key}" is too long (max 500 characters).`);
        return;
      }
      fields[key] = row.value;
    }
    setOcrBusy(true);
    try {
      const res = await apiFetch(`/api/v6/documents/${ocrDocId}/fields`, {
        method: "PUT",
        body: JSON.stringify({ fields, notes: ocrNotes }),
      });
      setOcrEvidence(res);
      setOcrRows(rowsFromFields(res.fields));
      setOcrMsg("Field mapping saved. Review and confirm the extraction again.");
      await loadAll();
    } catch (err: any) {
      setOcrErr(err?.message || "Could not save field mapping");
    } finally {
      setOcrBusy(false);
    }
  };

  const confirmExtraction = async (id: number) => {
    await apiFetch(`/api/documents/${id}/confirm`, { method: "POST" });
    if (ocrDocId === id) {
      try {
        const res = await apiFetch(`/api/v6/documents/${id}/ocr-evidence`);
        setOcrEvidence(res);
        setOcrRows(rowsFromFields(res.fields));
        setOcrNotes(res.extraction?.notes || "");
      } catch {
        // keep panel state if evidence refresh fails
      }
    }
    loadAll();
  };

  const deleteDocument = async (id: number) => {
    await apiFetch(`/api/documents/${id}`, { method: "DELETE" });
    if (ocrDocId === id) {
      setOcrDocId(null);
      setOcrEvidence(null);
    }
    loadAll();
  };

  if (loading || !user) return <div className="py-12 text-center text-sm text-slate-500">Loading Document Center...</div>;

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold">Document intelligence</h1>
          <Link href="/office" className="text-sm font-semibold text-teal-800 dark:text-teal-300 underline">Edit, share or redact documents</Link>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Track required documents per scheme. Do NOT upload real Aadhaar, PAN, or bank passbooks — use synthetic samples for testing.
          </p>
        </div>
        <div className="flex flex-wrap gap-2 min-w-0">
          <select
            aria-label="Select Scheme for Checklist"
            value={selectedSchemeId}
            onChange={(e) => setSelectedSchemeId(e.target.value)}
            className="max-w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 px-3 py-2 text-sm"
          >
            <option value="">Select scheme...</option>
            {schemes.map((s) => (
              <option key={s.id} value={s.id}>{s.short_name}</option>
            ))}
          </select>
          <button
            onClick={createChecklist}
            disabled={!selectedSchemeId}
            className="px-4 py-2 rounded-lg bg-navy-900 text-white text-sm font-semibold inline-flex items-center gap-1.5 disabled:opacity-50"
          >
            <FolderPlus className="h-4 w-4" /> New Checklist
          </button>
        </div>
      </div>

      {/* Checklists */}
      <div className="space-y-4">
        {checklists.map((chk) => (
          <div key={chk.id} className="card-surface rounded-xl p-5 space-y-3">
            <div className="flex items-center justify-between gap-3">
              <div>
                <h2 className="font-bold text-lg">{chk.title}</h2>
                <p className="text-xs text-slate-500">
                  Progress: {chk.completed_count}/{chk.total_count} ({chk.progress_percent}%)
                </p>
              </div>
              <button onClick={() => deleteChecklist(chk.id)} className="text-xs text-rose-600 inline-flex items-center gap-1">
                <Trash2 className="h-3.5 w-3.5" /> Delete
              </button>
            </div>
            <div className="w-full h-2 rounded-full bg-slate-100 dark:bg-navy-900 overflow-hidden">
              <div className="h-full bg-teal-600" style={{ width: `${chk.progress_percent}%` }} />
            </div>
            <div className="space-y-2">
              {chk.items.map((it: any) => (
                <div key={it.id} className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 rounded-lg border border-slate-200 dark:border-slate-800 p-3 text-sm">
                  <div>
                    <p className="font-medium">{it.document_name}</p>
                    <p className="text-xs text-slate-500">
                      {it.category} • {it.is_mandatory ? "Mandatory" : "Optional"} {it.notes ? `— ${it.notes}` : ""}
                    </p>
                  </div>
                  <select
                    aria-label="Document Status"
                    value={it.status}
                    onChange={(e) => updateItemStatus(chk.id, it.id, e.target.value)}
                    className="max-w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 px-2.5 py-1.5 text-xs font-semibold"
                  >
                    <option value="PENDING">PENDING</option>
                    <option value="AVAILABLE">AVAILABLE</option>
                    <option value="NOT_APPLICABLE">NOT APPLICABLE</option>
                  </select>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>

      {/* Safe Local Document Intelligence */}
      <div className="card-surface rounded-xl p-5 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="font-bold text-lg">Local Document Extraction & Sensitive-ID Redaction</h2>
            <p className="text-xs text-slate-500">
              Extracts text locally from PDF/TXT files (never sent to external cloud APIs) and automatically redacts 12-digit IDs and PAN patterns.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={uploadSyntheticSample}
              className="px-3 py-2 rounded-lg border border-teal-600 text-teal-600 text-xs font-semibold"
            >
              Test Synthetic Sample
            </button>
            <label className="px-4 py-2 rounded-lg bg-teal-600 hover:bg-teal-500 text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer">
              <FileUp className="h-4 w-4" /> {uploading ? "Processing..." : "Upload PDF / Image / TXT"}
              <input type="file" accept=".pdf,.png,.jpg,.jpeg,.txt" onChange={handleFileUpload} className="hidden" />
            </label>
          </div>
        </div>
        {uploadErr && <p className="text-xs text-rose-600">{uploadErr}</p>}

        <div className="space-y-3">
          <div className="flex flex-wrap items-center gap-3 text-sm"><input aria-label={t(lang,"search_docs")} type="search" placeholder={t(lang,"search_docs")} value={query} onChange={e=>search(e.target.value)} className="flex-1 bg-transparent border rounded-lg px-3 py-2"/>
          <label><input type="checkbox" checked={pending} onChange={e=>filterPending(e.target.checked)}/> Awaiting confirmation</label></div>
          {!uploads.some(d=>d.original_filename.toLowerCase().includes(query.toLowerCase())&&(!pending||!d.extraction?.user_confirmed))&&<p>{t(lang,"no_files")}</p>}
          {uploads.filter(d=>d.original_filename.toLowerCase().includes(query.toLowerCase())&&(!pending||!d.extraction?.user_confirmed)).map((doc) => (
            <div key={doc.id} className="rounded-lg border border-slate-200 dark:border-slate-800 p-4 space-y-2 text-xs">
              <div className="flex items-center justify-between gap-2">
                <span className="font-bold text-sm">{doc.original_filename}</span>
                <div className="flex items-center gap-2">
                  {doc.extraction && !doc.extraction.user_confirmed && (
                    <button
                      onClick={() => confirmExtraction(doc.id)}
                      className="px-2.5 py-1 rounded bg-emerald-600 text-white font-semibold inline-flex items-center gap-1"
                    >
                      <CheckCircle2 className="h-3 w-3" /> Confirm
                    </button>
                  )}
                  <button onClick={() => deleteDocument(doc.id)} className="text-rose-600 font-semibold">
                    Delete
                  </button>
                </div>
              </div>
              {doc.extraction && (
                <>
                  <p className="text-slate-500">
                    Method: {doc.extraction.method} · OCR Available: {doc.extraction.ocr_available ? "Yes" : "No"} · Confirmed:{" "}
                    {doc.extraction.user_confirmed ? "Yes" : "Pending"}
                  </p>
                  <pre className="whitespace-pre-wrap rounded bg-slate-50 dark:bg-navy-900 p-3 text-xs overflow-x-auto">
                    {doc.extraction.extracted_text_redacted}
                  </pre>
                </>
              )}
              <div className="pt-1">
                <button
                  type="button"
                  aria-expanded={ocrDocId === doc.id}
                  aria-label={`OCR evidence and field mapping for ${doc.original_filename}`}
                  onClick={() => openOcrMapping(doc)}
                  className="px-2.5 py-1 rounded border border-teal-600 text-teal-800 dark:text-teal-200 font-semibold"
                >
                  {ocrDocId === doc.id ? "Hide OCR evidence & field mapping" : "OCR evidence & field mapping"}
                </button>
              </div>
              {ocrDocId === doc.id && (
                <div data-testid="ocr-evidence-panel" className="rounded-lg border border-teal-200 dark:border-teal-800 p-3 space-y-3 bg-teal-50/40 dark:bg-teal-950/10">
                  {ocrBusy && !ocrEvidence ? <p>Loading OCR evidence...</p> : ocrEvidence ? (
                    <>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                        <p><strong>Extraction method:</strong> {ocrEvidence.extraction?.method || ocrEvidence.extraction_method || "not extracted"}</p>
                        <p><strong>OCR available:</strong> {ocrEvidence.extraction?.ocr_available || ocrEvidence.ocr_available ? "Yes" : "No"}</p>
                        <p><strong>Redaction applied:</strong> {ocrEvidence.extraction?.redaction_applied ? "Yes" : "No"}</p>
                        <p><strong>User confirmed:</strong> {ocrEvidence.user_confirmed ? "Yes" : "Pending"}</p>
                        <p className="md:col-span-2 break-all"><strong>Text SHA-256:</strong> <span className="font-mono">{ocrEvidence.extraction?.text_sha256 || "n/a"}</span></p>
                      </div>
                      {ocrEvidence.extraction?.text_excerpt && (
                        <div>
                          <p className="font-semibold">Redacted text excerpt (evidence)</p>
                          <pre className="mt-1 whitespace-pre-wrap rounded bg-[var(--bg-surface)] p-2 max-h-32 overflow-auto">{ocrEvidence.extraction.text_excerpt}</pre>
                        </div>
                      )}
                      {ocrMsg && <p role="status" className="text-emerald-700 dark:text-emerald-300">{ocrMsg}</p>}
                      {ocrErr && <p role="alert" className="text-rose-600">{ocrErr}</p>}
                      <fieldset className="space-y-2">
                        <legend className="font-semibold">Editable field mapping ({ocrRows.length}/60)</legend>
                        <p className="text-[11px] text-[var(--text-muted)]">Edit keys/values extracted from your upload (for example expiry_date = 2026-12-31). Saving always resets confirmation so you can review again.</p>
                        {ocrRows.map((row, idx) => (
                          <div key={idx} className="grid grid-cols-1 sm:grid-cols-[minmax(0,0.8fr)_minmax(0,1.2fr)_auto] gap-2 items-center">
                            <input aria-label={`Field key ${idx + 1}`} placeholder="expiry_date" value={row.key} onChange={(e) => updateOcrRow(idx, "key", e.target.value)} maxLength={64} className="w-full rounded border border-slate-300 dark:border-slate-700 bg-transparent px-2 py-1.5" />
                            <input aria-label={`Field value ${idx + 1}`} placeholder="2026-12-31" value={row.value} onChange={(e) => updateOcrRow(idx, "value", e.target.value)} maxLength={500} className="w-full rounded border border-slate-300 dark:border-slate-700 bg-transparent px-2 py-1.5" />
                            <button type="button" aria-label={`Remove field ${idx + 1}`} onClick={() => removeOcrRow(idx)} className="text-rose-600 px-2 py-1.5"><Trash2 className="h-3.5 w-3.5" /></button>
                          </div>
                        ))}
                        <button type="button" onClick={addOcrRow} className="inline-flex items-center gap-1 rounded border border-teal-600 text-teal-800 dark:text-teal-200 px-2.5 py-1 font-semibold"><Plus className="h-3.5 w-3.5" /> Add field</button>
                      </fieldset>
                      <div>
                        <label htmlFor={`ocr-notes-${doc.id}`} className="block font-semibold">Mapping notes (optional)</label>
                        <textarea id={`ocr-notes-${doc.id}`} aria-label="Mapping notes" value={ocrNotes} onChange={(e) => setOcrNotes(e.target.value)} maxLength={500} rows={2} placeholder="Reviewed against screenshot/form evidence" className="mt-1 w-full rounded border border-slate-300 dark:border-slate-700 bg-transparent px-2 py-1.5" />
                      </div>
                      <button type="button" onClick={saveOcrFields} disabled={ocrBusy} className="inline-flex items-center gap-1 rounded-lg bg-teal-700 hover:bg-teal-800 text-white px-3 py-1.5 font-semibold disabled:opacity-50"><Save className="h-3.5 w-3.5" /> {ocrBusy ? "Saving..." : "Save field mapping"}</button>
                    </>
                  ) : null}
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
