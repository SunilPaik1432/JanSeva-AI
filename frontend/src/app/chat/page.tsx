"use client";

import ChatMarkdown from "@/components/ChatMarkdown";
import React, { useEffect, useState, useCallback, useRef } from "react";
import { useRouter } from "next/navigation";
import {
  Bot,
  CheckCircle2,
  Cpu,
  Edit3,
  ExternalLink,
  MessageSquarePlus,
  Mic,
  MicOff,
  RotateCcw,
  Send,
  Square,
  Trash2,
  Volume2,
  Wrench,
} from "lucide-react";
import Link from "next/link";
import { t } from "@/lib/i18n";
import { apiFetch, getApiBase, getStoredToken } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { VerificationBadge } from "@/components/StatusBadges";

const STARTERS = [
  "What government schemes are available for small businesses?",
  "Which documents are required for an MSME loan?",
  "Help me find education assistance programmes.",
  "How can I check my eligibility?",
  "Is this loan offer suspicious? Pay ₹1500 fee and share OTP on bit.ly/loan",
  "Explain PM MUDRA Yojana in Marathi.",
];

const SAFE_VOICE_NAV: Record<string, string> = {
  "open dashboard": "/dashboard",
  "explore schemes": "/schemes",
  "open eligibility": "/eligibility",
  "open document center": "/documents",
  "open application tracker": "/applications",
  "open settings": "/settings",
};

