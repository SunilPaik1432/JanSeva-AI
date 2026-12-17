"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import {
  Accessibility,
  Brain,
  Download,
  MessageSquarePlus,
  Pencil,
  Plus,
  Save,
  Settings,
  Trash2,
  X,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import {
  LangCode,
  LANGUAGE_LABELS,
  SUPPORTED_LANG_CODES,
  getTextDirection,
  t,
} from "@/lib/i18n";

interface AIMemory {
  id: number;
  key: string;
  content: string;
  category: string;
  source: string;
  is_enabled: boolean;
  created_at: string;
  updated_at: string;
}

const MEMORY_CATEGORIES = ["preference", "accessibility", "communication", "business", "other"];

export default function SettingsPage() {
  const router = useRouter();
  const { user, loading, lang, setLang, theme, setTheme, a11y, setA11y, refreshUser } = useApp();
  const [fullName, setFullName] = useState("");
  const [stateName, setStateName] = useState("");
  const [age, setAge] = useState("");
  const [msg, setMsg] = useState<string | null>(null);

  const [fbCategory, setFbCategory] = useState("scheme_info");
  const [fbDesc, setFbDesc] = useState("");

  // User-controlled AI memory manager
  const [memories, setMemories] = useState<AIMemory[]>([]);
  const [maxMemories, setMaxMemories] = useState(50);
  const [memoryKey, setMemoryKey] = useState("");
  const [memoryContent, setMemoryContent] = useState("");
  const [memoryCategory, setMemoryCategory] = useState("preference");
  const [memoryMsg, setMemoryMsg] = useState<string | null>(null);
  const [memoryErr, setMemoryErr] = useState<string | null>(null);
  const [memoryBusy, setMemoryBusy] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editingContent, setEditingContent] = useState("");

  const loadMemories = useCallback(async () => {
    try {
      const res = await apiFetch<{ memories: AIMemory[]; max_memories: number }>("/api/v6/memory");
      setMemories(res.memories || []);
      setMaxMemories(res.max_memories || 50);
    } catch (err: any) {
      setMemoryErr(err?.message || "Could not load AI memories");
    }
  }, []);

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
      return;
    }
    if (user) {
      setFullName(user.full_name || "");
      setStateName(user.profile?.state || "");
      setAge(user.profile?.age ? String(user.profile.age) : "");
      loadMemories();
    }
  }, [user, loading, router, loadMemories]);

  const saveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch("/api/profile", {
      method: "PUT",
      body: JSON.stringify({
        full_name: fullName,
        state: stateName || null,
        age: age ? Number(age) : null,
      }),
    });
    await refreshUser();
    setMsg("Profile & preferences saved.");
  };

  const changeLanguage = async (next: LangCode) => {
    await setLang(next);
    setMsg(`Language set to ${LANGUAGE_LABELS[next]}. Direction: ${getTextDirection(next).toUpperCase()}.`);
  };

  const clearChats = async () => {
    const res = await apiFetch("/api/chat/sessions", { method: "DELETE" });
    setMsg(`Cleared ${res.deleted_count} chat session(s).`);
  };

  const submitFeedback = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch("/api/feedback", {
      method: "POST",
      body: JSON.stringify({ category: fbCategory, description: fbDesc }),
    });
    setFbDesc("");
    setMsg("Thank you! Feedback submitted for administrator review.");
  };

  const addMemory = async (e: React.FormEvent) => {
    e.preventDefault();
    setMemoryErr(null);
    setMemoryMsg(null);
    const cleanKey = memoryKey.trim().toLowerCase().replace(/\s+/g, "_");
    if (!cleanKey || !memoryContent.trim()) {
      setMemoryErr("Enter a memory key and content.");
      return;
    }
    setMemoryBusy(true);
    try {
      await apiFetch("/api/v6/memory", {
        method: "POST",
        body: JSON.stringify({
          key: cleanKey,
          content: memoryContent.trim(),
          category: memoryCategory,
          is_enabled: true,
        }),
      });
      setMemoryKey("");
      setMemoryContent("");
      setMemoryCategory("preference");
      setMemoryMsg("AI memory saved. Prompt-injection and ID-like content is sanitized automatically.");
      await loadMemories();
    } catch (err: any) {
      setMemoryErr(err?.message || "Could not save AI memory");
    } finally {
      setMemoryBusy(false);
    }
  };

  const toggleMemory = async (mem: AIMemory) => {
    setMemoryErr(null);
    try {
      await apiFetch(`/api/v6/memory/${mem.id}`, {
        method: "PUT",
        body: JSON.stringify({ is_enabled: !mem.is_enabled }),
      });
      await loadMemories();
    } catch (err: any) {
      setMemoryErr(err?.message || "Could not update AI memory");
    }
  };

  const startEditMemory = (mem: AIMemory) => {
    setEditingId(mem.id);
    setEditingContent(mem.content);
  };

  const saveMemoryEdit = async (id: number) => {
    setMemoryErr(null);
    try {
      await apiFetch(`/api/v6/memory/${id}`, {
        method: "PUT",
        body: JSON.stringify({ content: editingContent.trim() }),
      });
      setEditingId(null);
      setEditingContent("");
      setMemoryMsg("AI memory updated.");
      await loadMemories();
    } catch (err: any) {
      setMemoryErr(err?.message || "Could not update AI memory");
    }
  };

  const deleteMemory = async (id: number) => {
    setMemoryErr(null);
    try {
      await apiFetch(`/api/v6/memory/${id}`, { method: "DELETE" });
      if (editingId === id) setEditingId(null);
      setMemoryMsg("AI memory deleted.");
      await loadMemories();
    } catch (err: any) {
      setMemoryErr(err?.message || "Could not delete AI memory");
    }
  };

  const exportMemories = async () => {
    setMemoryErr(null);
    try {
      const data = await apiFetch<any>("/api/v6/memory/export");
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "janseva-ai-memory-export.json";
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 10000);
      setMemoryMsg("AI memory export downloaded.");
    } catch (err: any) {
      setMemoryErr(err?.message || "Could not export AI memories");
    }
  };

  const clearMemories = async () => {
    setMemoryErr(null);
    setMemoryBusy(true);
    try {
      const res = await apiFetch<{ deleted_count: number }>("/api/v6/memory", { method: "DELETE" });
      setEditingId(null);
      setMemoryMsg(`Deleted ${res.deleted_count} AI memory item(s).`);
      await loadMemories();
    } catch (err: any) {
      setMemoryErr(err?.message || "Could not clear AI memories");
    } finally {
      setMemoryBusy(false);
    }
  };

  if (loading || !user) return <div className="py-12 text-center text-sm text-slate-500">Loading Settings...</div>;

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold inline-flex items-center gap-2">
        <Settings className="h-6 w-6 text-teal-600" /> {t(lang, "settings_title")}
      </h1>

      {msg && <div role="status" className="rounded-lg bg-emerald-50 border border-emerald-200 px-4 py-2.5 text-sm text-emerald-800">{msg}</div>}

      <form onSubmit={saveProfile} className="card-surface rounded-xl p-5 space-y-4">
        <h2 className="font-bold">{t(lang, "profile_lang")}</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
          <div>
            <label htmlFor="settings-full-name" className="block text-xs font-semibold mb-1">Full Name</label>
            <input id="settings-full-name" type="text" value={fullName} onChange={(e) => setFullName(e.target.value)} className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2" />
          </div>
          <div>
            <label htmlFor="settings-state" className="block text-xs font-semibold mb-1">State / UT</label>
            <input id="settings-state" type="text" value={stateName} onChange={(e) => setStateName(e.target.value)} className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2" />
          </div>
          <div>
            <label htmlFor="settings-age" className="block text-xs font-semibold mb-1">Age</label>
            <input id="settings-age" type="number" value={age} onChange={(e) => setAge(e.target.value)} className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2" />
          </div>
          <div>
            <label htmlFor="settings-language" className="block text-xs font-semibold mb-1">Language (23 scheduled locales, RTL supported)</label>
            <select
              id="settings-language"
              aria-label="Language"
              value={lang}
              onChange={(e) => changeLanguage(e.target.value as LangCode)}
              className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 px-3 py-2"
            >
              {SUPPORTED_LANG_CODES.map((code) => (
                <option key={code} value={code}>{LANGUAGE_LABELS[code]}</option>
              ))}
            </select>
            <p className="mt-1 text-[11px] text-[var(--text-muted)]" data-testid="language-direction">
              Direction: {getTextDirection(lang).toUpperCase()} · {SUPPORTED_LANG_CODES.length} locales available
            </p>
          </div>
          <div>
            <label htmlFor="settings-theme" className="block text-xs font-semibold mb-1">Theme</label>
            <select id="settings-theme" aria-label="Theme" value={theme} onChange={(e) => setTheme(e.target.value as "light" | "dark")} className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 px-3 py-2">
              <option value="light">Light Theme</option>
              <option value="dark">Dark Theme</option>
            </select>
          </div>
        </div>
        <button type="submit" className="px-4 py-2 rounded-lg bg-navy-900 text-white text-sm font-semibold inline-flex items-center gap-1.5">
          <Save className="h-4 w-4" /> {t(lang, "save_changes")}
        </button>
      </form>

      <section id="ai-memory" className="card-surface rounded-xl p-5 space-y-4" aria-label="AI Memory & Personalization">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h2 className="font-bold inline-flex items-center gap-2">
              <Brain className="h-5 w-5 text-teal-600" /> AI Memory &amp; Personalization
            </h2>
            <p className="text-xs text-slate-500 mt-1">
              You control what the Copilot remembers. Enabled memories are shared only with your own chats; content is sanitized for prompt-injection text and ID-like numbers.
            </p>
          </div>
          <span className="text-xs text-[var(--text-muted)]">{memories.length}/{maxMemories} saved</span>
        </div>

        {memoryErr && <p role="alert" className="text-xs text-rose-600">{memoryErr}</p>}
        {memoryMsg && <p role="status" className="text-xs text-emerald-700 dark:text-emerald-300">{memoryMsg}</p>}

        <form onSubmit={addMemory} className="grid grid-cols-1 md:grid-cols-[minmax(0,0.7fr)_minmax(0,1fr)_minmax(0,0.6fr)_auto] gap-2 items-end">
          <div>
            <label htmlFor="memory-key" className="block text-[11px] font-semibold">Memory key</label>
            <input id="memory-key" aria-label="Memory key" value={memoryKey} onChange={(e) => setMemoryKey(e.target.value)} maxLength={80} placeholder="reply_style" className="w-full rounded-lg border border-[var(--border-subtle)] bg-transparent px-2.5 py-1.5 text-sm" />
          </div>
          <div>
            <label htmlFor="memory-content" className="block text-[11px] font-semibold">Memory content</label>
            <input id="memory-content" aria-label="Memory content" value={memoryContent} onChange={(e) => setMemoryContent(e.target.value)} maxLength={1000} placeholder="Prefer short answers with scheme names" className="w-full rounded-lg border border-[var(--border-subtle)] bg-transparent px-2.5 py-1.5 text-sm" />
          </div>
          <div>
            <label htmlFor="memory-category" className="block text-[11px] font-semibold">Category</label>
            <select id="memory-category" aria-label="Memory category" value={memoryCategory} onChange={(e) => setMemoryCategory(e.target.value)} className="w-full rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-2 py-1.5 text-sm">
              {MEMORY_CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
          </div>
          <button type="submit" disabled={memoryBusy} className="rounded-lg bg-teal-700 hover:bg-teal-800 text-white px-3 py-1.5 text-xs font-semibold inline-flex items-center gap-1 disabled:opacity-50">
            <Plus className="h-3.5 w-3.5" /> Add memory
          </button>
        </form>

        {memories.length === 0 ? (
          <p className="text-xs text-[var(--text-muted)]">No AI memories saved yet. Add a preference or instruction you want the Copilot to remember.</p>
        ) : (
          <ul className="space-y-2">
            {memories.map((mem) => (
              <li key={mem.id} className="rounded-lg border border-[var(--border-subtle)] p-3 text-sm space-y-2">
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="font-mono text-xs font-bold">{mem.key}</span>
                      <span className="rounded-full border border-[var(--border-subtle)] px-2 py-0.5 text-[10px] uppercase">{mem.category}</span>
                      <span className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ${mem.is_enabled ? "bg-emerald-100 text-emerald-800 dark:bg-emerald-950/50 dark:text-emerald-200" : "bg-slate-100 text-slate-600 dark:bg-navy-900 dark:text-slate-300"}`}>
                        {mem.is_enabled ? "Enabled" : "Disabled"}
                      </span>
                    </div>
                    {editingId === mem.id ? (
                      <div className="mt-2 flex flex-wrap gap-2">
                        <input aria-label={`Edit content for ${mem.key}`} value={editingContent} onChange={(e) => setEditingContent(e.target.value)} maxLength={1000} className="min-w-0 flex-1 rounded-lg border border-[var(--border-subtle)] bg-transparent px-2.5 py-1.5 text-sm" />
                        <button type="button" onClick={() => saveMemoryEdit(mem.id)} className="rounded bg-teal-700 text-white px-2.5 py-1 text-xs font-semibold">Save memory</button>
                        <button type="button" onClick={() => setEditingId(null)} className="rounded border px-2.5 py-1 text-xs font-semibold inline-flex items-center gap-1"><X className="h-3 w-3" /> Cancel</button>
                      </div>
                    ) : (
                      <p className="mt-1 text-xs text-[var(--text-secondary)] break-words">{mem.content}</p>
                    )}
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    <label className="inline-flex items-center gap-1 text-[11px] cursor-pointer">
                      <input
                        type="checkbox"
                        aria-label={`Enable memory ${mem.key}`}
                        checked={mem.is_enabled}
                        onChange={() => toggleMemory(mem)}
                      />
                      Use in chat
                    </label>
                    <button type="button" aria-label={`Edit memory ${mem.key}`} onClick={() => startEditMemory(mem)} className="text-teal-700 dark:text-teal-300" title="Edit memory">
                      <Pencil className="h-3.5 w-3.5" />
                    </button>
                    <button type="button" aria-label={`Delete memory ${mem.key}`} onClick={() => deleteMemory(mem.id)} className="text-rose-700 dark:text-rose-300" title="Delete memory">
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                </div>
              </li>
            ))}
          </ul>
        )}

        <div className="flex flex-wrap gap-2 border-t border-[var(--border-subtle)] pt-3">
          <button type="button" onClick={exportMemories} className="rounded-lg border border-teal-600 text-teal-800 dark:text-teal-200 px-3 py-1.5 text-xs font-semibold inline-flex items-center gap-1">
            <Download className="h-3.5 w-3.5" /> Export AI memory
          </button>
          <button type="button" onClick={clearMemories} disabled={memoryBusy || memories.length === 0} className="rounded-lg border border-rose-300 text-rose-700 dark:text-rose-300 px-3 py-1.5 text-xs font-semibold inline-flex items-center gap-1 disabled:opacity-50">
            <Trash2 className="h-3.5 w-3.5" /> Clear all AI memory
          </button>
        </div>
      </section>

      <section id="accessibility" className="card-surface rounded-xl p-5 space-y-3">
        <h2 className="font-bold inline-flex items-center gap-2">
          <Accessibility className="h-5 w-5 text-teal-600" /> Accessibility Center
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
          <label className="flex items-center gap-2 rounded-lg border p-3 cursor-pointer">
            <input type="checkbox" checked={a11y.largeText} onChange={(e) => setA11y({ largeText: e.target.checked })} />
            <span>Larger Text Size (115%)</span>
          </label>
          <label className="flex items-center gap-2 rounded-lg border p-3 cursor-pointer">
            <input type="checkbox" checked={a11y.highContrast} onChange={(e) => setA11y({ highContrast: e.target.checked })} />
            <span>High Contrast Surfaces</span>
          </label>
          <label className="flex items-center gap-2 rounded-lg border p-3 cursor-pointer">
            <input type="checkbox" checked={a11y.reducedMotion} onChange={(e) => setA11y({ reducedMotion: e.target.checked })} />
            <span>Reduced Motion</span>
          </label>
          <label className="flex items-center gap-2 rounded-lg border p-3 cursor-pointer">
            <input type="checkbox" checked={a11y.simplifiedMode} onChange={(e) => setA11y({ simplifiedMode: e.target.checked })} />
            <span>Simplified Citizen Mode</span>
          </label>
        </div>
      </section>

      <form onSubmit={submitFeedback} className="card-surface rounded-xl p-5 space-y-3">
        <h2 className="font-bold inline-flex items-center gap-2">
          <MessageSquarePlus className="h-5 w-5 text-navy-900 dark:text-teal-400" /> User Feedback Center
        </h2>
        <div className="grid grid-cols-1 gap-3 text-sm">
          <select value={fbCategory} onChange={(e) => setFbCategory(e.target.value)} className="rounded-lg border px-3 py-2 bg-white dark:bg-navy-950">
            <option value="scheme_info">Incorrect or Outdated Scheme Info</option>
            <option value="broken_source">Broken Official Source Link</option>
            <option value="translation_issue">Translation Issue</option>
            <option value="ai_response">AI Response Issue</option>
          </select>
          <textarea required rows={3} value={fbDesc} onChange={(e) => setFbDesc(e.target.value)} placeholder="Describe the issue clearly without sharing personal IDs..." className="rounded-lg border p-3 bg-transparent" />
          <div>
            <button type="submit" className="px-4 py-2 rounded-lg bg-teal-600 text-white text-xs font-semibold">Submit Feedback</button>
          </div>
        </div>
      </form>

      <div className="card-surface rounded-xl p-5 space-y-3">
        <h2 className="font-bold">{t(lang, "privacy_data")}</h2>
        <p className="text-xs text-slate-500">
          JanSeva AI never requires Aadhaar or PAN numbers. You can delete your conversation history and AI memories at any time.
        </p>
        <button onClick={clearChats} className="px-4 py-2 rounded-lg border border-rose-300 text-rose-600 text-xs font-semibold inline-flex items-center gap-1.5">
          <Trash2 className="h-4 w-4" /> Delete All Chat History
        </button>
      </div>
    </div>
  );
}
