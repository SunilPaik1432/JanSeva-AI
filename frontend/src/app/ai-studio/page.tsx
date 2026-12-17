"use client";

import React, { useCallback, useEffect, useRef, useState } from "react";
import {
  Activity,
  CheckCircle2,
  Cpu,
  FileSearch,
  GitPullRequest,
  GripVertical,
  History,
  Play,
  Plus,
  RotateCcw,
  Save,
  ShieldCheck,
  Trash2,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { useRouter } from "next/navigation";

const WORKFLOW_NODE_TYPES: { type: string; label: string }[] = [
  { type: "search_schemes", label: "Search schemes" },
  { type: "check_eligibility", label: "Check eligibility" },
  { type: "fact_check", label: "Fact check" },
  { type: "fraud_scan", label: "Fraud scan" },
  { type: "summarize", label: "Summarize" },
  { type: "approval_gate", label: "Approval gate" },
];

interface WfNode {
  id: string;
  type: string;
  label: string;
  x: number;
  y: number;
}

interface WfEdge {
  from: string;
  to: string;
}

const INITIAL_NODES: WfNode[] = [
  { id: "n1", type: "search_schemes", label: "Search schemes", x: 30, y: 40 },
  { id: "n2", type: "check_eligibility", label: "Check eligibility", x: 260, y: 110 },
  { id: "n3", type: "summarize", label: "Summarize", x: 490, y: 180 },
];
const INITIAL_EDGES: WfEdge[] = [
  { from: "n1", to: "n2" },
  { from: "n2", to: "n3" },
];

export default function AIStudioProPage() {
  const router = useRouter();
  const { user, loading } = useApp();
  const [tab, setTab] = useState<"research" | "fact" | "compare" | "doc" | "workflow" | "approvals">("research");
  const [directory, setDirectory] = useState<{ name: string; description?: string; mode?: string }[]>([]);
  const [routerMetrics, setRouterMetrics] = useState<any>(null);

  // Research state
  const [researchTopic, setResearchTopic] = useState("PM Surya Ghar rooftop solar subsidy");
  const [researchRes, setResearchRes] = useState<any>(null);
  const [busy, setBusy] = useState(false);

  // Fact Check
  const [claim, setClaim] = useState("PMJDY provides zero-balance savings accounts with RuPay accident cover.");
  const [factRes, setFactRes] = useState<any>(null);

  // Model Compare
  const [compareQ, setCompareQ] = useState("What are the 3 loan categories of PM MUDRA Yojana?");
  const [compareRes, setCompareRes] = useState<any>(null);

  // Doc Chat
  const [docs, setDocs] = useState<any[]>([]);
  const [docId, setDocId] = useState<number>(0);
  const [docQ, setDocQ] = useState("Summarize key fields extracted from this document.");
  const [docAns, setDocAns] = useState<any>(null);

  // Visual Workflow Builder & Approvals
  const [workflows, setWorkflows] = useState<any[]>([]);
  const [wfEditId, setWfEditId] = useState<number | null>(null);
  const [wfName, setWfName] = useState("MSME Readiness Pipeline");
  const [wfDescription, setWfDescription] = useState("Search schemes, check eligibility and summarize with human approval when needed.");
  const [wfNodes, setWfNodes] = useState<WfNode[]>(INITIAL_NODES);
  const [wfEdges, setWfEdges] = useState<WfEdge[]>(INITIAL_EDGES);
  const [deadline, setDeadline] = useState(300);
  const [wfQuery, setWfQuery] = useState("MUDRA bakery loan");
  const [wfRunRes, setWfRunRes] = useState<any>(null);
  const [wfRuns, setWfRuns] = useState<any[]>([]);
  const [wfValidation, setWfValidation] = useState<any>(null);
  const [wfError, setWfError] = useState<string | null>(null);
  const [wfMsg, setWfMsg] = useState<string | null>(null);
  const [wfBusy, setWfBusy] = useState(false);
  const [connectFrom, setConnectFrom] = useState("");
  const [connectTo, setConnectTo] = useState("");
  const [draggingNode, setDraggingNode] = useState<string | null>(null);
  const dragRef = useRef<{ id: string; offsetX: number; offsetY: number } | null>(null);
  const [approvals, setApprovals] = useState<any[]>([]);
  const [appSummary, setAppSummary] = useState("Export MSME DPR to PDF (User Review Gate)");

  const loadApprovals = useCallback(async () => {
    try {
      setApprovals(await apiFetch("/api/ai/approvals"));
    } catch {
      // keep existing approvals on transient failure
    }
  }, []);

  const loadWorkflows = useCallback(async () => {
    try {
      const res = await apiFetch("/api/v6/workflows");
      setWorkflows(res.workflows || []);
    } catch {
      // ignore initial load failure; UI still usable
    }
  }, []);

  const loadRuns = useCallback(async (workflowId: number) => {
    try {
      const res = await apiFetch(`/api/v6/workflows/${workflowId}/runs`);
      setWfRuns(res.runs || []);
    } catch {
      setWfRuns([]);
    }
  }, []);

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
      return;
    }
    if (user) {
      apiFetch("/api/ai/router-metrics").then(setRouterMetrics).catch(() => {});
      apiFetch("/api/documents").then((d) => {
        setDocs(d || []);
        if (d?.length) setDocId(d[0].id);
      }).catch(() => {});
      loadWorkflows();
      loadApprovals();
    }
  }, [user, loading, router, loadWorkflows, loadApprovals]);

  // Global pointer listeners make visual node dragging reliable inside the canvas.
  useEffect(() => {
    const onMove = (e: PointerEvent) => {
      const drag = dragRef.current;
      if (!drag) return;
      const x = Math.max(0, Math.min(720, Math.round(e.clientX - drag.offsetX)));
      const y = Math.max(0, Math.min(340, Math.round(e.clientY - drag.offsetY)));
      setWfNodes((prev) => prev.map((n) => (n.id === drag.id ? { ...n, x, y } : n)));
    };
    const onUp = () => {
      if (dragRef.current) {
        dragRef.current = null;
        setDraggingNode(null);
      }
    };
    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);
    return () => {
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("pointerup", onUp);
    };
  }, []);

  const runDeepResearch = async () => {
    setBusy(true);
    try {
      const res = await apiFetch("/api/ai/deep-research", { method: "POST", body: JSON.stringify({ topic: researchTopic, language: "en" }) });
      setResearchRes(res);
    } finally {
      setBusy(false);
    }
  };

  const runFactCheck = async () => {
    setBusy(true);
    try {
      const res = await apiFetch("/api/ai/fact-check", { method: "POST", body: JSON.stringify({ claim }) });
      setFactRes(res);
    } finally {
      setBusy(false);
    }
  };

  const runCompare = async () => {
    setBusy(true);
    try {
      const res = await apiFetch("/api/ai/compare-models", { method: "POST", body: JSON.stringify({ query: compareQ }) });
      setCompareRes(res);
    } finally {
      setBusy(false);
    }
  };

  const askDocument = async () => {
    if (!docId) return;
    setBusy(true);
    try {
      const res = await apiFetch("/api/ai/document-chat", { method: "POST", body: JSON.stringify({ document_id: docId, question: docQ }) });
      setDocAns(res);
    } finally {
      setBusy(false);
    }
  };

  const resetBuilder = () => {
    setWfEditId(null);
    setWfName("New Workflow");
    setWfDescription("");
    setWfNodes([]);
    setWfEdges([]);
    setWfRuns([]);
    setWfRunRes(null);
    setWfValidation(null);
    setWfError(null);
    setWfMsg("New blank workflow ready. Add nodes from the palette.");
    setConnectFrom("");
    setConnectTo("");
  };

  const loadSampleBuilder = () => {
    setWfEditId(null);
    setWfName("MSME Readiness Pipeline");
    setWfDescription("Search schemes, check eligibility and summarize with human approval when needed.");
    setWfNodes(INITIAL_NODES.map((n) => ({ ...n })));
    setWfEdges(INITIAL_EDGES.map((e) => ({ ...e })));
    setWfRuns([]);
    setWfRunRes(null);
    setWfValidation(null);
    setWfError(null);
    setWfMsg("Sample 3-node workflow loaded.");
  };

  const addWorkflowNode = (type: string) => {
    setWfError(null);
    setWfMsg(null);
    if (wfNodes.length >= 12) {
      setWfError("A workflow supports at most 12 nodes.");
      return;
    }
    let counter = wfNodes.length + 1;
    while (wfNodes.some((n) => n.id === `n${counter}`)) counter += 1;
    const id = `n${counter}`;
    const pos = wfNodes.length;
    const typeLabel = WORKFLOW_NODE_TYPES.find((n) => n.type === type)?.label || type;
    setWfNodes((prev) => [
      ...prev,
      { id, type, label: typeLabel, x: 30 + (pos % 4) * 190, y: 30 + Math.floor(pos / 4) * 105 },
    ]);
    setWfValidation(null);
    setWfMsg(`Added ${typeLabel} node (${id}).`);
  };

  const updateWorkflowNodeLabel = (id: string, label: string) => {
    setWfNodes((prev) => prev.map((n) => (n.id === id ? { ...n, label: label.slice(0, 80) } : n)));
    setWfValidation(null);
  };

  const removeWorkflowNode = (id: string) => {
    setWfNodes((prev) => prev.filter((n) => n.id !== id));
    setWfEdges((prev) => prev.filter((e) => e.from !== id && e.to !== id));
    setWfValidation(null);
    if (connectFrom === id) setConnectFrom("");
    if (connectTo === id) setConnectTo("");
  };

  const startNodeDrag = (e: React.PointerEvent, node: WfNode) => {
    e.preventDefault();
    const canvas = document.getElementById("workflow-canvas");
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    dragRef.current = {
      id: node.id,
      offsetX: e.clientX - (rect.left + node.x),
      offsetY: e.clientY - (rect.top + node.y),
    };
    setDraggingNode(node.id);
  };

  const connectNodes = () => {
    setWfError(null);
    setWfMsg(null);
    if (!connectFrom || !connectTo) {
      setWfError("Choose both a source and target node to connect.");
      return;
    }
    if (connectFrom === connectTo) {
      setWfError("A node cannot connect to itself.");
      return;
    }
    if (wfEdges.some((e) => e.from === connectFrom && e.to === connectTo)) {
      setWfError("That edge already exists.");
      return;
    }
    if (wfEdges.length >= 24) {
      setWfError("A workflow supports at most 24 edges.");
      return;
    }
    setWfEdges((prev) => [...prev, { from: connectFrom, to: connectTo }]);
    setWfValidation(null);
    setWfMsg(`Connected ${connectFrom} -> ${connectTo}.`);
  };

  const removeEdge = (edge: WfEdge) => {
    setWfEdges((prev) => prev.filter((e) => !(e.from === edge.from && e.to === edge.to)));
    setWfValidation(null);
  };

  const validateWorkflow = async () => {
    setWfError(null);
    setWfMsg(null);
    setWfBusy(true);
    try {
      const res = await apiFetch("/api/v6/workflows/validate", {
        method: "POST",
        body: JSON.stringify({ nodes_json: wfNodes, edges_json: wfEdges }),
      });
      setWfValidation(res);
      if (res.valid) setWfMsg(`Workflow is valid. Execution order: ${(res.execution_order || []).join(" -> ")}`);
      else setWfError(res.error || "Workflow validation failed.");
    } catch (err: any) {
      setWfError(err?.message || "Could not validate workflow");
    } finally {
      setWfBusy(false);
    }
  };

  const saveWorkflow = async (): Promise<number | null> => {
    setWfError(null);
    setWfMsg(null);
    setWfBusy(true);
    try {
      const payload = {
        name: wfName.trim(),
        description: wfDescription.trim() || null,
        nodes_json: wfNodes,
        edges_json: wfEdges,
      };
      const saved = wfEditId
        ? await apiFetch(`/api/v6/workflows/${wfEditId}`, { method: "PUT", body: JSON.stringify(payload) })
        : await apiFetch("/api/v6/workflows", { method: "POST", body: JSON.stringify(payload) });
      setWfEditId(saved.id);
      setWfNodes(saved.nodes_json || wfNodes);
      setWfEdges(saved.edges_json || wfEdges);
      setWfName(saved.name || wfName);
      setWfValidation(saved.last_run_result?.validation || null);
      await loadWorkflows();
      await loadRuns(saved.id);
      setWfMsg(wfEditId ? "Workflow updated and persisted." : "Workflow created and persisted.");
      return saved.id;
    } catch (err: any) {
      setWfError(err?.message || "Could not save workflow");
      return null;
    } finally {
      setWfBusy(false);
    }
  };

  const editWorkflow = async (wf: any) => {
    setWfError(null);
    setWfMsg(null);
    setWfEditId(wf.id);
    setWfName(wf.name || "");
    setWfDescription(wf.description || "");
    setWfNodes((wf.nodes_json || []).map((n: any, idx: number) => ({
      id: n.id,
      type: n.type,
      label: n.label || n.type,
      x: typeof n.x === "number" ? n.x : 30 + (idx % 4) * 190,
      y: typeof n.y === "number" ? n.y : 30 + Math.floor(idx / 4) * 105,
    })));
    setWfEdges((wf.edges_json || []).map((e: any) => ({ from: e.from, to: e.to })));
    setWfRunRes(null);
    setWfValidation(wf.last_run_result?.validation || null);
    setConnectFrom("");
    setConnectTo("");
    await loadRuns(wf.id);
    setWfMsg(`Loaded "${wf.name}" into the visual builder.`);
  };

  const deleteWorkflow = async (id: number) => {
    setWfError(null);
    try {
      await apiFetch(`/api/v6/workflows/${id}`, { method: "DELETE" });
      if (wfEditId === id) resetBuilder();
      await loadWorkflows();
      setWfMsg("Workflow deleted.");
    } catch (err: any) {
      setWfError(err?.message || "Could not delete workflow");
    }
  };

  const runWorkflow = async () => {
    setWfError(null);
    setWfMsg(null);
    let id = wfEditId;
    if (!id) {
      id = await saveWorkflow();
      if (!id) return;
    }
    setWfBusy(true);
    try {
      const res = await apiFetch(`/api/v6/workflows/${id}/run`, {
        method: "POST",
        body: JSON.stringify({ query: wfQuery, timeout_seconds: deadline }),
      });
      setWfRunRes(res);
      await loadRuns(id);
      await loadWorkflows();
      await loadApprovals();
      setWfMsg(res.status === "AWAITING_APPROVAL" ? "Workflow paused at an approval gate. Review the pending human approval." : "Workflow run completed and saved to history.");
    } catch (err: any) {
      setWfError(err?.message || "Could not run workflow");
    } finally {
      setWfBusy(false);
    }
  };

  const controlRun = async (id: number, action: "cancel" | "resume") => {
    try {
      const run = await apiFetch(`/api/v6/workflow-runs/${id}/control?action=${action}`, {method:"POST"});
      setWfRunRes(run);
      setWfMsg("Run " + id + " - " + run.status);
      setWfError(null);
      await loadApprovals();
    } catch (e) {
      setWfError(e instanceof Error ? e.message : "Refresh run history");
    } finally {
      if (wfEditId) await loadRuns(wfEditId);
    }
  };

  const replayRun = async (runId: number) => {
    setWfError(null);
    setWfMsg(null);
    setWfBusy(true);
    try {
      const res = await apiFetch(`/api/v6/workflow-runs/${runId}/replay`, { method: "POST" });
      setWfRunRes(res);
      if (wfEditId) await loadRuns(wfEditId);
      await loadWorkflows();
      await loadApprovals();
      setWfMsg(`Replayed run #${runId} as a new traced run.`);
    } catch (err: any) {
      setWfError(err?.message || "Could not replay workflow run");
    } finally {
      setWfBusy(false);
    }
  };

  const createApproval = async () => {
    await apiFetch("/api/ai/approvals", {
      method: "POST",
      body: JSON.stringify({ action_type: "citizen_review_gate", target_summary: appSummary }),
    });
    await loadApprovals();
  };

  const decideApproval = async (id: number, status: "APPROVED" | "REJECTED") => {
    await apiFetch(`/api/ai/approvals/${id}/decide`, { method: "POST", body: JSON.stringify({ status }) });
    await loadApprovals();
  };

  if (loading || !user) return <div className="py-12 text-center text-sm text-slate-500">Loading AI Studio Pro...</div>;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap justify-between items-start gap-3">
        <div>
          <h1 className="text-2xl font-bold inline-flex items-center gap-2">
            <Cpu className="h-6 w-6 text-teal-600" /> AI Studio Pro - Command Center
          </h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Deep Research, Claim Fact-Checker, Model Comparison, Document Q&A, Visual Workflows &amp; Human-in-the-Loop Approvals.
          </p>
        </div>
        {routerMetrics && (
          <div className="text-xs rounded-lg border border-slate-200 dark:border-slate-800 px-3 py-2 bg-slate-50 dark:bg-navy-900">
            Warm Model: <strong>{routerMetrics.router?.warm_model}</strong> · Cache Hits: <strong>{routerMetrics.semantic_cache?.hits || 0}</strong>
          </div>
        )}
      </div>

      <details className="card-surface p-4 text-sm">
        <summary className="cursor-pointer font-semibold">Browse AI capabilities and MCP tools</summary>
        <div className="flex gap-4 my-3">
          <button onClick={async () => setDirectory((await apiFetch("/api/v5/agents/directory")).agents)}>AI capabilities</button>
          <button onClick={async () => setDirectory((await apiFetch("/api/v5/mcp/tools")).tools)}>MCP tools</button>
        </div>
        <ul className="max-h-64 overflow-auto space-y-3 break-words">{directory.map((item) => <li key={item.name}><strong>{item.name}</strong><p>{item.description || item.mode}</p></li>)}</ul>
      </details>

      <div className="flex flex-wrap gap-2">
        {[
          { id: "research", label: "Deep Research" },
          { id: "fact", label: "AI Fact Checker" },
          { id: "compare", label: "Model Compare" },
          { id: "doc", label: "Document Q&A" },
          { id: "workflow", label: "Workflow Builder" },
          { id: "approvals", label: "Human Approvals" },
        ].map((tItem) => (
          <button
            key={tItem.id}
            onClick={() => setTab(tItem.id as any)}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold border ${tab === tItem.id ? "bg-teal-600 text-white border-teal-600" : "border-slate-300 dark:border-slate-700"}`}
          >
            {tItem.label}
          </button>
        ))}
      </div>

      {tab === "research" && (
        <div className="card-surface rounded-xl p-5 space-y-4">
          <h2 className="font-bold text-base inline-flex items-center gap-2"><FileSearch className="h-4 w-4 text-teal-600" /> Grounded Deep Research Agent</h2>
          <div className="flex gap-2">
            <input value={researchTopic} onChange={(e) => setResearchTopic(e.target.value)} className="flex-1 rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm" />
            <button onClick={runDeepResearch} disabled={busy} className="px-4 py-2 rounded-lg bg-teal-600 text-white text-sm font-semibold">
              {busy ? "Running..." : "Run Research"}
            </button>
          </div>
          {researchRes && (
            <div className="rounded-lg bg-slate-50 dark:bg-navy-900 p-4 space-y-3 text-sm">
              <div className="text-xs text-slate-500">Model: {researchRes.model_used} · Graph Nodes Matched: {researchRes.graph_nodes_matched}</div>
              <div className="whitespace-pre-wrap">{researchRes.summary}</div>
            </div>
          )}
        </div>
      )}

      {tab === "fact" && (
        <div className="card-surface rounded-xl p-5 space-y-4">
          <h2 className="font-bold text-base inline-flex items-center gap-2"><ShieldCheck className="h-4 w-4 text-teal-600" /> Evidence-Grounded Claim Fact Checker</h2>
          <div className="flex gap-2">
            <input value={claim} onChange={(e) => setClaim(e.target.value)} className="flex-1 rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm" />
            <button onClick={runFactCheck} disabled={busy} className="px-4 py-2 rounded-lg bg-navy-900 text-white text-sm font-semibold">Verify Claim</button>
          </div>
          {factRes && (
            <div className="rounded-lg border border-slate-200 dark:border-slate-800 p-4 space-y-2 text-sm">
              <span className="inline-block px-2 py-0.5 rounded bg-teal-100 text-teal-900 font-bold text-xs">{factRes.verdict}</span>
              <p>{factRes.explanation}</p>
            </div>
          )}
        </div>
      )}

      {tab === "compare" && (
        <div className="card-surface rounded-xl p-5 space-y-4">
          <h2 className="font-bold text-base inline-flex items-center gap-2"><Activity className="h-4 w-4 text-teal-600" /> Sequential Local Model Comparison (`qwen2.5:3b` vs `qwen3:4b`)</h2>
          <div className="flex gap-2">
            <input value={compareQ} onChange={(e) => setCompareQ(e.target.value)} className="flex-1 rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm" />
            <button onClick={runCompare} disabled={busy} className="px-4 py-2 rounded-lg bg-teal-600 text-white text-sm font-semibold">Compare Models</button>
          </div>
          {compareRes && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {(compareRes.comparisons || []).map((c: any) => (
                <div key={c.model} className="rounded-lg border border-slate-200 dark:border-slate-800 p-3 text-xs space-y-2">
                  <div className="font-bold flex justify-between"><span>{c.model}</span><span>{c.duration_ms} ms</span></div>
                  <div className="whitespace-pre-wrap text-slate-700 dark:text-slate-300">{c.answer}</div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {tab === "doc" && (
        <div className="card-surface rounded-xl p-5 space-y-4">
          <h2 className="font-bold text-base">Document Vault Q&amp;A (Redacted Text Only)</h2>
          <div className="flex flex-wrap gap-2">
            <select value={docId} onChange={(e) => setDocId(Number(e.target.value))} className="rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm">
              {docs.length === 0 && <option value={0}>Upload a sample document first</option>}
              {docs.map((d) => <option key={d.id} value={d.id}>{d.original_filename}</option>)}
            </select>
            <input value={docQ} onChange={(e) => setDocQ(e.target.value)} className="flex-1 rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm" />
            <button onClick={askDocument} disabled={busy || !docId} className="px-4 py-2 rounded-lg bg-teal-600 text-white text-sm font-semibold">Ask Document</button>
          </div>
          {docAns && <div className="rounded-lg bg-slate-50 dark:bg-navy-900 p-4 text-sm whitespace-pre-wrap">{docAns.answer}</div>}
        </div>
      )}

      {tab === "workflow" && (
        <div className="space-y-4" data-testid="visual-workflow-builder">
          <div className="card-surface rounded-xl p-5 space-y-4">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h2 className="font-bold text-base inline-flex items-center gap-2"><GitPullRequest className="h-4 w-4 text-teal-600" /> Visual Workflow Builder &amp; Replay</h2>
                <p className="text-xs text-slate-500">Drag nodes on the canvas, connect them, validate the DAG, save, run and replay persisted traces. Approval gates always queue a pending human approval.</p>
              </div>
              <div className="flex flex-wrap gap-2">
                <button type="button" onClick={resetBuilder} className="rounded-lg border px-3 py-1.5 text-xs font-semibold">New workflow</button>
                <button type="button" onClick={loadSampleBuilder} className="rounded-lg border px-3 py-1.5 text-xs font-semibold">Load sample</button>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
              <div>
                <label htmlFor="wf-name" className="block text-[11px] font-semibold">Workflow name</label>
                <input id="wf-name" aria-label="Workflow name" value={wfName} onChange={(e) => setWfName(e.target.value)} maxLength={160} placeholder="Workflow name" className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2" />
              </div>
              <div>
                <label htmlFor="wf-description" className="block text-[11px] font-semibold">Description</label>
                <input id="wf-description" aria-label="Workflow description" value={wfDescription} onChange={(e) => setWfDescription(e.target.value)} maxLength={1000} placeholder="What does this workflow do?" className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2" />
              </div>
            </div>

            <div className="space-y-2">
              <h3 className="text-xs font-bold uppercase tracking-wide text-[var(--text-muted)]">Node palette ({wfNodes.length}/12 nodes · {wfEdges.length}/24 edges)</h3>
              <div className="flex flex-wrap gap-2">
                {WORKFLOW_NODE_TYPES.map((item) => (
                  <button
                    key={item.type}
                    type="button"
                    disabled={wfNodes.length >= 12}
                    onClick={() => addWorkflowNode(item.type)}
                    className="rounded-lg border border-teal-600 text-teal-800 dark:text-teal-200 px-2.5 py-1.5 text-xs font-semibold inline-flex items-center gap-1 hover:bg-teal-50 dark:hover:bg-navy-900 disabled:opacity-40"
                  >
                    <Plus className="h-3.5 w-3.5" /> {item.label}
                  </button>
                ))}
              </div>
            </div>

            {wfError && <p role="alert" className="rounded-lg border border-rose-300 bg-rose-50 dark:bg-rose-950/20 px-3 py-2 text-xs text-rose-700 dark:text-rose-300">{wfError}</p>}
            {wfMsg && <p role="status" className="rounded-lg border border-teal-200 bg-teal-50 dark:bg-teal-950/30 px-3 py-2 text-xs text-teal-800 dark:text-teal-200">{wfMsg}</p>}

            <div className="border border-[var(--border-subtle)] rounded-xl overflow-auto bg-slate-50/60 dark:bg-navy-950">
              <div id="workflow-canvas" className="relative" style={{ width: 920, height: 440, backgroundImage: "radial-gradient(circle, rgba(100,116,139,0.25) 1px, transparent 1px)", backgroundSize: "20px 20px" }}>
                <svg className="absolute inset-0 pointer-events-none" width="920" height="440" aria-hidden="true">
                  <defs>
                    <marker id="wf-arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
                      <path d="M0,0 L8,4 L0,8 Z" fill="#0d9488" />
                    </marker>
                  </defs>
                  {wfEdges.map((edge) => {
                    const a = wfNodes.find((n) => n.id === edge.from);
                    const b = wfNodes.find((n) => n.id === edge.to);
                    if (!a || !b) return null;
                    return (
                      <line
                        key={`${edge.from}-${edge.to}`}
                        x1={a.x + 90}
                        y1={a.y + 35}
                        x2={b.x + 90}
                        y2={b.y + 35}
                        stroke="#0d9488"
                        strokeWidth="2"
                        markerEnd="url(#wf-arrow)"
                      />
                    );
                  })}
                </svg>
                {wfNodes.length === 0 && (
                  <div className="absolute inset-0 flex items-center justify-center text-sm text-[var(--text-muted)] px-6 text-center">
                    Empty canvas. Add nodes from the palette above to start building a workflow.
                  </div>
                )}
                {wfNodes.map((node) => (
                  <div
                    key={node.id}
                    data-testid={`workflow-node-${node.id}`}
                    data-node-x={node.x}
                    data-node-y={node.y}
                    className={`absolute w-[180px] rounded-xl border-2 bg-[var(--bg-surface)] shadow-sm p-2 text-xs ${draggingNode === node.id ? "border-teal-500 shadow-lg z-20" : "border-slate-300 dark:border-slate-700 z-10"}`}
                    style={{ left: node.x, top: node.y }}
                  >
                    <div className="flex items-center justify-between gap-1">
                      <span className="font-mono font-bold text-[10px] text-[var(--text-muted)]">{node.id} · {node.type}</span>
                      <button type="button" aria-label={`Remove node ${node.id}`} onClick={() => removeWorkflowNode(node.id)} className="text-rose-600 shrink-0"><Trash2 className="h-3 w-3" /></button>
                    </div>
                    <input
                      aria-label={`Label for ${node.id}`}
                      value={node.label}
                      onChange={(e) => updateWorkflowNodeLabel(node.id, e.target.value)}
                      maxLength={80}
                      className="mt-1 w-full rounded border border-[var(--border-subtle)] bg-transparent px-1.5 py-1 text-[11px] font-semibold"
                    />
                    <button
                      type="button"
                      aria-label={`Drag node ${node.id}`}
                      onPointerDown={(e) => startNodeDrag(e, node)}
                      className="mt-1.5 w-full rounded bg-slate-100 dark:bg-navy-900 px-2 py-1 text-[10px] font-semibold inline-flex items-center justify-center gap-1 cursor-grab active:cursor-grabbing touch-none"
                    >
                      <GripVertical className="h-3 w-3" /> Drag to move ({node.x}, {node.y})
                    </button>
                  </div>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-[minmax(0,1fr)_minmax(0,1fr)_auto] gap-2 items-end">
              <div>
                <label htmlFor="wf-connect-from" className="block text-[11px] font-semibold">Connect from node</label>
                <select id="wf-connect-from" aria-label="Connect from node" value={connectFrom} onChange={(e) => setConnectFrom(e.target.value)} className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 px-2.5 py-1.5 text-sm">
                  <option value="">Select source...</option>
                  {wfNodes.map((n) => <option key={n.id} value={n.id}>{n.id} · {n.label}</option>)}
                </select>
              </div>
              <div>
                <label htmlFor="wf-connect-to" className="block text-[11px] font-semibold">Connect to node</label>
                <select id="wf-connect-to" aria-label="Connect to node" value={connectTo} onChange={(e) => setConnectTo(e.target.value)} className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 px-2.5 py-1.5 text-sm">
                  <option value="">Select target...</option>
                  {wfNodes.map((n) => <option key={n.id} value={n.id}>{n.id} · {n.label}</option>)}
                </select>
              </div>
              <button type="button" onClick={connectNodes} className="rounded-lg border border-teal-600 text-teal-800 dark:text-teal-200 px-3 py-1.5 text-xs font-semibold">Connect nodes</button>
            </div>

            {wfEdges.length > 0 && (
              <ul className="flex flex-wrap gap-2" aria-label="Workflow edges">
                {wfEdges.map((edge) => (
                  <li key={`${edge.from}-${edge.to}`} className="inline-flex items-center gap-1.5 rounded-full border border-[var(--border-subtle)] px-2.5 py-1 text-[11px] font-mono">
                    {edge.from} → {edge.to}
                    <button type="button" aria-label={`Remove edge ${edge.from} to ${edge.to}`} onClick={() => removeEdge(edge)} className="text-rose-600 font-bold">×</button>
                  </li>
                ))}
              </ul>
            )}

            <div className="flex flex-wrap gap-2">
              <button type="button" onClick={validateWorkflow} disabled={wfBusy} className="rounded-lg border border-navy-900 dark:border-slate-500 px-3 py-1.5 text-xs font-semibold">Validate DAG</button>
              <button type="button" onClick={saveWorkflow} disabled={wfBusy} className="rounded-lg bg-navy-900 text-white px-3 py-1.5 text-xs font-semibold inline-flex items-center gap-1"><Save className="h-3.5 w-3.5" /> {wfEditId ? "Update workflow" : "Save workflow"}</button>
              <button type="button" onClick={runWorkflow} disabled={wfBusy} className="rounded-lg bg-teal-600 hover:bg-teal-500 text-white px-3 py-1.5 text-xs font-semibold inline-flex items-center gap-1"><Play className="h-3.5 w-3.5" /> {wfBusy ? "Working..." : "Execute workflow"}</button>
            </div>

            {wfValidation && (
              <div data-testid="workflow-validation" className={`rounded-lg border px-3 py-2 text-xs ${wfValidation.valid ? "border-emerald-300 bg-emerald-50 dark:bg-emerald-950/20 text-emerald-800 dark:text-emerald-200" : "border-rose-300 bg-rose-50 dark:bg-rose-950/20 text-rose-700 dark:text-rose-300"}`}>
                {wfValidation.valid ? (
                  <span>Valid DAG · Execution order: <strong>{(wfValidation.execution_order || []).join(" → ")}</strong></span>
                ) : (
                  <span>Invalid workflow: {wfValidation.error}</span>
                )}
              </div>
            )}

            <div className="space-y-2">
              <label htmlFor="wf-query" className="block text-[11px] font-semibold">Execution query</label>
              <div className="flex flex-wrap gap-2">
                <label>Deadline (seconds) <input className="w-20 border bg-transparent" type="number" min={1} max={3600} value={deadline} onChange={e=>setDeadline(Number(e.target.value))} /></label>
                <input id="wf-query" aria-label="Execution query" value={wfQuery} onChange={(e) => setWfQuery(e.target.value)} maxLength={600} placeholder="Execution query" className="min-w-0 flex-1 rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm" />
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <section className="card-surface rounded-xl p-5 space-y-3">
              <h2 className="font-bold text-base inline-flex items-center gap-2"><GitPullRequest className="h-4 w-4 text-teal-600" /> Saved workflows</h2>
              {workflows.length === 0 ? <p className="text-xs text-[var(--text-muted)]">No saved workflows yet. Build one above and click Save workflow.</p> : (
                <div className="space-y-2">
                  {workflows.map((w) => (
                    <div key={w.id} className={`rounded-lg border p-3 flex flex-wrap justify-between items-center gap-2 text-xs ${wfEditId === w.id ? "border-teal-500" : "border-slate-200 dark:border-slate-800"}`}>
                      <div className="min-w-0">
                        <strong>{w.name}</strong>
                        <p className="text-[var(--text-muted)] break-words">Nodes: {(w.nodes_json || []).map((n: any) => n.id).join(" → ") || "none"} · Edges: {(w.edges_json || []).length}</p>
                      </div>
                      <div className="flex flex-wrap gap-1.5">
                        <button type="button" onClick={() => editWorkflow(w)} className="px-2.5 py-1 rounded border font-semibold">Open</button>
                        <button type="button" onClick={() => runWorkflow()} className="hidden" aria-hidden="true">hidden</button>
                        <button type="button" aria-label={`Delete workflow ${w.name}`} onClick={() => deleteWorkflow(w.id)} className="px-2.5 py-1 rounded border border-rose-300 text-rose-700 dark:text-rose-300 font-semibold">Delete</button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </section>

            <section className="card-surface rounded-xl p-5 space-y-3">
              <div className="flex items-center justify-between gap-2">
                <h2 className="font-bold text-base inline-flex items-center gap-2"><History className="h-4 w-4 text-teal-600" /> Run history &amp; replay</h2>
                {wfEditId && <button type="button" onClick={() => loadRuns(wfEditId)} className="text-xs font-semibold underline">Refresh runs</button>}
              </div>
              {!wfEditId ? <p className="text-xs text-[var(--text-muted)]">Open or save a workflow to load its persisted run history.</p> : wfRuns.length === 0 ? <p className="text-xs text-[var(--text-muted)]">No runs recorded for this workflow yet.</p> : (
                <div className="space-y-2 max-h-72 overflow-auto">
                  {wfRuns.map((run) => (
                    <div key={run.id} className="rounded-lg border border-slate-200 dark:border-slate-800 p-2.5 text-xs space-y-1">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <span className="font-semibold">Run #{run.id} · <span className="font-mono">{run.status}</span>{run.replay_of_run_id ? ` · replay of #${run.replay_of_run_id}` : ""}</span>
                        {["AWAITING_APPROVAL","RUNNING"].includes(run.status) && <button type="button" className="underline" onClick={()=>controlRun(run.id,"cancel")}>Cancel run</button>}
                        {run.status === "AWAITING_APPROVAL" && <button type="button" className="underline" onClick={()=>controlRun(run.id,"resume")}>Resume after decision</button>}
                        <button type="button" aria-label={`Replay run ${run.id}`} onClick={() => replayRun(run.id)} className="rounded border border-teal-600 px-2 py-0.5 font-semibold inline-flex items-center gap-1"><RotateCcw className="h-3 w-3" /> Replay</button>
                      </div>
                      <p className="text-[var(--text-muted)] break-words">Query: {run.query}</p>
                      <p className="text-[var(--text-muted)]">{new Date(run.created_at).toLocaleString("en-IN")}</p>
                    </div>
                  ))}
                </div>
              )}
            </section>
          </div>

          {wfRunRes && (
            <section className="card-surface rounded-xl p-5 space-y-3" data-testid="workflow-run-result">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 className="font-bold text-base">Latest run trace: <span className="font-mono">{wfRunRes.status}</span></h2>
                <span className="text-xs text-[var(--text-muted)]">{wfRunRes.run_uuid}{wfRunRes.replay_of_run_id ? ` · replay of #${wfRunRes.replay_of_run_id}` : ""}</span>
              </div>
              <p className="text-xs">Query: <strong>{wfRunRes.query}</strong></p>
              <ol className="space-y-2">
                {(wfRunRes.trace || []).map((step: any) => (
                  <li key={`${step.step}-${step.node_id}`} className="rounded-lg border border-[var(--border-subtle)] p-2.5 text-xs">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="font-semibold">{step.step}. {step.label} <span className="font-mono text-[10px] text-[var(--text-muted)]">({step.node})</span></span>
                      <span className={`font-mono font-bold ${step.status === "AWAITING_APPROVAL" ? "text-amber-700 dark:text-amber-300" : "text-emerald-700 dark:text-emerald-300"}`}>{step.status}</span>
                    </div>
                    {step.node === "summarize" && step.summary && <p className="mt-1 text-[var(--text-secondary)]">{step.summary}</p>}
                    {step.node === "fraud_scan" && step.classification && <p className="mt-1">Classification: {step.classification}</p>}
                    {step.node === "fact_check" && step.verdict && <p className="mt-1">Verdict: {step.verdict}</p>}
                    {step.node === "search_schemes" && <p className="mt-1">Matched schemes: {step.matched}</p>}
                    {step.node === "check_eligibility" && <p className="mt-1">Candidates: {(step.candidates || []).join(", ") || "none"}</p>}
                    {step.approval_id && step.status === "AWAITING_APPROVAL" && <p className="mt-1 text-amber-700 dark:text-amber-300">Pending approval #{step.approval_id} created for human decision.</p>}
                  </li>
                ))}
              </ol>
              {(wfRunRes.output?.summary || wfRunRes.output?.fraud_classification) && (
                <div className="rounded-lg bg-slate-50 dark:bg-navy-900 p-3 text-xs space-y-1">
                  {wfRunRes.output?.summary && <p><strong>Summary:</strong> {wfRunRes.output.summary}</p>}
                  {wfRunRes.output?.fraud_classification && <p><strong>Fraud screen:</strong> {wfRunRes.output.fraud_classification}</p>}
                </div>
              )}
            </section>
          )}
        </div>
      )}

      {tab === "approvals" && (
        <div className="card-surface rounded-xl p-5 space-y-4">
          <h2 className="font-bold text-base inline-flex items-center gap-2"><CheckCircle2 className="h-4 w-4 text-teal-600" /> Human-in-the-Loop Approval Gate</h2>
          <div className="flex gap-2">
            <input value={appSummary} onChange={(e) => setAppSummary(e.target.value)} className="flex-1 rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm" />
            <button onClick={createApproval} className="px-4 py-2 rounded-lg bg-navy-900 text-white text-xs font-semibold">Queue Approval</button>
            <button onClick={loadApprovals} className="px-3 py-2 rounded-lg border text-xs font-semibold">Refresh</button>
          </div>
          <div className="space-y-2">
            {approvals.length === 0 && <p className="text-xs text-[var(--text-muted)]">No approval requests yet.</p>}
            {approvals.map((a) => (
              <div key={a.id} className="rounded-lg border border-slate-200 dark:border-slate-800 p-3 flex justify-between items-center text-xs">
                <div>
                  <strong>{a.target_summary}</strong> · <span className="font-mono">{a.status}</span>
                </div>
                {a.status === "PENDING" && (
                  <div className="flex gap-2">
                    <button onClick={() => decideApproval(a.id, "APPROVED")} className="px-2.5 py-1 rounded bg-emerald-600 text-white font-semibold">Approve</button>
                    <button onClick={() => decideApproval(a.id, "REJECTED")} className="px-2.5 py-1 rounded bg-rose-600 text-white font-semibold">Reject</button>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
