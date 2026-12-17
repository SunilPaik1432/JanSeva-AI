"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Calculator, ExternalLink, Landmark } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { VerificationBadge } from "@/components/StatusBadges";

export default function LoanCenterPage() {
  const [loanSchemes, setLoanSchemes] = useState<any[]>([]);
  const [principal, setPrincipal] = useState(500000);
  const [rate, setRate] = useState(10.5);
  const [tenure, setTenure] = useState(60);
  const [subsidy, setSubsidy] = useState(125000);
  const [emiResult, setEmiResult] = useState<any>(null);

  useEffect(() => {
    apiFetch("/api/schemes?loan_only=true&page_size=20")
      .then((res) => setLoanSchemes(res.items || []))
      .catch(() => {});
  }, []);

  const calculateEmi = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await apiFetch("/api/loans/emi-calculator", {
      method: "POST",
      body: JSON.stringify({
        principal_inr: Number(principal),
        annual_interest_rate_percent: Number(rate),
        tenure_months: Number(tenure),
        subsidy_inr: Number(subsidy),
      }),
    });
    setEmiResult(res);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold inline-flex items-center gap-2">
          <Landmark className="h-6 w-6 text-teal-600" /> Government Loan & Entrepreneurship Center
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          Compare verified credit and margin-money subsidy schemes. JanSeva AI never invents bank interest rates or guarantees loan sanction.
        </p>
      </div>

      {/* Loan Comparison Table */}
      <div className="card-surface rounded-xl p-5 overflow-x-auto">
        <h2 className="font-bold mb-3">Verified Credit & Subsidy Schemes</h2>
        <table className="w-full text-sm border-collapse">
          <thead>
            <tr className="border-b dark:border-slate-800 text-left text-xs uppercase text-slate-500">
              <th className="p-2.5">Scheme</th>
              <th className="p-2.5">Type</th>
              <th className="p-2.5">Verified Limit / Subsidy</th>
              <th className="p-2.5">Status</th>
              <th className="p-2.5">Portal</th>
            </tr>
          </thead>
          <tbody className="divide-y dark:divide-slate-800">
            {loanSchemes.map((s) => (
              <tr key={s.id}>
                <td className="p-2.5 font-semibold">
                  <Link href={`/schemes/${s.slug}`} className="hover:text-teal-600 underline-offset-2 hover:underline">
                    {s.short_name}
                  </Link>
                </td>
                <td className="p-2.5 text-xs">
                  {s.is_subsidy_scheme ? "Loan + Subsidy" : "Collateral-Free / Term Loan"}
                </td>
                <td className="p-2.5 text-xs">{s.financial_limit_display}</td>
                <td className="p-2.5"><VerificationBadge status={s.verification_status} /></td>
                <td className="p-2.5 text-xs">
                  {s.official_application_url && (
                    <a href={s.official_application_url} target="_blank" rel="noreferrer" className="text-teal-600 inline-flex items-center gap-1 underline">
                      Official <ExternalLink className="h-3 w-3" />
                    </a>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Deterministic EMI & Subsidy Estimator */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <form onSubmit={calculateEmi} className="card-surface rounded-xl p-5 space-y-4">
          <h2 className="font-bold inline-flex items-center gap-2">
            <Calculator className="h-5 w-5 text-navy-900 dark:text-teal-400" /> Business Project Cost & EMI Estimator
          </h2>
          <p className="text-xs text-slate-500">
            Enter your own expected bank interest rate and assumed margin-money subsidy. Banks set actual interest rates.
          </p>
          <div className="grid grid-cols-2 gap-3 text-sm">
            <div>
              <label className="block text-xs font-semibold mb-1">Project / Loan Amount (INR)</label>
              <input
                type="number"
                value={principal}
                onChange={(e) => setPrincipal(Number(e.target.value))}
                className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">Assumed Subsidy (INR)</label>
              <input
                type="number"
                value={subsidy}
                onChange={(e) => setSubsidy(Number(e.target.value))}
                className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">User-Supplied Rate (% p.a.)</label>
              <input
                type="number"
                step="0.1"
                value={rate}
                onChange={(e) => setRate(Number(e.target.value))}
                className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">Tenure (Months)</label>
              <input
                type="number"
                value={tenure}
                onChange={(e) => setTenure(Number(e.target.value))}
                className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2"
              />
            </div>
          </div>
          <button type="submit" className="px-5 py-2 rounded-lg bg-navy-900 text-white text-sm font-semibold">
            Calculate Estimate
          </button>
        </form>

        <div className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold">Calculation Breakdown</h2>
          {!emiResult ? (
            <p className="text-sm text-slate-500">Click Calculate Estimate to view principal, interest, and subsidy breakdown.</p>
          ) : (
            <div className="space-y-2 text-sm">
              <div className="flex justify-between py-1 border-b dark:border-slate-800">
                <span>Net Financed Principal</span>
                <span className="font-bold">₹{emiResult.net_financed_principal_inr.toLocaleString("en-IN")}</span>
              </div>
              <div className="flex justify-between py-1 border-b dark:border-slate-800">
                <span>Estimated Monthly EMI</span>
                <span className="font-bold text-teal-600">₹{emiResult.estimated_monthly_emi_inr.toLocaleString("en-IN")}</span>
              </div>
              <div className="flex justify-between py-1 border-b dark:border-slate-800">
                <span>Estimated Total Interest</span>
                <span className="font-semibold">₹{emiResult.estimated_total_interest_inr.toLocaleString("en-IN")}</span>
              </div>
              <div className="flex justify-between py-1">
                <span>Estimated Total Repayment</span>
                <span className="font-semibold">₹{emiResult.estimated_total_repayment_inr.toLocaleString("en-IN")}</span>
              </div>
              <p className="text-[11px] text-slate-500 pt-2">Formula: {emiResult.formula}</p>
              <p className="text-[11px] text-amber-700 dark:text-amber-300">{emiResult.disclaimer}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
