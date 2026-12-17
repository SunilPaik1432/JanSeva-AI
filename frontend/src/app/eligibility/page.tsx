"use client";

import React, { useState } from "react";
import Link from "next/link";
import { ArrowLeft, ArrowRight, CheckCircle2, FileDown } from "lucide-react";
import { apiFetch, getApiBase, getStoredToken } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { EligibilityStatusBadge, VerificationBadge } from "@/components/StatusBadges";

export default function EligibilityWizardPage() {
  const { user, lang } = useApp();
  const [step, setStep] = useState(1);
  const [profile, setProfile] = useState<Record<string, any>>({
    age: 26,
    state: "Maharashtra",
    residence_type: "urban",
    is_student: false,
    is_farmer: false,
    owns_business: true,
    enterprise_type: "manufacturing",
    annual_income_inr: 250000,
    is_taxpayer: false,
    has_landholding: false,
  });
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const runEvaluation = async () => {
    setLoading(true);
    try {
      const res = await apiFetch("/api/eligibility/evaluate", {
        method: "POST",
        body: JSON.stringify({
          title: `Eligibility Wizard (${profile.state || "India"})`,
          save_assessment: Boolean(user),
          profile,
        }),
      });
      setResult(res);
      setStep(4);
    } finally {
      setLoading(false);
    }
  };

  const exportPdf = async () => {
    if (!user || !result?.assessment_id) return;
    const rep = await apiFetch("/api/reports", {
      method: "POST",
      body: JSON.stringify({
        report_type: "eligibility_summary",
        assessment_id: result.assessment_id,
        language: lang,
        title: "JanSeva Eligibility Summary",
      }),
    });
    const token = getStoredToken();
    const res = await fetch(`${getApiBase()}/api/reports/${rep.id}/download`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      credentials: "include",
    });
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `janseva_eligibility_${rep.id}.pdf`;
    a.click();
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Deterministic Eligibility Wizard</h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          No Aadhaar, PAN, or bank numbers required. Unknown fields are never assumed eligible.
        </p>
      </div>

      {/* Stepper */}
      <div className="grid grid-cols-4 gap-2 text-xs font-semibold">
        {["1. Profile & Location", "2. Role & Occupation", "3. Income & Assets", "4. Screening Results"].map((label, idx) => (
          <div
            key={label}
            className={`rounded-lg px-3 py-2 text-center border ${
              step === idx + 1
                ? "bg-navy-900 text-white border-navy-900"
                : step > idx + 1
                ? "bg-teal-50 text-teal-700 border-teal-200 dark:bg-teal-950/30 dark:text-teal-300"
                : "border-slate-200 dark:border-slate-800 text-slate-500"
            }`}
          >
            {label}
          </div>
        ))}
      </div>

      {step === 1 && (
        <div className="card-surface rounded-xl p-6 space-y-4">
          <h2 className="font-bold text-lg">Step 1: Basic Profile & Location</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-semibold mb-1">Age (Years)</label>
              <input
                type="number"
                min={1}
                max={105}
                value={profile.age ?? ""}
                onChange={(e) => setProfile({ ...profile, age: e.target.value ? Number(e.target.value) : null })}
                className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">State / UT</label>
              <select
                value={profile.state}
                onChange={(e) => setProfile({ ...profile, state: e.target.value })}
                className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 px-3 py-2 text-sm"
              >
                <option value="Maharashtra">Maharashtra</option>
                <option value="Karnataka">Karnataka</option>
                <option value="Gujarat">Gujarat</option>
                <option value="Uttar Pradesh">Uttar Pradesh</option>
                <option value="Other">Other State / UT</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">Residence Area</label>
              <select
                value={profile.residence_type}
                onChange={(e) => setProfile({ ...profile, residence_type: e.target.value })}
                className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 px-3 py-2 text-sm"
              >
                <option value="urban">Urban</option>
                <option value="rural">Rural</option>
              </select>
            </div>
          </div>
          <div className="flex justify-end">
            <button onClick={() => setStep(2)} className="px-5 py-2 rounded-lg bg-navy-900 text-white text-sm font-semibold inline-flex items-center gap-1.5">
              Next <ArrowRight className="h-4 w-4" />
            </button>
          </div>
        </div>
      )}

      {step === 2 && (
        <div className="card-surface rounded-xl p-6 space-y-4">
          <h2 className="font-bold text-lg">Step 2: Occupation & Citizen Category</h2>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-sm">
            <label className="flex items-center gap-2 rounded-lg border p-3 cursor-pointer">
              <input
                type="checkbox"
                checked={Boolean(profile.is_student)}
                onChange={(e) => setProfile({ ...profile, is_student: e.target.checked })}
              />
              <span>Enrolled Student</span>
            </label>
            <label className="flex items-center gap-2 rounded-lg border p-3 cursor-pointer">
              <input
                type="checkbox"
                checked={Boolean(profile.is_farmer)}
                onChange={(e) => setProfile({ ...profile, is_farmer: e.target.checked })}
              />
              <span>Farmer / Agricultural Producer</span>
            </label>
            <label className="flex items-center gap-2 rounded-lg border p-3 cursor-pointer">
              <input
                type="checkbox"
                checked={Boolean(profile.owns_business)}
                onChange={(e) => setProfile({ ...profile, owns_business: e.target.checked })}
              />
              <span>Business / Aspiring Entrepreneur</span>
            </label>
          </div>
          {profile.owns_business && (
            <div>
              <label className="block text-xs font-semibold mb-1">Enterprise Sector</label>
              <select
                value={profile.enterprise_type}
                onChange={(e) => setProfile({ ...profile, enterprise_type: e.target.value })}
                className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 px-3 py-2 text-sm"
              >
                <option value="manufacturing">Manufacturing / Food Processing</option>
                <option value="service">Service Sector</option>
                <option value="trading">Retail / Trading</option>
                <option value="artisan">Traditional Artisan / Craft</option>
              </select>
            </div>
          )}
          <div className="flex justify-between">
            <button onClick={() => setStep(1)} className="px-4 py-2 rounded-lg border text-sm font-semibold inline-flex items-center gap-1.5">
              <ArrowLeft className="h-4 w-4" /> Back
            </button>
            <button onClick={() => setStep(3)} className="px-5 py-2 rounded-lg bg-navy-900 text-white text-sm font-semibold inline-flex items-center gap-1.5">
              Next <ArrowRight className="h-4 w-4" />
            </button>
          </div>
        </div>
      )}

      {step === 3 && (
        <div className="card-surface rounded-xl p-6 space-y-4">
          <h2 className="font-bold text-lg">Step 3: Approximate Income & Declarations</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold mb-1">Approximate Annual Family Income (INR)</label>
              <input
                type="number"
                min={0}
                value={profile.annual_income_inr ?? ""}
                onChange={(e) =>
                  setProfile({ ...profile, annual_income_inr: e.target.value ? Number(e.target.value) : null })
                }
                className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm"
              />
            </div>
            <div className="space-y-2 pt-5 text-sm">
              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={Boolean(profile.is_taxpayer)}
                  onChange={(e) => setProfile({ ...profile, is_taxpayer: e.target.checked })}
                />
                <span>Paid Income Tax in Last Assessment Year</span>
              </label>
              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={Boolean(profile.has_landholding)}
                  onChange={(e) => setProfile({ ...profile, has_landholding: e.target.checked })}
                />
                <span>Family Owns Cultivable Agricultural Land</span>
              </label>
            </div>
          </div>
          <div className="flex justify-between pt-2">
            <button onClick={() => setStep(2)} className="px-4 py-2 rounded-lg border text-sm font-semibold inline-flex items-center gap-1.5">
              <ArrowLeft className="h-4 w-4" /> Back
            </button>
            <button
              onClick={runEvaluation}
              disabled={loading}
              className="px-6 py-2 rounded-lg bg-teal-600 hover:bg-teal-500 text-white text-sm font-semibold inline-flex items-center gap-1.5"
            >
              <CheckCircle2 className="h-4 w-4" />
              {loading ? "Evaluating Rules..." : "Run Deterministic Screening"}
            </button>
          </div>
        </div>
      )}

      {step === 4 && result && (
        <div className="space-y-4">
          <div className="card-surface rounded-xl p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h2 className="font-bold text-lg">
                Screening Summary: {result.likely_eligible_count} Likely Eligible • {result.potentially_eligible_count} Potentially Eligible
              </h2>
              <p className="text-xs text-slate-500">{result.disclaimer}</p>
            </div>
            <div className="flex gap-2">
              {user && result.assessment_id && (
                <button
                  onClick={exportPdf}
                  className="px-4 py-2 rounded-lg bg-navy-900 text-white text-xs font-semibold inline-flex items-center gap-1.5"
                >
                  <FileDown className="h-4 w-4" /> Download PDF
                </button>
              )}
              <button onClick={() => setStep(1)} className="px-3 py-2 rounded-lg border text-xs font-semibold">
                Edit Answers
              </button>
            </div>
          </div>

          <div className="space-y-3">
            {result.results.map((item: any) => (
              <div key={item.scheme_id} className="card-surface rounded-xl p-5 space-y-2.5">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <Link href={`/schemes/${item.slug}`} className="font-bold text-base hover:text-teal-600">
                      {item.scheme_name}
                    </Link>
                    <p className="text-xs text-slate-500">
                      Rule Match Ratio: {(item.known_rule_match_ratio * 100).toFixed(0)}% ({item.match_ratio_definition})
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <VerificationBadge status={item.verification_status} />
                    <EligibilityStatusBadge status={item.status} />
                  </div>
                </div>
                <p className="text-sm text-slate-700 dark:text-slate-300">{item.explanation}</p>
                {item.matched_rules.length > 0 && (
                  <p className="text-xs text-emerald-700 dark:text-emerald-300">
                    Matched: {item.matched_rules.map((r: any) => r.description).join(" | ")}
                  </p>
                )}
                {item.unmatched_rules.length > 0 && (
                  <p className="text-xs text-rose-700 dark:text-rose-300">
                    Not matched: {item.unmatched_rules.map((r: any) => r.description).join(" | ")}
                  </p>
                )}
                {item.missing_information.length > 0 && (
                  <p className="text-xs text-amber-700 dark:text-amber-300">
                    Missing info: {item.missing_information.map((r: any) => r.description).join(" | ")}
                  </p>
                )}
                {item.official_application_url && (
                  <a href={item.official_application_url} target="_blank" rel="noreferrer" className="text-xs text-teal-600 underline inline-block">
                    Confirm on official portal: {item.official_application_url}
                  </a>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