export default function ChatWorkspacePage() {
  const router = useRouter();
  const { user, loading, lang } = useApp();
  const [history,setHistory]=useState("");
  const [feedback,notify]=useState("");
  const [sessions, setSessions] = useState<any[]>([]);
  const [modelHealth, setModelHealth] = useState<any>(null);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [messages, setMessages] = useState<any[]>([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [streamStatus, setStreamStatus] = useState<string | null>(null);
  const [lastPrompt, setLastPrompt] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selectedCitations, setSelectedCitations] = useState<any[]>([]);
  const [listening, setListening] = useState(false);
  const [voiceNote, setVoiceNote] = useState<string | null>(null);
  const [pageContext, setPageContext] = useState<string | null>(null);
  const recognitionRef = useRef<any>(null);
  const abortRef = useRef<AbortController | null>(null);
  const tempIdRef = useRef<number>(100000);
  const selection = useRef(0);
  const [hosted, setHosted] = useState(false);
  const [personalize, setPersonalize] = useState(false);
  const conversation = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const box = conversation.current;
    if (box && (sending || messages.at(-1)?.model_used)) box.scrollTop = box.scrollHeight;
  }, [messages, sending]);

  const loadSessions = useCallback(async () => {
    const res = await apiFetch("/api/chat/sessions");
    setSessions(res.sessions || []);
    setModelHealth(res.model_health);
    return res.sessions || [];
  }, []);

  const loadSessionDetail = async (id: number) => {
    if (sending) return;
    const ticket = ++selection.current;
    setHosted(false);
    setPageContext(null);
    setMessages([]);
    setSelectedCitations([]);
    setActiveId(id);
    const detail = await apiFetch(`/api/chat/sessions/${id}`);
    if (ticket !== selection.current) return;
    setMessages(detail.messages || []);
    const lastAsst = [...(detail.messages || [])].reverse().find((m) => m.role === "assistant");
    setSelectedCitations(lastAsst?.citations || []);
  };

  useEffect(() => {
    if (typeof window === "undefined") return;
    const params = new URLSearchParams(window.location.search);
    const prompt = params.get("prompt");
    if (prompt && prompt.trim()) setInput(prompt.trim().slice(0, 1000));
    const ctx = params.get("page_context") || params.get("page");
    if (ctx && ctx.trim()) setPageContext(ctx.trim().slice(0, 200));
  }, []);

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
      return;
    }
    if (user) {
      loadSessions().then((list) => {
        // A Copilot prompt starts a clean conversation, independent of prior history.
        const params = new URLSearchParams(window.location.search);
        if (list.length > 0 && !params.has("prompt") && !params.has("page_context") && !params.has("page")) {
          loadSessionDetail(list[0].id);
        }
      });
    }
  }, [user, loading, router, loadSessions]);

  const startNewSession = async () => {
    if (sending) return;
    selection.current++;
    setHosted(false);
    setPageContext(null);
    const s = await apiFetch("/api/chat/sessions", {
      method: "POST",
      body: JSON.stringify({ title: "New Consultation", language: lang }),
    });
    await loadSessions();
    setActiveId(s.id);
    setMessages([]);
    setSelectedCitations([]);
  };

  const renameSession = async (id: number, currentTitle: string) => {
    const next = window.prompt("Rename conversation:", currentTitle);
    if (!next || !next.trim()) return;
    await apiFetch(`/api/chat/sessions/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ title: next.trim() }),
    });
    loadSessions();
  };

  const deleteSession = async (id: number) => {
    await apiFetch(`/api/chat/sessions/${id}`, { method: "DELETE" });
    const list = await loadSessions();
    if (activeId === id) {
      if (list.length > 0) loadSessionDetail(list[0].id);
      else {
        setActiveId(null);
        setMessages([]);
      }
    }
  };

  const startVoiceInput = () => {
    setVoiceNote(null);
    if (typeof window === "undefined") return;
    const SpeechRec = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRec) {
      setVoiceNote("Browser SpeechRecognition is unsupported in this browser. Type your question below.");
      return;
    }
    try {
      const rec = new SpeechRec();
      rec.lang = lang === "hi" ? "hi-IN" : lang === "mr" ? "mr-IN" : "en-IN";
      rec.interimResults = false;
      rec.maxAlternatives = 1;
      rec.onstart = () => setListening(true);
      rec.onerror = (ev: any) => {
        setListening(false);
        setVoiceNote(`Microphone/Speech error: ${ev.error || "permission denied or unavailable"}.`);
      };
      rec.onend = () => setListening(false);
      rec.onresult = (ev: any) => {
        const transcript = (ev.results?.[0]?.[0]?.transcript || "").trim();
        if (!transcript) {
          setVoiceNote("No speech detected.");
          return;
        }
        const navTarget = SAFE_VOICE_NAV[transcript.toLowerCase()];
        if (navTarget) {
          router.push(navTarget);
          return;
        }
        setInput(transcript);
        setVoiceNote("Transcript preview populated (uses browser speech service). Confirm before sending.");
      };
      recognitionRef.current = rec;
      rec.start();
    } catch {
      setListening(false);
      setVoiceNote("Unable to start microphone input.");
    }
  };

  const stopVoiceInput = () => {
    recognitionRef.current?.stop();
    setListening(false);
  };

  const speakText = (txt: string) => {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const utt = new SpeechSynthesisUtterance(txt.slice(0, 1000));
    utt.lang = lang === "hi" ? "hi-IN" : lang === "mr" ? "mr-IN" : "en-IN";
    window.speechSynthesis.speak(utt);
  };

  const stopSpeaking = () => {
    if (typeof window !== "undefined" && "speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
  };

  const stopGeneration = () => {
    abortRef.current?.abort();
    setSending(false);
    setStreamStatus(null);
  };

  const sendMessage = async (textOverride?: string) => {
    const content = (textOverride ?? input).trim();
    if (!content || sending) return;
    setError(null);
    setLastPrompt(content);
    selection.current++;
    setHosted(false);
    setSending(true);
    setStreamStatus("Connecting to JanSeva Orchestrator...");
    if (!textOverride) setInput("");

    tempIdRef.current += 1;
    const optimisticUser = { id: tempIdRef.current, role: "user", content, citations: [], tool_events: [] };
    tempIdRef.current += 1;
    const streamAsstId = tempIdRef.current;
    const streamingAsst = { id: streamAsstId, role: "assistant", content: "", citations: [], tool_events: [] };
    setMessages((prev) => [...prev, optimisticUser, streamingAsst]);

    const controller = new AbortController();
    abortRef.current = controller;

    try {
      const token = getStoredToken();
      const headers: Record<string, string> = { "Content-Type": "application/json" };
      if (token) headers["Authorization"] = `Bearer ${token}`;

      const res = await fetch(`${getApiBase()}/api/chat/stream`, {
        method: "POST",
        headers,
        credentials: "include",
        signal: controller.signal,
        body: JSON.stringify({
          session_id: activeId,
          message: content,
          language: lang,
          allow_hosted: hosted && !personalize,
          include_profile_context: personalize,
          page_context: pageContext,
        }),
      });

      if (!res.ok || !res.body) {
        throw new Error(`Stream request failed (${res.status})`);
      }

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      let currentEvent = "message";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop() || "";

        for (const rawLine of lines) {
          const line = rawLine.trimEnd();
          if (line.startsWith("event:")) {
            currentEvent = line.slice(6).trim();
          } else if (line.startsWith("data:")) {
            const rawJson = line.slice(5).trim();
            if (!rawJson) continue;
            try {
              const payload = JSON.parse(rawJson);
              if (currentEvent === "status") {
                setStreamStatus(payload.stage || "Processing...");
              } else if (currentEvent === "metadata") {
                if (payload.session_id) setActiveId(payload.session_id);
                setSelectedCitations(payload.citations || []);
                setMessages((prev) =>
                  prev.map((m) =>
                    m.id === streamAsstId
                      ? { ...m, citations: payload.citations || [], tool_events: payload.tool_events || [] }
                      : m
                  )
                );
              } else if (currentEvent === "token") {
                setStreamStatus(null);
                setMessages((prev) =>
                  prev.map((m) =>
                    m.id === streamAsstId ? { ...m, content: (m.content || "") + (payload.delta || "") } : m
                  )
                );
              } else if (currentEvent === "done") {
                if (payload.session_id) setActiveId(payload.session_id);
                setSelectedCitations(payload.citations || []);
                setMessages((prev) =>
                  prev.map((m) =>
                    m.id === streamAsstId
                      ? {
                          ...m,
                          id: payload.message_id || m.id,
                          content: payload.answer || m.content,
                          citations: payload.citations || m.citations,
                          tool_events: payload.tool_events || m.tool_events,
                          model_used: payload.model_used,
                          fallback_used: payload.fallback_used,
                          latency_ms: payload.latency_ms,
                        }
                      : m
                  )
                );
                loadSessions();
              }
            } catch {
              // ignore partial frame
            }
          }
        }
      }
    } catch (e: any) {
      if (e?.name === "AbortError") {
        setMessages((prev) =>
          prev.map((m) =>
            m.id === streamAsstId && !m.content ? { ...m, content: "[Generation stopped by user]" } : m
          )
        );
      } else {
        setMessages(prev => prev.filter(m => m.id !== streamAsstId || m.content));
        setError(e?.message || "Failed to generate response");
      }
    } finally {
      abortRef.current = null;
      setSending(false);
      setStreamStatus(null);
    }
  };

  if (loading || !user) return <div className="py-12 text-center text-sm text-slate-500">Loading AI Workspace...</div>;

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 min-h-[75vh]">
      <aside className="lg:col-span-3 card-surface rounded-xl p-3 flex flex-col gap-3">
        <button
          onClick={startNewSession}
          className="w-full py-2 px-3 rounded-lg bg-navy-900 hover:bg-navy-800 text-white text-sm font-semibold inline-flex items-center justify-center gap-2"
        >
          <MessageSquarePlus className="h-4 w-4" /> New Consultation
        </button>

        <div className="text-xs rounded-lg bg-slate-50 dark:bg-navy-900 p-2.5 space-y-1">
          <div className="flex items-center gap-1.5 font-semibold">
            <Cpu className="h-3.5 w-3.5 text-teal-600" />
            <span>Model Status:</span>
            <span role="status" className={modelHealth?.available ? "text-emerald-800 dark:text-emerald-300" : "text-amber-800 dark:text-amber-300"}>
              {modelHealth?.available ? "Local Ollama Online" : "Deterministic Fallback"}
            </span>
          </div>
          <p className="text-[11px] text-slate-500 truncate" data-testid="chat-model-status">
            Model: {modelHealth?.available ? (modelHealth.router?.warm_model || "configured Ollama model") : "deterministic fallback (no live LLM)"}
          </p>
          {modelHealth?.models?.length > 0 && (
            <p className="text-[11px] text-slate-500 truncate">Installed models: {modelHealth.models.join(", ")}</p>
          )}
        </div>

        <div className="flex-1 space-y-1 overflow-y-auto max-h-[55vh]">
          <input type="search" aria-label={t(lang,"history_search")} placeholder={t(lang,"history_search")} className="w-full p-2 mb-2 rounded-lg border border-[var(--border-subtle)] text-sm bg-transparent" value={history} onChange={e=>setHistory(e.target.value)}/>
          {sessions.filter(s=>s.title?.toLowerCase().includes(history.trim().toLowerCase())).map((s) => (
            <div
              key={s.id}
              className={`rounded-lg p-2 text-xs flex items-center justify-between gap-1 cursor-pointer ${
                activeId === s.id ? "bg-teal-50 dark:bg-navy-900 border border-teal-500" : "hover:bg-slate-50 dark:hover:bg-navy-900"
              }`}
              onClick={() => loadSessionDetail(s.id)}
            >
              <span className="truncate font-medium">{s.title}</span>
              <div className="flex items-center gap-1 shrink-0" onClick={(e) => e.stopPropagation()}>
                <button aria-label="Rename" onClick={() => renameSession(s.id, s.title)} className="p-1 hover:text-teal-600">
                  <Edit3 className="h-3 w-3" />
                </button>
                <button aria-label="Delete" onClick={() => deleteSession(s.id)} className="p-1 hover:text-rose-600">
                  <Trash2 className="h-3 w-3" />
                </button>
              </div>
            </div>
          ))}
        </div>
      </aside>

      <section className="order-first lg:order-none min-h-[65vh] lg:col-span-9 xl:col-span-7 min-w-0 card-surface rounded-xl flex flex-col overflow-hidden">
        <div className="p-3 border-b dark:border-slate-800 flex items-center justify-between text-xs">
          <span className="font-bold inline-flex items-center gap-1.5">
            <Bot className="h-4 w-4 text-teal-600" /> JanSeva Orchestrator (LangGraph + Hybrid RAG)
          </span>
          <div className="flex items-center gap-2">
            {pageContext && (
              <span data-testid="contextual-page-indicator" className="rounded-full border border-teal-500 px-2 py-0.5 text-[10px] font-semibold text-teal-800 dark:text-teal-200" title="Copilot uses this page as read-only context">
                Page context: {pageContext}
              </span>
            )}
            <button type="button" onClick={stopSpeaking} className="text-[11px] text-slate-500 hover:text-rose-600 inline-flex items-center gap-1">
              <Square className="h-3 w-3" /> Stop Audio
            </button>
            <span className="text-slate-500">Lang: {lang.toUpperCase()}</span>
          </div>
        </div>

        <div ref={conversation} className="flex-1 p-4 space-y-4 overflow-y-auto max-h-[56vh]">
          {messages.length === 0 && (
            <div className="space-y-3">
              <p className="text-sm text-slate-600 dark:text-slate-400">
                Ask about government schemes, required documents, eligibility rules, or suspicious offers:
              </p>
              <div className="grid grid-cols-1 gap-2">
                {STARTERS.map((q) => (
                  <button
                    key={q}
                    onClick={() => sendMessage(q)}
                    className="text-left text-xs rounded-lg border border-slate-200 dark:border-slate-800 p-2.5 hover:border-teal-500 hover:bg-teal-50/40 dark:hover:bg-navy-900"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          )}

          {messages.map((m) => (
            <div
              key={m.id}
              className={`min-w-0 max-w-full rounded-xl p-3.5 text-sm space-y-2 ${
                m.role === "user"
                  ? "bg-navy-900 text-white ml-8"
                  : "bg-slate-50 dark:bg-navy-900 border border-slate-200 dark:border-slate-800 mr-4"
              }`}
            >
              {m.role === "assistant" ? <ChatMarkdown text={m.content} /> : <div dir="auto" className="whitespace-pre-wrap break-words leading-relaxed">{m.content}</div>}
              {m.citations?.length > 0 && <button type="button" className="underline" onClick={()=>setSelectedCitations(m.citations)}>{lang==="hi"?"स्रोत":lang==="mr"?"संदर्भ":"Sources"} ({m.citations.length})</button>}
              {m.role === "assistant" && (
                <div className="flex flex-wrap items-center gap-2 pt-1 text-[11px] text-slate-500 border-t border-slate-200 dark:border-slate-800">
                  <button type="button" onClick={() => speakText(m.content)} className="text-teal-600 font-semibold inline-flex items-center gap-1">
                    <Volume2 className="h-3.5 w-3.5" /> Read Aloud
                  </button>
                  <button type="button" className="font-semibold" onClick={async()=>{
                    try{await navigator.clipboard.writeText(m.content);notify("Answer copied")}catch{notify("Copy unavailable. Select the answer to copy it.")}
                  }}>{t(lang,"copy_answer")}</button>
                  {m.model_used && <span data-testid="model-used" className="font-medium text-[var(--text-secondary)]">{lang==="hi"?"मॉडल":lang==="mr"?"मॉडेल":"Model"}: {m.model_used}</span>}
                  {m.latency_ms !== undefined && <span>{m.latency_ms} ms</span>}
                  {m.fallback_used && <span className="text-amber-800 dark:text-amber-300 font-semibold">{lang==="hi"?"नियम आधारित उत्तर":lang==="mr"?"नियमांवर आधारित उत्तर":"Fallback Mode"}</span>}
                  <details className="w-full"><summary className="cursor-pointer">Execution details</summary>
                  {m.fallback_used && <span className="text-amber-800 dark:text-amber-300 font-semibold">Deterministic fallback — live LLM inference was unavailable. </span>}
                  {m.tool_events?.map((te: any, i: number) => (
                    <span key={i} className="inline-flex items-center gap-1 rounded bg-white dark:bg-navy-950 px-1.5 py-0.5 border">
                      <Wrench className="h-3 w-3 text-teal-600" /> {te.tool_name} ({te.status})
                    </span>
                  ))}
                  </details>
                </div>
              )}
            </div>
          ))}
          {sending && (
            <div className="flex items-center justify-between gap-2 text-xs text-slate-500 bg-slate-100 dark:bg-navy-900 rounded-lg px-3 py-2">
              <span className="animate-pulse">{streamStatus || "Streaming grounded tokens..."}</span>
              <button type="button" onClick={stopGeneration} className="text-rose-600 font-semibold inline-flex items-center gap-1">
                <Square className="h-3 w-3" /> Stop
              </button>
            </div>
          )}
          {error && (
            <div className="flex items-center justify-between gap-2 text-xs text-rose-600">
              <span>{error}</span>
              {lastPrompt && (
                <button type="button" onClick={() => sendMessage(lastPrompt)} className="underline inline-flex items-center gap-1">
                  <RotateCcw className="h-3 w-3" /> Retry
                </button>
              )}
            </div>
          )}
          {voiceNote && <div className="text-xs text-teal-700 dark:text-teal-300">{voiceNote}</div>}
          <p className="text-[11px] text-[var(--text-muted)]">
            Voice input uses your browser&apos;s SpeechRecognition API (may process audio externally per browser vendor); JanSeva AI does not store raw voice recordings.
          </p>
        </div>

        <div className="flex flex-wrap gap-x-3 gap-y-1 text-xs px-3 py-2">
          <label className="block"><input type="checkbox" disabled={personalize || sending} checked={hosted} onChange={e => setHosted(e.target.checked)} /> {lang === "hi" ? "केवल इस बार प्रश्न और पेज का नाम बाहरी AI को भेजें। निजी जानकारी न लिखें।" : lang === "mr" ? "फक्त यावेळी प्रश्न आणि पानाचे नाव बाह्य AI कडे पाठवा. खाजगी माहिती लिहू नका." : "Send this question and page label to external AI once. Omit personal information."}</label>
          <label><input type="checkbox" checked={personalize} onChange={e => setPersonalize(e.target.checked)} /> {lang==="hi"?"स्थानीय पात्रता, सहेजी गई जानकारी और पिछले प्रश्न इस्तेमाल करें":lang==="mr"?"स्थानिक पात्रता, जतन केलेली माहिती आणि मागील प्रश्न वापरा":"Use local eligibility, saved memory and prior questions"}</label>
          <label className="cursor-pointer font-semibold text-teal-800 dark:text-teal-200 focus-within:ring-2">Attach text
            <input type="file" className="sr-only" accept=".txt,.md,.csv" disabled={sending} onChange={async e=>{
              const file=e.target.files?.[0];e.target.value="";
              if(!file)return;
              if(!/\.(txt|md|csv)$/i.test(file.name)||file.size>3000){notify("Choose a text file up to 3 KB.");return}
              try{const text=await file.text();if(text.includes("\0")||text.length+input.length>3500)throw new Error();
                setInput(old=>old+"\n[Attached text]\n"+text);notify("Text added. Remove sensitive details before sending.");
              }catch{notify("Cannot attach this file. Use a shorter plain-text file.")}
            }}/>
          </label>
          <Link href="/research">Research</Link><Link href="/ai-studio">Fact check & workflows</Link>
          <Link href="/documents">{t(lang,"nav_documents")}</Link><Link href="/applications">{t(lang,"nav_applications")}</Link>
          <span role="status">{feedback}</span>
        </div>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            sendMessage();
          }}
          className="p-3 border-t dark:border-slate-800 flex gap-2"
        >
          <button
            type="button"
            aria-label={listening ? "Stop Voice Input" : "Start Voice Input"}
            onClick={listening ? stopVoiceInput : startVoiceInput}
            className={`px-3 py-2 rounded-lg border text-xs font-semibold ${listening ? "bg-rose-600 text-white" : "hover:bg-slate-100 dark:hover:bg-navy-900"}`}
            title="Voice input uses browser SpeechRecognition (may use browser speech service). No audio is stored."
          >
            {listening ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
          </button>
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask a question about Indian government schemes..."
            className="min-w-0 flex-1 rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm"
          />
          <button
            type="submit"
            disabled={sending || !input.trim()}
            className="px-4 py-2 rounded-lg bg-teal-600 hover:bg-teal-500 text-white text-sm font-semibold inline-flex items-center gap-1.5 disabled:opacity-50"
          >
            <Send className="h-4 w-4" /> Send
          </button>
        </form>
      </section>

      <aside className="lg:col-span-12 xl:col-span-2 min-w-0 card-surface rounded-xl p-4 space-y-3">
        <h2 className="font-bold text-sm inline-flex items-center gap-1.5">
          <CheckCircle2 className="h-4 w-4 text-emerald-600" /> Grounded Source Citations
        </h2>
        {selectedCitations.length === 0 ? (
          <p className="text-xs text-slate-500">
            Citations from retrieved official scheme records will appear here for verification.
          </p>
        ) : (
          <div className="space-y-2">
            {selectedCitations.map((c, idx) => (
              <div key={idx} className="rounded-lg border border-slate-200 dark:border-slate-800 p-2.5 text-xs space-y-1">
                <div className="flex flex-wrap items-center justify-between gap-1">
                  <span className="font-semibold break-words min-w-0">{c.title}</span>
                  <VerificationBadge status={c.verification_status} />
                </div>
                {/^https?:\/\//i.test(c.url) && <a href={c.url} target="_blank" rel="noreferrer" className="text-teal-600 underline inline-flex items-center gap-1 break-all">
                  {c.url} <ExternalLink className="h-3 w-3 shrink-0" />
                </a>}
              </div>
            ))}
          </div>
        )}
      </aside>
    </div>
  );
}
