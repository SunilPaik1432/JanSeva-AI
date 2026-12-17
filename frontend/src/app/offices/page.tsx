"use client";

import React, { useEffect, useState } from "react";
import { Building2, ExternalLink } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { VerificationBadge } from "@/components/StatusBadges";

export default function OfficesDirectoryPage() {
  const [locations, setLocations] = useState<any>(null);
  const [offices, setOffices] = useState<any[]>([]);
  const [stateFilter, setStateFilter] = useState("");

  useEffect(() => {
    apiFetch("/api/locations").then(setLocations).catch(() => {});
  }, []);

  useEffect(() => {
    const qs = stateFilter ? `?state=${encodeURIComponent(stateFilter)}` : "";
    apiFetch(`/api/offices${qs}`).then(setOffices).catch(() => {});
  }, [stateFilter]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold inline-flex items-center gap-2">
          <Building2 className="h-6 w-6 text-teal-600" /> State Services & Verified Office Directory
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          {locations?.note || "Verified official portals and directory references. No fabricated local addresses or phone numbers."}
        </p>
      </div>

      <div className="card-surface rounded-xl p-4 flex flex-wrap items-center gap-3">
        <label className="text-xs font-semibold">Select State / Scope:</label>
        <select
          value={stateFilter}
          onChange={(e) => setStateFilter(e.target.value)}
          className="rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 px-3 py-2 text-sm"
        >
          <option value="">All States & Central Portals</option>
          {(locations?.states || []).map((st: any) => (
            <option key={st.name} value={st.name}>{st.name}</option>
          ))}
        </select>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {offices.map((o) => (
          <div key={o.id} className="card-surface rounded-xl p-5 space-y-2">
            <div className="flex items-start justify-between gap-2">
              <h2 className="font-bold text-base">{o.name}</h2>
              <VerificationBadge status={o.verification_status} />
            </div>
            <p className="text-xs font-semibold text-teal-600">{o.service_category} • {o.state} ({o.district})</p>
            {o.address && <p className="text-xs text-slate-600 dark:text-slate-400">{o.address}</p>}
            {o.contact_number && <p className="text-xs font-semibold">Helpline: {o.contact_number}</p>}
            <a href={o.official_website} target="_blank" rel="noreferrer" className="text-xs text-teal-600 underline inline-flex items-center gap-1">
              Visit Official Directory <ExternalLink className="h-3.5 w-3.5" />
            </a>
          </div>
        ))}
      </div>
    </div>
  );
}
