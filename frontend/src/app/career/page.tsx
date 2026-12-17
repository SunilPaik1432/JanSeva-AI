"use client";

import React, { useEffect, useState } from "react";
import { Briefcase, ExternalLink, FileText, GraduationCap } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { useRouter } from "next/navigation";

export default function CareerAndRtiPage() {
  const router = useRouter();
  const { user, loading, lang } = useApp();
  const [programs, setPrograms] = useState<any>({ programs: [], exams: [] });
  const [fullName, setFullName] = useState("Aarav Deshmukh (Sample Profile)");
  const [education, setEducation] = useState("B.Com / Food Processing Certification");
  const [skillsStr, setSkillsStr] = useState("Inventory Tracking, GST Billing, Bakery Operations");
  const [exp, setExp] = useState("3 years operating local bakery micro-enterprise");
  const [targetRole, setTargetRole] = useState("MSME Operations Coordinator");
  const [resumeOut, setResumeOut] = useState<any>(null);
  const [interviewOut, setInterviewOut] = useState<any>(null);

  // RTI & Letter Studio
  const [commType, setCommType] = useState<"RTI" | "GRIEVANCE" | "LETTER">("RTI");
  const [authority, setAuthority] = useState("District Industries Centre (DIC), Pune");
  const [subject, setSubject] = useState("Status enquiry for pending CMEGP subsidy application");
  const [queryLine, setQueryLine] = useState("1. Current processing stage of the application submitted via official portal.");
  const [rtiDrafts, setRtiDrafts] = useState<any[]>([]);

  useEffect(() => {
    apiFetch("/api/career/programs").then(setPrograms).catch(() => {});
  }, []);

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
      return;
    }
    if (user) {
      apiFetch("/api/communication/records").then(setRtiDrafts).catch(() => {});
    }
  }, [user, loading, router]);

  const buildResume = async () => {
    const res = await apiFetch("/api/career/resume-builder", {
      method: "POST",
      body: JSON.stringify({
        full_name: fullName,
        education,
        skills: skillsStr.split(","),
        experience_summary: exp,
        target_role: targetRole,
      }),
    });
    setResumeOut(res);
  };

  const loadInterview = async () => {
    const res = await apiFetch(`/api/career/interview-prep?target_role=${encodeURIComponent(targetRole)}`, { method: "POST" });
    setInterviewOut(res);
  };

  const generateRtiDraft = async () => {
    await apiFetch("/api/communication/draft", {
      method: "POST",
      body: JSON.stringify({
        comm_type: commType,
        authority_name: authority,
        subject,
        applicant_name: user?.full_name || fullName,
        queries: [queryLine],
        language: lang,
      }),
    });
    setRtiDrafts(await apiFetch("/api/communication/records"));
  };

  if (loading || !user) return <div className="py-12 text-center text-sm text-slate-500">Loading Career & RTI Studio...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold inline-flex items-center gap-2">
          <GraduationCap className="h-6 w-6 text-teal-600" /> Career, Education & RTI Communication Studio
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          NCS, NAPS, NSP & MahaDBT resources, deterministic resume/cover-letter builder, interview prep, and RTI/formal communication drafts.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold text-base inline-flex items-center gap-2"><Briefcase className="h-4 w-4 text-teal-600" /> Verified Employment, Skill & Scholarship Portals</h2>
          <div className="space-y-2">
            {(programs.programs || []).map((p: any, i: number) => (
              <div key={i} className="rounded-lg border border-slate-200 dark:border-slate-800 p-3 text-xs flex justify-between gap-2">
                <div>
                  <p className="font-bold">{p.title} <span className="text-teal-600">({p.fee})</span></p>
                  <p className="text-slate-500">{p.highlights}</p>
                </div>
                <a href={p.portal} target="_blank" rel="noreferrer" className="text-teal-600 underline shrink-0 inline-flex items-center gap-1">
                  Portal <ExternalLink className="h-3 w-3" />
                </a>
              </div>
            ))}
          </div>
        </div>

        <div className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold text-base">Official Public Examination Calendars</h2>
          <div className="space-y-2">
            {(programs.exams || []).map((e: any, i: number) => (
              <div key={i} className="rounded-lg border border-slate-200 dark:border-slate-800 p-3 text-xs flex justify-between gap-2">
                <div>
                  <p className="font-bold">{e.exam}</p>
                  <p className="text-slate-500">{e.schedule_status}</p>
                </div>
                <a href={e.portal} target="_blank" rel="noreferrer" className="text-teal-600 underline shrink-0">Official Site</a>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold text-base">Deterministic Resume, Cover Letter & Interview Builder</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
            <input value={fullName} onChange={(e) => setFullName(e.target.value)} placeholder="Name" className="rounded border border-slate-300 dark:border-slate-700 bg-transparent px-2.5 py-1.5" />
            <input value={targetRole} onChange={(e) => setTargetRole(e.target.value)} placeholder="Target Role" className="rounded border border-slate-300 dark:border-slate-700 bg-transparent px-2.5 py-1.5" />
            <input value={education} onChange={(e) => setEducation(e.target.value)} placeholder="Education" className="rounded border border-slate-300 dark:border-slate-700 bg-transparent px-2.5 py-1.5 sm:col-span-2" />
            <input value={skillsStr} onChange={(e) => setSkillsStr(e.target.value)} placeholder="Skills (comma-separated)" className="rounded border border-slate-300 dark:border-slate-700 bg-transparent px-2.5 py-1.5 sm:col-span-2" />
            <textarea value={exp} onChange={(e) => setExp(e.target.value)} rows={2} className="rounded border border-slate-300 dark:border-slate-700 bg-transparent px-2.5 py-1.5 sm:col-span-2" />
          </div>
          <div className="flex gap-2">
            <button onClick={buildResume} className="px-3 py-1.5 rounded-lg bg-teal-600 text-white text-xs font-semibold">Generate Resume & Cover Letter</button>
            <button onClick={loadInterview} className="px-3 py-1.5 rounded-lg bg-navy-900 text-white text-xs font-semibold">Practice Interview Questions</button>
          </div>
          {resumeOut && <pre className="text-xs bg-slate-50 dark:bg-navy-900 p-3 rounded whitespace-pre-wrap max-h-56 overflow-auto">{resumeOut.resume_markdown}{"\n\n"}{resumeOut.cover_letter_text}</pre>}
          {interviewOut && (
            <div className="space-y-1.5 text-xs pt-2">
              {(interviewOut.questions || []).map((q: any, i: number) => (
                <div key={i} className="rounded border border-slate-200 dark:border-slate-800 p-2">
                  <p className="font-semibold">{q.q}</p>
                  <p className="text-slate-500">Focus: {q.focus}</p>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold text-base inline-flex items-center gap-2"><FileText className="h-4 w-4 text-teal-600" /> RTI & Citizen Communication Draft Assistant</h2>
          <div className="space-y-2 text-xs">
            <select value={commType} onChange={(e) => setCommType(e.target.value as any)} className="w-full rounded border border-slate-300 dark:border-slate-700 bg-transparent px-2.5 py-1.5">
              <option value="RTI">RTI Application Draft (RTI Act 2005)</option>
              <option value="GRIEVANCE">Formal Public Grievance Letter</option>
              <option value="LETTER">General Authority Follow-up Letter</option>
            </select>
            <input value={authority} onChange={(e) => setAuthority(e.target.value)} placeholder="Public Authority / PIO" className="w-full rounded border border-slate-300 dark:border-slate-700 bg-transparent px-2.5 py-1.5" />
            <input value={subject} onChange={(e) => setSubject(e.target.value)} placeholder="Subject" className="w-full rounded border border-slate-300 dark:border-slate-700 bg-transparent px-2.5 py-1.5" />
            <textarea value={queryLine} onChange={(e) => setQueryLine(e.target.value)} rows={2} className="w-full rounded border border-slate-300 dark:border-slate-700 bg-transparent px-2.5 py-1.5" />
            <button onClick={generateRtiDraft} className="px-4 py-2 rounded-lg bg-teal-600 text-white text-xs font-semibold">Generate & Save Draft</button>
          </div>
          <div className="space-y-2 max-h-64 overflow-y-auto pt-2">
            {rtiDrafts.map((d) => (
              <div key={d.id} className="rounded border border-slate-200 dark:border-slate-800 p-3 text-xs space-y-1">
                <div className="font-bold">[{d.comm_type}] {d.subject}</div>
                <pre className="whitespace-pre-wrap text-[11px] text-slate-600 dark:text-slate-400">{d.body_text}</pre>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
