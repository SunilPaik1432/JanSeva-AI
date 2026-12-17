"use client";

import React, { useEffect, useState, useCallback } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Gift, Plus, Trash2, UserCheck, Users } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { EligibilityStatusBadge, VerificationBadge } from "@/components/StatusBadges";

export default function BenefitsAndFamilyPage() {
  const router = useRouter();
  const { user, loading } = useApp();
  const [family, setFamily] = useState<any[]>([]);
  const [selectedFamilyId, setSelectedFamilyId] = useState<number | null>(null);
  const [benefitsData, setBenefitsData] = useState<any>(null);
  const [name, setName] = useState("");
  const [rel, setRel] = useState("student");
  const [age, setAge] = useState("20");
  const [stateName, setStateName] = useState("Maharashtra");
  const [isStudent, setIsStudent] = useState(true);
  const [isFarmer, setIsFarmer] = useState(false);
  const [ownsBiz, setOwnsBiz] = useState(false);
  const [permConfirmed, setPermConfirmed] = useState(true);

  const loadBenefits = useCallback(async (fpId: number | null) => {
    const qs = fpId ? `?family_profile_id=${fpId}` : "";
    const res = await apiFetch(`/api/benefits${qs}`);
    setBenefitsData(res);
  }, []);

  const loadAll = useCallback(async () => {
    const fams = await apiFetch("/api/family");
    setFamily(fams);
    const active = fams.find((f: any) => f.is_active_profile);
    const idToUse = active ? active.id : null;
    setSelectedFamilyId(idToUse);
    await loadBenefits(idToUse);
  }, [loadBenefits]);

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
      return;
    }
    if (user) loadAll();
  }, [user, loading, router, loadAll]);

  const addFamilyMember = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch("/api/family", {
      method: "POST",
      body: JSON.stringify({
        display_name: name,
        relationship_label: rel,
        age: age ? Number(age) : null,
        state: stateName,
        is_student: isStudent,
        is_farmer: isFarmer,
        owns_business: ownsBiz,
        permission_confirmed: permConfirmed,
      }),
    });
    setName("");
    loadAll();
  };

  const activateMember = async (id: number) => {
    await apiFetch(`/api/family/${id}/activate`, { method: "POST" });
    setSelectedFamilyId(id);
    loadAll();
  };

  const deleteMember = async (id: number) => {
    await apiFetch(`/api/family/${id}`, { method: "DELETE" });
    loadAll();
  };

  if (loading || !user) return <div className="py-12 text-center text-sm text-slate-500">Loading Benefits & Family Profiles...</div>;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold inline-flex items-center gap-2">
          <Gift className="h-6 w-6 text-teal-600" /> My Potential Benefits
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          {benefitsData?.note || "Individual scheme eligibility matches displayed separately without fabricated benefit totals."}
        </p>
      </div>

      {/* Active Profile Switcher */}
      <div className="card-surface rounded-xl p-4 flex flex-wrap items-center justify-between gap-3">
        <div className="text-sm">
          <span className="text-slate-500">Active Screening Profile:</span>{" "}
          <strong className="text-navy-900 dark:text-white">{benefitsData?.active_profile_label || "Self Profile"}</strong>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => {
              setSelectedFamilyId(null);
              loadBenefits(null);
            }}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold border ${
              selectedFamilyId === null ? "bg-navy-900 text-white border-navy-900" : "border-slate-300"
            }`}
          >
            Self Account Profile
          </button>
          {family.map((fp) => (
            <button
              key={fp.id}
              onClick={() => activateMember(fp.id)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold border ${
                selectedFamilyId === fp.id ? "bg-teal-600 text-white border-teal-600" : "border-slate-300"
              }`}
            >
              {fp.display_name} ({fp.relationship_label})
            </button>
          ))}
        </div>
      </div>

      {/* Potential Benefits List */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {(benefitsData?.potential_benefits || []).map((item: any) => (
          <div key={item.scheme_id} className="card-surface rounded-xl p-5 space-y-2.5">
            <div className="flex items-start justify-between gap-2">
              <Link href={`/schemes/${item.slug}`} className="font-bold text-base hover:text-teal-600">
                {item.scheme_name}
              </Link>
              <div className="flex items-center gap-1.5 shrink-0">
                <VerificationBadge status={item.verification_status} />
                <EligibilityStatusBadge status={item.status} />
              </div>
            </div>
            <p className="text-xs text-slate-600 dark:text-slate-300">{item.explanation}</p>
            <p className="text-[11px] text-slate-500">
              Matched Rules: {item.matched_rules.length} • Missing Attributes: {item.missing_information.length}
            </p>
          </div>
        ))}
      </div>

      {/* Family Profiles Workspace */}
      <section id="family" className="card-surface rounded-xl p-6 space-y-4">
        <h2 className="text-xl font-bold inline-flex items-center gap-2">
          <Users className="h-5 w-5 text-teal-600" /> Household & Synthetic Family Profiles
        </h2>
        <p className="text-xs text-slate-500">
          Do not enter sensitive identifiers (Aadhaar/PAN). Profiles are strictly isolated to your authenticated account.
        </p>

        <form onSubmit={addFamilyMember} className="grid grid-cols-1 md:grid-cols-6 gap-3 items-end text-sm">
          <div className="md:col-span-2">
            <label className="block text-xs font-semibold mb-1">Display Name (Synthetic/Alias)</label>
            <input required value={name} onChange={(e) => setName(e.target.value)} placeholder="e.g. Meera (Student)" className="w-full rounded-lg border px-3 py-2 bg-transparent" />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">Role</label>
            <select value={rel} onChange={(e) => setRel(e.target.value)} className="w-full rounded-lg border px-3 py-2 bg-white dark:bg-navy-950">
              <option value="student">Student</option>
              <option value="senior">Senior Citizen</option>
              <option value="farmer">Farmer</option>
              <option value="business">Business Owner</option>
              <option value="custom">Custom</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">Age</label>
            <input type="number" value={age} onChange={(e) => setAge(e.target.value)} className="w-full rounded-lg border px-3 py-2 bg-transparent" />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">State</label>
            <input value={stateName} onChange={(e) => setStateName(e.target.value)} className="w-full rounded-lg border px-3 py-2 bg-transparent" />
          </div>
          <button type="submit" className="px-4 py-2 rounded-lg bg-navy-900 text-white font-semibold inline-flex items-center justify-center gap-1.5">
            <Plus className="h-4 w-4" /> Add Member
          </button>

          <div className="md:col-span-6 flex flex-wrap gap-4 text-xs pt-1">
            <label className="flex items-center gap-1.5"><input type="checkbox" checked={isStudent} onChange={(e) => setIsStudent(e.target.checked)} /> Student</label>
            <label className="flex items-center gap-1.5"><input type="checkbox" checked={isFarmer} onChange={(e) => setIsFarmer(e.target.checked)} /> Farmer</label>
            <label className="flex items-center gap-1.5"><input type="checkbox" checked={ownsBiz} onChange={(e) => setOwnsBiz(e.target.checked)} /> Business Owner</label>
            <label className="flex items-center gap-1.5 font-semibold text-teal-700 dark:text-teal-300">
              <input type="checkbox" required checked={permConfirmed} onChange={(e) => setPermConfirmed(e.target.checked)} />
              I confirm I have permission to store this household profile.
            </label>
          </div>
        </form>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          {family.map((fp) => (
            <div key={fp.id} className="rounded-lg border p-3 text-xs flex items-center justify-between gap-2">
              <div>
                <p className="font-bold text-sm">{fp.display_name}</p>
                <p className="text-slate-500">{fp.relationship_label} • Age {fp.age ?? "N/A"} • {fp.state || "India"}</p>
              </div>
              <div className="flex items-center gap-1.5">
                <button onClick={() => activateMember(fp.id)} title="Switch Active" className="p-1.5 rounded border hover:bg-teal-50">
                  <UserCheck className="h-3.5 w-3.5 text-teal-600" />
                </button>
                <button onClick={() => deleteMember(fp.id)} title="Delete" className="p-1.5 rounded border hover:bg-rose-50">
                  <Trash2 className="h-3.5 w-3.5 text-rose-600" />
                </button>
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
