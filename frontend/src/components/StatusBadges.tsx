"use client";

import React from "react";
import { ShieldCheck, ShieldAlert, HelpCircle, CheckCircle2, XCircle, Clock } from "lucide-react";

export function VerificationBadge({ status }: { status: string }) {
  const s = (status || "UNVERIFIED").toUpperCase();
  if (s === "VERIFIED") {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-semibold text-emerald-700 border border-emerald-200 dark:bg-emerald-950/50 dark:text-emerald-300 dark:border-emerald-800">
        <ShieldCheck className="h-3.5 w-3.5" />
        VERIFIED
      </span>
    );
  }
  if (s === "PARTIALLY_VERIFIED") {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 px-2.5 py-0.5 text-xs font-semibold text-amber-800 border border-amber-200 dark:bg-amber-950/50 dark:text-amber-300 dark:border-amber-800">
        <Clock className="h-3.5 w-3.5" />
        PARTIALLY VERIFIED
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 rounded-full bg-rose-50 px-2.5 py-0.5 text-xs font-semibold text-rose-700 border border-rose-200 dark:bg-rose-950/50 dark:text-rose-300 dark:border-rose-800">
      <ShieldAlert className="h-3.5 w-3.5" />
      {s}
    </span>
  );
}

export function EligibilityStatusBadge({ status }: { status: string }) {
  switch (status) {
    case "LIKELY_ELIGIBLE":
      return (
        <span className="inline-flex items-center gap-1 rounded-full bg-emerald-100 px-2.5 py-0.5 text-xs font-semibold text-emerald-800 dark:bg-emerald-900/50 dark:text-emerald-200">
          <CheckCircle2 className="h-3.5 w-3.5" /> Likely Eligible
        </span>
      );
    case "POTENTIALLY_ELIGIBLE":
      return (
        <span className="inline-flex items-center gap-1 rounded-full bg-teal-50 px-2.5 py-0.5 text-xs font-semibold text-teal-700 border border-teal-200 dark:bg-teal-950/40 dark:text-teal-300">
          <HelpCircle className="h-3.5 w-3.5" /> Potentially Eligible
        </span>
      );
    case "NOT_MATCHED":
      return (
        <span className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-semibold text-slate-600 dark:bg-slate-800 dark:text-slate-300">
          <XCircle className="h-3.5 w-3.5" /> Not Matched
        </span>
      );
    case "MANUAL_VERIFICATION_REQUIRED":
      return (
        <span className="inline-flex items-center gap-1 rounded-full bg-amber-100 px-2.5 py-0.5 text-xs font-semibold text-amber-800 dark:bg-amber-900/50 dark:text-amber-200">
          <ShieldAlert className="h-3.5 w-3.5" /> Manual Verification Required
        </span>
      );
    default:
      return (
        <span className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-semibold text-slate-700 dark:bg-slate-800 dark:text-slate-300">
          <HelpCircle className="h-3.5 w-3.5" /> Insufficient Info
        </span>
      );
  }
}
