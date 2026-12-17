"use client";

import React, { useEffect, useState } from "react";
import { AlertTriangle, ExternalLink, HeartHandshake, Shield } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { InfoCallout, PageHeader } from "@/components/ui/EnterpriseUI";

export default function PublicServicesWelfarePage() {
  const [dirs, setDirs] = useState<any>(null);
  const [qrInput, setQrInput] = useState("https://bit.ly/suspicious-grant-claim");
  const [qrRes, setQrRes] = useState<any>(null);

  useEffect(() => {
    apiFetch("/api/v4/domains/directories").then(setDirs).catch(() => {});
  }, []);

  const inspectQr = async () => {
    setQrRes(await apiFetch("/api/v4/office/inspect-qr", { method: "POST", body: JSON.stringify({ payload_text: qrInput }) }));
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Rural Development, Social Welfare, Compliance & Disaster Readiness"
        subtitle="Verified portals for MGNREGA, SVAMITVA, NSAP Pensions, e-Shram, UDID Disability, PM Ujjwala, Tax Compliance, and NDMA SACHET alerts."
        icon={HeartHandshake}
        badge="Public Safety & Welfare"
      />

      <InfoCallout title="Emergency & Alert Notice" tone="warning">
        JanSeva AI never simulates official emergency alerts or dispatches emergency services. Verify live alerts exclusively on{" "}
        <a href="https://sachet.ndma.gov.in" target="_blank" rel="noreferrer" className="underline font-bold">sachet.ndma.gov.in</a>{" "}
        or call National Emergency Helpline <strong>112</strong> / Cyber Crime Helpline <strong>1930</strong>.
      </InfoCallout>

      {dirs && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="card-surface p-5 space-y-3 text-xs">
            <h2 className="font-bold text-sm">Rural & Social Safety Portals</h2>
            {(dirs.rural_social_safety_portals || []).map((p: any, i: number) => (
              <div key={i} className="rounded border border-[var(--border-subtle)] p-3 flex justify-between items-center gap-2">
                <div>
                  <div className="font-bold">{p.name}</div>
                  <div className="text-[var(--text-muted)]">{p.authority}</div>
                </div>
                <a href={p.url} target="_blank" rel="noreferrer" className="text-teal-600 underline inline-flex items-center gap-1 shrink-0">
                  Official Portal <ExternalLink className="h-3 w-3" />
                </a>
              </div>
            ))}
          </div>

          <div className="card-surface p-5 space-y-3 text-xs">
            <h2 className="font-bold text-sm inline-flex items-center gap-1.5"><AlertTriangle className="h-4 w-4 text-amber-600" /> NDMA Disaster Preparedness & Compliance Portals</h2>
            {(dirs.disaster_portals || []).map((p: any, i: number) => (
              <div key={i} className="rounded border border-amber-200 dark:border-amber-800 p-3 flex justify-between items-start gap-2">
                <div>
                  <div className="font-bold">{p.name}</div>
                  <div className="text-[var(--text-secondary)]">{p.notes}</div>
                </div>
                <a href={p.url} target="_blank" rel="noreferrer" className="text-teal-600 underline shrink-0">Open</a>
              </div>
            ))}
            <h3 className="font-bold pt-2">Recommended Emergency Kit Checklist</h3>
            <ul className="list-disc pl-4 space-y-1 text-[var(--text-secondary)]">
              {(dirs.disaster_emergency_kit || []).map((k: string, idx: number) => <li key={idx}>{k}</li>)}
            </ul>
          </div>
        </div>
      )}

      <div className="card-surface p-5 space-y-3 text-xs">
        <h2 className="font-bold text-sm inline-flex items-center gap-1.5"><Shield className="h-4 w-4 text-teal-600" /> QR Payload & URL Safety Checker</h2>
        <div className="flex gap-2">
          <input value={qrInput} onChange={(e) => setQrInput(e.target.value)} className="flex-1 border rounded px-3 py-2 bg-transparent" />
          <button onClick={inspectQr} className="px-4 py-2 rounded-lg bg-navy-900 text-white font-semibold">Inspect Safety</button>
        </div>
        {qrRes && (
          <div className="rounded border border-[var(--border-subtle)] p-3 space-y-1">
            <div>Assessment: <strong>{qrRes.safety_assessment}</strong> • Official .gov.in/.nic.in: <strong>{String(qrRes.is_official_gov_domain)}</strong> • Shortener Detected: <strong>{String(qrRes.is_shortened_url)}</strong></div>
          </div>
        )}
      </div>
    </div>
  );
}
