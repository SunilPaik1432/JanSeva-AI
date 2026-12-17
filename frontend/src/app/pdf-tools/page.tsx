"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Archive, FileCheck2, Scissors } from "lucide-react";
import { apiFetch, getApiBase, getStoredToken } from "@/lib/api";
import { useApp } from "@/context/AppContext";

export default function PdfToolsPage() {
  const router = useRouter();
  const { user, loading } = useApp();
  const [caps, setCaps] = useState<any>(null);
  const [docs, setDocs] = useState<any[]>([]);
  const [selectedDocIds, setSelectedDocIds] = useState<number[]>([]);
  const [bundleTitle, setBundleTitle] = useState("My Application Document Bundle");
  const [bundleResult, setBundleResult] = useState<any>(null);
  const [inspectResult, setInspectResult] = useState<any>(null);
  const [diffA, setDiffA] = useState("Scheme Eligibility v1: Minimum age 18 years.\nMax Loan: ₹10 Lakh.");
  const [diffB, setDiffB] = useState("Scheme Eligibility v2: Minimum age 18 years.\nMax Loan: ₹20 Lakh (Tarun Plus).");
  const [diffRes, setDiffRes] = useState<any>(null);
  const [vaultAudit, setVaultAudit] = useState<any>(null);

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
      return;
    }
    if (user) {
      apiFetch("/api/document-tools/capabilities").then(setCaps).catch(() => {});
      apiFetch("/api/documents").then(setDocs).catch(() => {});
    }
  }, [user, loading, router]);

  const inspectPdf = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const form = new FormData();
    form.append("file", file);
    const res = await apiFetch("/api/document-tools/inspect", { method: "POST", body: form });
    setInspectResult(res);
  };

  const mergePdfs = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files || files.length < 2) return;
    const form = new FormData();
    Array.from(files).forEach((f) => form.append("files", f));
    const token = getStoredToken();
    const res = await fetch(`${getApiBase()}/api/document-tools/merge`, {
      method: "POST",
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      body: form,
      credentials: "include",
    });
    const blob = await res.blob();
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "janseva_merged.pdf";
    a.click();
  };

  const buildBundle = async () => {
    if (selectedDocIds.length === 0) return;
    const res = await apiFetch("/api/document-tools/bundle", {
      method: "POST",
      body: JSON.stringify({ title: bundleTitle, document_ids: selectedDocIds }),
    });
    setBundleResult(res);
  };

  const downloadBundle = async (id: number) => {
    const token = getStoredToken();
    const res = await fetch(`${getApiBase()}/api/document-tools/bundles/${id}/download`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      credentials: "include",
    });
    const blob = await res.blob();
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `janseva_bundle_${id}.zip`;
    a.click();
  };

  if (loading || !user) return <div className="py-12 text-center text-sm text-slate-500">Loading Document Tools...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold inline-flex items-center gap-2">
          <Scissors className="h-6 w-6 text-teal-600" /> JanSeva Document & PDF Utility Center
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          Local PDF inspection, merging, and encrypted-vault ZIP bundle creation. Password-protected PDFs are never bypassed.
        </p>
      </div>

      {caps && (
        <div className="card-surface rounded-xl p-4 text-xs flex flex-wrap gap-4">
          <span><strong>OCR Engine:</strong> {caps.ocr?.available ? `Online (${(caps.ocr.languages || []).join(", ")})` : "Unavailable"}</span>
          <span><strong>Local Vault Encryption:</strong> {caps.vault_encryption_enabled ? "Fernet AES-128-CBC + HMAC" : "Disabled"}</span>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold flex items-center gap-2"><FileCheck2 className="h-4 w-4 text-teal-600" /> Inspect & Merge Local PDFs</h2>
          <label className="block text-xs">
            <span className="font-semibold block mb-1">Inspect PDF Metadata & Signatures</span>
            <input type="file" accept=".pdf" onChange={inspectPdf} className="text-xs" />
          </label>
          {inspectResult && (
            <div className="rounded bg-slate-50 dark:bg-navy-900 p-3 text-xs">
              Pages: {inspectResult.page_count} • Title: {inspectResult.title || "N/A"}
              {inspectResult.signature_warning && <p className="text-amber-700 mt-1">{inspectResult.signature_warning}</p>}
            </div>
          )}

          <label className="block text-xs pt-2">
            <span className="font-semibold block mb-1">Merge 2+ PDFs (Downloads automatically)</span>
            <input type="file" accept=".pdf" multiple onChange={mergePdfs} className="text-xs" />
          </label>
        </div>

        <div className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold flex items-center gap-2"><Archive className="h-4 w-4 text-navy-900 dark:text-teal-400" /> Application Document Bundle (ZIP)</h2>
          <input value={bundleTitle} onChange={(e) => setBundleTitle(e.target.value)} className="w-full rounded-lg border px-3 py-1.5 text-sm bg-transparent" />
          <div className="space-y-1 max-h-40 overflow-y-auto text-xs">
            {docs.length === 0 ? (
              <p className="text-slate-500">Upload or generate a synthetic document in Document Center first.</p>
            ) : docs.map((d) => (
              <label key={d.id} className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={selectedDocIds.includes(d.id)}
                  onChange={(e) =>
                    setSelectedDocIds((prev) => e.target.checked ? [...prev, d.id] : prev.filter((x) => x !== d.id))
                  }
                />
                <span>{d.original_filename}</span>
              </label>
            ))}
          </div>
          <button onClick={buildBundle} disabled={selectedDocIds.length === 0} className="px-4 py-2 rounded-lg bg-navy-900 text-white text-xs font-semibold disabled:opacity-50">
            Create ZIP Bundle with Manifest
          </button>
          {bundleResult && (
            <button onClick={() => downloadBundle(bundleResult.id)} className="ml-2 px-4 py-2 rounded-lg bg-teal-600 text-white text-xs font-semibold">
              Download Bundle ZIP
            </button>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card-surface rounded-xl p-5 space-y-3 text-xs">
          <h2 className="font-bold text-sm">Document Text Diff Comparison</h2>
          <textarea value={diffA} onChange={(e) => setDiffA(e.target.value)} rows={3} className="w-full border rounded p-2 bg-transparent" />
          <textarea value={diffB} onChange={(e) => setDiffB(e.target.value)} rows={3} className="w-full border rounded p-2 bg-transparent" />
          <button
            onClick={async () => setDiffRes(await apiFetch("/api/docs-pro/compare", { method: "POST", body: JSON.stringify({ text_a: diffA, text_b: diffB }) }))}
            className="px-3 py-1.5 rounded bg-teal-600 text-white font-semibold"
          >
            Compare Differences
          </button>
          <button
            onClick={async () => {
              const token = getStoredToken();
              const res = await fetch(`${getApiBase()}/api/v4/office/export-docx`, {
                method: "POST",
                headers: { "Content-Type": "application/json", ...(token ? { Authorization: `Bearer ${token}` } : {}) },
                credentials: "include",
                body: JSON.stringify({ title: "JanSeva Office Draft", body_text: diffB }),
              });
              const blob = await res.blob();
              const a = document.createElement("a");
              a.href = URL.createObjectURL(blob);
              a.download = "janseva_draft.docx";
              a.click();
            }}
            className="ml-2 px-3 py-1.5 rounded border font-semibold"
          >
            Export Word DOCX
          </button>
          {diffRes && (
            <pre className="bg-slate-50 dark:bg-navy-900 p-2 rounded overflow-auto max-h-40">
              Similarity: {diffRes.similarity_percent}% (+{diffRes.added_lines} / -{diffRes.removed_lines}){"\n"}{(diffRes.diff_lines || []).join("\n")}
            </pre>
          )}
        </div>

        <div className="card-surface rounded-xl p-5 space-y-3 text-xs">
          <h2 className="font-bold text-sm">Vault SHA-256 Duplicate & Metadata Inspector</h2>
          <button onClick={async () => setVaultAudit(await apiFetch("/api/docs-pro/inspect-vault"))} className="px-3 py-1.5 rounded bg-navy-900 text-white font-semibold">
            Scan Encrypted Vault for Hashes & Duplicates
          </button>
          {vaultAudit && (
            <div className="space-y-2 max-h-48 overflow-auto">
              <p>Scanned: <strong>{vaultAudit.documents?.length || 0}</strong> documents • Duplicate Groups: <strong>{vaultAudit.duplicate_groups?.length || 0}</strong></p>
              {(vaultAudit.documents || []).map((d: any) => (
                <div key={d.id} className="border rounded p-2">
                  <div className="font-semibold">{d.original_filename} ({d.file_size_bytes} B)</div>
                  <div className="text-[10px] font-mono text-slate-500 break-all">SHA256: {d.sha256}</div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
