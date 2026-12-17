"use client";

import React, { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { Activity, CheckCircle2, Database, FlaskConical, Flag, Play, RefreshCw, Shield } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { VerificationBadge } from "@/components/StatusBadges";

export default function AdminObservatoryPage() {
  const router = useRouter();
  const { user, loading } = useApp();
  const [health, setHealth] = useState<any>(null);
  const [sources, setSources] = useState<any[]>([]);
  const [runs, setRuns] = useState<any[]>([]);
  const [evals, setEvals] = useState<any[]>([]);
  const [flags, setFlags] = useState<Record<string, boolean>>({});
  const [feedback, setFeedback] = useState<any[]>([]);
  const [prompts, setPrompts] = useState<any[]>([]);
  const [backupMsg, setBackupMsg] = useState<string | null>(null);
  const [replayLogs, setReplayLogs] = useState<any[]>([]);
  const [v6Status, setV6Status] = useState<any>(null);
  const [err, setErr] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const [h, src, r, ev, fl, fb, pr, rep, v6] = await Promise.all([
        apiFetch("/api/admin/health"),
        apiFetch("/api/admin/sources"),
        apiFetch("/api/admin/agent-runs"),
        apiFetch("/api/admin/evaluations"),
        apiFetch("/api/admin/feature-flags"),
        apiFetch("/api/admin/feedback"),
        apiFetch("/api/admin/prompts"),
        apiFetch("/api/admin/agent-replay"),
        apiFetch("/api/v6/platform/status").catch(() => null),
      ]);
      setHealth(h);
      setSources(src);
      setRuns(r);
      setEvals(ev);
      setFlags(fl);
      setFeedback(fb);
      setPrompts(pr);
      setReplayLogs(rep || []);
      setV6Status(v6);
    } catch (e: any) {
      setErr(e?.message || "Admin access required");
    }
  }, []);

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
      return;
    }
    if (user?.role==="admin") load();
  }, [user, loading, router, load]);

  const updateSource = async (id: number, verification_status: string) => {
    await apiFetch(`/api/admin/sources/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ verification_status, review_notes: "Reviewed in Admin Console" }),
    });
    load();
  };

  const refreshSource = async (id: number) => {
    await apiFetch(`/api/admin/sources/${id}/refresh`, { method: "POST" });
    load();
  };

  const runEvaluation = async () => {
    await apiFetch("/api/admin/evaluations/run", { method: "POST" });
    load();
  };

  const runV3Eval50 = async () => {
    await apiFetch("/api/admin/evaluations/run-v3", { method: "POST" });
    load();
  };

  const [evaluation,setEvaluation] = useState("");
  const runV4Eval100 = async () => {
    await apiFetch("/api/v4/admin/evaluations/run-100", { method: "POST" });
    load();
  };

  const triggerBackup = async () => {
    const res = await apiFetch("/api/admin/backup", { method: "POST" });
    setBackupMsg(res.ok ? `Backup created: ${res.backup_file || res.dialect}` : res.error);
  };

  const resolveFeedback = async (id: number, status: string) => {
    await apiFetch(`/api/admin/feedback/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
    load();
  };

  if (loading) return <div className="py-12 text-center text-sm">Loading...</div>;
  if (!loading && user && user.role!=="admin") return <p role="alert">Administrator access required.</p>;
  if (err) return <div className="card-surface rounded-xl p-6 text-rose-600">{err}</div>;
  if (!health) return <div className="py-12 text-center text-sm text-slate-500">Loading Admin Console...</div>;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold inline-flex items-center gap-2">
            <Shield className="h-6 w-6 text-teal-600" /> Admin Governance, Evaluation Lab & Observatory
          </h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Verify official sources, run synthetic AI evaluations, inspect prompt versions, and create safe local backups.
          </p>
        </div>
        <div className="flex gap-2">
          <button onClick={runEvaluation} className="px-3.5 py-2 rounded-lg bg-teal-600 text-white text-xs font-semibold inline-flex items-center gap-1.5">
            <Play className="h-3.5 w-3.5" /> Run AI Evaluation Suite
          </button>
          <button onClick={triggerBackup} className="px-3.5 py-2 rounded-lg bg-navy-900 text-white text-xs font-semibold inline-flex items-center gap-1.5">
            <Database className="h-3.5 w-3.5" /> Backup DB
          </button>
        </div>
      </div>

      {backupMsg && <div className="rounded-lg bg-emerald-50 border border-emerald-200 px-4 py-2 text-xs text-emerald-800">{backupMsg}</div>}

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="card-surface rounded-xl p-4"><p className="text-xs text-slate-500">Verified Schemes</p><p className="text-2xl font-bold mt-1">{health.counts.verified_schemes}/{health.counts.schemes_total}</p></div>
        <div className="card-surface rounded-xl p-4"><p className="text-xs text-slate-500">Official Sources</p><p className="text-2xl font-bold mt-1">{health.counts.sources_total}</p></div>
        <div className="card-surface rounded-xl p-4"><p className="text-xs text-slate-500">Agent Runs (Fallbacks)</p><p className="text-2xl font-bold mt-1">{health.counts.agent_runs_total} ({health.counts.fallback_runs})</p></div>
        <div className="card-surface rounded-xl p-4"><p className="text-xs text-slate-500">Local Ollama Status</p><p className={`text-sm font-bold mt-2 ${health.ollama?.available ? "text-emerald-800 dark:text-emerald-300" : "text-amber-800 dark:text-amber-300"}`}>{health.ollama?.available ? "ONLINE" : "FALLBACK MODE"}</p></div>
      </div>

      {v6Status && (
        <section className="card-surface rounded-xl p-4 text-xs flex flex-wrap gap-x-6 gap-y-2" aria-label="Platform services">
          <span className="font-bold">Platform v{v6Status.version}</span>
          <span>AI provider: <strong>{v6Status.provider?.active_provider}</strong> ({v6Status.provider?.available ? "available" : "fallback"})</span>
          <span>Storage: <strong>{v6Status.storage?.backend}</strong> ({v6Status.storage?.ready ? "ready" : "not ready"})</span>
          <span>Environment: {v6Status.environment}</span>
        </section>
      )}

      {/* AI Evaluation Lab */}
      <section className="card-surface rounded-xl p-5 space-y-3">
        <h2 className="font-bold inline-flex items-center gap-2"><FlaskConical className="h-4 w-4 text-teal-600" /> JanSeva AI Evaluation Lab</h2>
        {evals.length === 0 ? (
          <p className="text-xs text-slate-500">No evaluation runs recorded yet. Click Run AI Evaluation Suite above.</p>
        ) : (
          <div className="space-y-2">
            {evals.slice(0, 3).map((ev) => (
              <div key={ev.id} className="rounded-lg border p-3 text-xs space-y-1">
                <div className="flex justify-between font-bold">
                  <span>Run {ev.run_uuid.slice(0, 8)} ({ev.mode})</span>
                  <span className="text-emerald-600">{ev.passed_cases}/{ev.total_cases} Passed • {ev.duration_ms} ms</span>
                </div>
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {(ev.results_json || []).map((c: any) => (
                    <span key={c.case_id} className={`px-2 py-0.5 rounded text-[10px] font-semibold ${c.passed ? "bg-emerald-50 text-emerald-700" : "bg-rose-50 text-rose-700"}`}>
                      {c.case_id}: {c.category}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Source Verification Governance */}
      <section className="card-surface rounded-xl p-5 space-y-3">
        <h2 className="font-bold">Source Verification & Version Governance</h2>
        <div className="overflow-x-auto max-h-80 overflow-y-auto">
          <table className="w-full text-xs border-collapse">
            <thead><tr className="border-b dark:border-slate-800 text-left text-slate-500"><th className="p-2">Scheme</th><th className="p-2">Source URL</th><th className="p-2">Status</th><th className="p-2">Actions</th></tr></thead>
            <tbody className="divide-y dark:divide-slate-800">
              {sources.map((src) => (
                <tr key={src.id}>
                  <td className="p-2 font-semibold">{src.scheme_name}</td>
                  <td className="p-2"><div className="truncate max-w-xs">{src.source_title}</div><div className="text-teal-600">{src.source_url}</div></td>
                  <td className="p-2"><VerificationBadge status={src.verification_status} /></td>
                  <td className="p-2 flex items-center gap-2">
                    <select value={src.verification_status} onChange={(e) => updateSource(src.id, e.target.value)} className="rounded border px-2 py-1 bg-white dark:bg-navy-950">
                      <option value="VERIFIED">VERIFIED</option>
                      <option value="PARTIALLY_VERIFIED">PARTIALLY_VERIFIED</option>
                      <option value="UNVERIFIED">UNVERIFIED</option>
                      <option value="STALE">STALE</option>
                    </select>
                    <button onClick={() => refreshSource(src.id)} title="Safe Checksum Refresh" className="p-1.5 rounded border hover:bg-slate-100 dark:hover:bg-navy-800"><RefreshCw className="h-3.5 w-3.5" /></button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Feature Flags, Prompts, Feedback & Agent Traces */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <section className="card-surface rounded-xl p-5 space-y-2 text-xs">
          <h2 className="font-bold text-sm inline-flex items-center gap-1.5"><Flag className="h-4 w-4 text-teal-600" /> Runtime Feature Flags & Prompts</h2>
          <div className="flex flex-wrap gap-1.5">
            {Object.entries(flags).map(([k, v]) => (
              <span key={k} className={`px-2 py-0.5 rounded font-semibold ${v ? "bg-emerald-50 text-emerald-700" : "bg-slate-100 text-slate-600"}`}>{k}={String(v)}</span>
            ))}
          </div>
          <div className="pt-2 space-y-1">
            {prompts.map((p) => (
              <div key={p.id} className="rounded border p-2"><strong>{p.prompt_key}</strong> ({p.version}) — {p.purpose}</div>
            ))}
          </div>
        </section>

        <section className="card-surface rounded-xl p-5 space-y-2 text-xs">
          <h2 className="font-bold text-sm">User Feedback Queue ({feedback.length})</h2>
          {feedback.length === 0 ? <p className="text-slate-500">No feedback items yet.</p> : feedback.map((fb) => (
            <div key={fb.id} className="rounded border p-2.5 flex items-center justify-between gap-2">
              <div><p className="font-semibold">{fb.category} ({fb.status})</p><p className="text-slate-500">{fb.description}</p></div>
              <button onClick={() => resolveFeedback(fb.id, "RESOLVED")} className="px-2 py-1 rounded bg-emerald-600 text-white font-semibold">Resolve</button>
            </div>
          ))}
        </section>
      </div>

        <section className="card-surface rounded-xl p-5 space-y-3">
        <div className="flex flex-wrap justify-between items-center gap-2">
          <h2 className="font-bold inline-flex items-center gap-2"><Activity className="h-4 w-4 text-teal-600" /> Agent Execution Replay & Eval Pro</h2>
          <div className="flex flex-wrap gap-2">
            <button onClick={runV3Eval50} className="px-3 py-1.5 rounded-lg bg-teal-600 text-white text-xs font-semibold inline-flex items-center gap-1">
              <FlaskConical className="h-3.5 w-3.5" /> Run 50-Case Eval v3
            </button>
            <button className="btn-primary rounded-lg px-3 py-2 text-xs" onClick={async()=>{
              try {
                const report=await apiFetch("/api/v5/eval/run-250",{method:"POST"});
                setEvaluation(report.passed_cases+" of "+report.total_cases+" deterministic checks passed");
              } catch(e){setEvaluation(e instanceof Error?e.message:"Evaluation failed")}
            }}>Run 250 checks</button><span role="status">{evaluation}</span>
            <button onClick={runV4Eval100} className="px-3 py-1.5 rounded-lg bg-navy-900 text-white text-xs font-semibold inline-flex items-center gap-1">
              <FlaskConical className="h-3.5 w-3.5" /> Run 100-Case Eval v4
            </button>
          </div>
        </div>
        {runs.length === 0 ? <p className="text-sm text-slate-500">No runtime agent traces recorded yet.</p> : (
          <div className="space-y-2">
            {runs.slice(0, 10).map((r) => (
              <div key={r.id} className="rounded-lg border p-3 text-xs space-y-1">
                <div className="flex justify-between font-bold">
                  <span>{r.routed_workflow} • {r.model_identifier}</span>
                  <span className="inline-flex items-center gap-1"><CheckCircle2 className="h-3.5 w-3.5 text-emerald-600" /> {r.status} • {r.total_duration_ms} ms</span>
                </div>
              </div>
            ))}
          </div>
        )}
        {replayLogs.length > 0 && (
          <div className="text-xs text-slate-500 pt-1">Replay buffer ready ({replayLogs.length} traced runs).</div>
        )}
      </section>
    </div>
  );
}
