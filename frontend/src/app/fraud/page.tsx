"use client";

import React, { useState } from "react";
import { ShieldAlert, AlertTriangle, CheckCircle2 } from "lucide-react";
import { apiFetch } from "@/lib/api";

export default function FraudAwarenessPage() {
  const [text, setText] = useState("");
  const [url, setUrl] = useState("");
  const [result, setResult] = useState<any>(null);
  const [busy, setBusy] = useState(false);

  const analyze = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    try {
      const res = await apiFetch("/api/fraud/analyze", {
        method: "POST",
        body: JSON.stringify({ text, url: url || null, use_ai_explanation: false }),
      });
      setResult(res);
    } finally {
      setBusy(false);
    }
  };

  const loadScamExample = () => {
    setText(
      "URGENT! Congratulations, you have guaranteed 100% government loan approval under PM MUDRA. Pay Rs 1500 advance processing fee via UPI and share your OTP within 2 hours."
    );
    setUrl("https://pmkisan-claim-bonus.xyz/apply");
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold inline-flex items-center gap-2">
          <ShieldAlert className="h-6 w-6 text-saffron-500" /> Fraud Awareness & Suspicious Offer Analyzer
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          Paste a suspicious WhatsApp/SMS message or loan URL. JanSeva AI inspects text patterns locally and NEVER visits external URLs.
        </p>
      </div>

      <form onSubmit={analyze} className="card-surface rounded-xl p-5 space-y-4">
        <div className="flex justify-end">
          <button type="button" onClick={loadScamExample} className="text-xs font-semibold text-teal-600 hover:underline">
            Load Suspicious Sample Message
          </button>
        </div>
        <div>
          <label className="block text-xs font-semibold mb-1">Message / Loan Offer / Scheme Claim</label>
          <textarea
            rows={4}
            required
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Paste suspicious SMS, WhatsApp text, or agent message..."
            className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent p-3 text-sm"
          />
        </div>
        <div>
          <label className="block text-xs font-semibold mb-1">Website URL (Optional)</label>
          <input
            type="text"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            placeholder="e.g. https://example-lookalike.xyz"
            className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm"
          />
        </div>
        <button
          type="submit"
          disabled={busy || !text.trim()}
          className="px-5 py-2.5 rounded-lg bg-navy-900 text-white text-sm font-semibold"
        >
          {busy ? "Analyzing..." : "Analyze Warning Signs"}
        </button>
      </form>

      {result && (
        <div className="card-surface rounded-xl p-5 space-y-4">
          <div className="flex items-center gap-2">
            {result.indicators.length > 0 ? (
              <AlertTriangle className="h-5 w-5 text-rose-600" />
            ) : (
              <CheckCircle2 className="h-5 w-5 text-emerald-600" />
            )}
            <h2 className="font-bold text-lg">{result.classification}</h2>
          </div>
          <p className="text-sm">{result.summary}</p>

          {result.indicators.length > 0 && (
            <div className="space-y-2">
              {result.indicators.map((ind: any, idx: number) => (
                <div key={idx} className="rounded-lg border border-rose-200 bg-rose-50/60 dark:bg-rose-950/30 p-3 text-xs">
                  <p className="font-bold text-rose-700 dark:text-rose-300">
                    [{ind.severity}] {ind.title}
                  </p>
                  <p className="mt-0.5 text-slate-700 dark:text-slate-300">{ind.detail}</p>
                </div>
              ))}
            </div>
          )}

          <div className="border-t dark:border-slate-800 pt-3 text-xs space-y-1">
            <p className="font-semibold">Recommended Safe Next Steps</p>
            <ul className="list-disc pl-5 space-y-1 text-slate-600 dark:text-slate-400">
              {result.official_verification_suggestions.map((s: string, i: number) => (
                <li key={i}>{s}</li>
              ))}
            </ul>
            <p className="text-[11px] text-amber-700 dark:text-amber-300 pt-2">{result.disclaimer}</p>
          </div>
        </div>
      )}
    </div>
  );
}
