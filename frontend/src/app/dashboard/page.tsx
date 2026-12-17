"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  AlertTriangle,
  Bell,
  Bookmark,
  CalendarDays,
  CheckCircle2,
  ClipboardCheck,
  Clock,
  FolderCheck,
  GripVertical,
  Link2,
  ListChecks,
  MessageSquareText,
  Plus,
  Search,
  Trash2,
  UserRound,
} from "lucide-react";
import { t } from "@/lib/i18n";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { VerificationBadge } from "@/components/StatusBadges";

const DEFAULT_WIDGETS = [
  "metrics",
  "quick_actions",
  "activity",
  "workspace_customizer",
  "saved_schemes",
  "recommended_schemes",
  "recent_assessments",
  "notifications",
  "favorites",
  "reminders",
];

const WIDGET_LABELS: Record<string, string> = {
  metrics: "Summary metrics",
  quick_actions: "Quick actions",
  activity: "Reminders & tasks",
  workspace_customizer: "Dashboard customization",
  saved_schemes: "Saved schemes",
  recommended_schemes: "Recommended schemes",
  recent_assessments: "Recent assessments",
  notifications: "Notifications",
  favorites: "Quick links",
  reminders: "Reminders",
};

function reorderList(list: string[], from: string, to: string): string[] {
  if (from === to) return list;
  const next = [...list];
  const fromIdx = next.indexOf(from);
  const toIdx = next.indexOf(to);
  if (fromIdx < 0 || toIdx < 0) return list;
  next.splice(fromIdx, 1);
  next.splice(toIdx, 0, from);
  return next;
}

export default function DashboardPage() {
  const router = useRouter();
  const { user, loading, lang } = useApp();
  const [data, setData] = useState<any>(null);
  const [err, setErr] = useState<string | null>(null);

  const [schedule, setSchedule] = useState<{ title: string; event_date: string }[] | null>(null);
  const [tasks, setTasks] = useState<{ title: string; status: string; item_type: string }[] | null>(null);
  const [v6, setV6] = useState<any>(null);
  const [customMsg, setCustomMsg] = useState<string | null>(null);
  const [profileName, setProfileName] = useState("");
  const [profilePreset, setProfilePreset] = useState("citizen");
  const [favLabel, setFavLabel] = useState("");
  const [favHref, setFavHref] = useState("/schemes");
  const [remTitle, setRemTitle] = useState("");
  const [remDate, setRemDate] = useState(() => new Date().toLocaleDateString("sv-SE"));
  const [draggedWidget, setDraggedWidget] = useState<string | null>(null);
  const [savingOrder, setSavingOrder] = useState(false);

  const loadV6 = useCallback(async () => {
    try {
      const res = await apiFetch("/api/v6/dashboard");
      setV6(res);
      return res;
    } catch {
      return null;
    }
  }, []);

  useEffect(() => {
    if (!user) return;
    const ac = new AbortController();
    apiFetch("/api/calendar", { signal: ac.signal }).then(setSchedule).catch(() => {});
    apiFetch("/api/v4/erp/tasks-notes", { signal: ac.signal }).then(setTasks).catch(() => {});
    loadV6();
    return () => ac.abort();
  }, [user, loadV6]);

  const load = async () => {
    try {
      const res = await apiFetch("/api/dashboard");
      setData(res);
    } catch (e: any) {
      setErr(e?.message || "Failed to load dashboard");
    }
  };

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
      return;
    }
    if (user) load();
  }, [user, loading, router]);

  const activeWidgets: string[] = v6?.active_profile?.layout_json?.widget_order ?? DEFAULT_WIDGETS;
  const layoutDensity: string = v6?.active_profile?.layout_json?.density ?? "comfortable";

  const persistWidgetOrder = async (next: string[], message?: string) => {
    if (!v6?.active_profile) return;
    const layout = { widget_order: next, density: layoutDensity };
    setSavingOrder(true);
    setV6((prev: any) =>
      prev
        ? {
            ...prev,
            active_profile: { ...prev.active_profile, layout_json: layout },
            profiles: (prev.profiles || []).map((p: any) =>
              p.id === prev.active_profile.id ? { ...p, layout_json: layout } : p
            ),
          }
        : prev
    );
    try {
      await apiFetch(`/api/v6/dashboard/profiles/${v6.active_profile.id}`, {
        method: "PUT",
        body: JSON.stringify({ layout_json: layout }),
      });
      await loadV6();
      if (message) setCustomMsg(message);
    } catch (err: any) {
      setCustomMsg(err?.message || "Could not update dashboard layout");
      await loadV6();
    } finally {
      setSavingOrder(false);
    }
  };

  const markRead = async (id: number) => {
    await apiFetch(`/api/notifications/${id}/read`, { method: "POST" });
    load();
    loadV6();
  };

  const createProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    const name = profileName.trim();
    if (!name) return;
    try {
      await apiFetch("/api/v6/dashboard/profiles", {
        method: "POST",
        body: JSON.stringify({ name, role_preset: profilePreset, activate: true }),
      });
      setProfileName("");
      await loadV6();
      setCustomMsg(`Dashboard profile "${name}" created and activated.`);
    } catch (err: any) {
      setCustomMsg(err?.message || "Could not create profile");
    }
  };

  const activateProfile = async (id: number) => {
    try {
      await apiFetch(`/api/v6/dashboard/profiles/${id}/activate`, { method: "POST" });
      await loadV6();
      setCustomMsg("Dashboard profile switched.");
    } catch (err: any) {
      setCustomMsg(err?.message || "Could not switch profile");
    }
  };

  const toggleWidget = async (widget: string) => {
    const next = activeWidgets.includes(widget)
      ? activeWidgets.filter((w: string) => w !== widget)
      : [...activeWidgets, widget];
    await persistWidgetOrder(next, "Dashboard widget visibility updated.");
  };

  const moveWidget = async (widget: string, delta: number) => {
    const idx = activeWidgets.indexOf(widget);
    const target = idx + delta;
    if (idx < 0 || target < 0 || target >= activeWidgets.length) return;
    const next = [...activeWidgets];
    const [item] = next.splice(idx, 1);
    next.splice(target, 0, item);
    await persistWidgetOrder(next, "Dashboard widget order saved.");
  };

  const addFavorite = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!favLabel.trim() || !favHref.trim()) return;
    try {
      await apiFetch("/api/v6/dashboard/favorites", {
        method: "POST",
        body: JSON.stringify({ label: favLabel.trim(), href: favHref.trim(), category: "CITIZEN" }),
      });
      setFavLabel("");
      await loadV6();
      setCustomMsg("Favorite saved.");
    } catch (err: any) {
      setCustomMsg(err?.message || "Could not save favorite");
    }
  };

  const removeFavorite = async (id: number) => {
    try {
      await apiFetch(`/api/v6/dashboard/favorites/${id}`, { method: "DELETE" });
      await loadV6();
    } catch (err: any) {
      setCustomMsg(err?.message || "Could not remove favorite");
    }
  };

  const addReminder = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!remTitle.trim() || !remDate) return;
    try {
      await apiFetch("/api/v6/reminders", {
        method: "POST",
        body: JSON.stringify({ title: remTitle.trim(), due_date: remDate, channel: "IN_APP" }),
      });
      setRemTitle("");
      await loadV6();
      setCustomMsg("Reminder saved.");
    } catch (err: any) {
      setCustomMsg(err?.message || "Could not save reminder");
    }
  };

  const completeReminder = async (id: number) => {
    try {
      await apiFetch(`/api/v6/reminders/${id}/complete`, { method: "POST" });
      await loadV6();
    } catch (err: any) {
      setCustomMsg(err?.message || "Could not complete reminder");
    }
  };

  const deleteReminder = async (id: number) => {
    try {
      await apiFetch(`/api/v6/reminders/${id}`, { method: "DELETE" });
      await loadV6();
    } catch (err: any) {
      setCustomMsg(err?.message || "Could not delete reminder");
    }
  };

  if (loading || (!data && !err)) {
    return <div className="py-12 text-center text-sm text-slate-500">Loading your Citizen Dashboard...</div>;
  }

  if (err) {
    return <div className="card-surface rounded-xl p-6 text-rose-600">{err}</div>;
  }

  const today = new Date().toLocaleDateString("sv-SE");
  const activity = [
    {
      label: t(lang, "reminders"),
      url: "/calendar",
      items: schedule?.filter((e) => e.event_date >= today).sort((a, b) => a.event_date.localeCompare(b.event_date)).map((e) => e.event_date + " · " + e.title),
    },
    {
      label: t(lang, "tasks"),
      url: "/erp",
      items: tasks?.filter((e) => e.status !== "DONE" && e.item_type === "TASK").map((e) => e.title),
    },
  ];
  const m = data.metrics;
  const showWidget = (id: string) => activeWidgets.includes(id);

  const favoritesPanel = (
    <div className="space-y-2 min-w-0" data-widget-id="favorites">
      <h3 className="text-sm font-bold inline-flex items-center gap-1.5"><Link2 className="h-4 w-4 text-teal-600" /> Quick links</h3>
      <form onSubmit={addFavorite} className="flex flex-wrap gap-2 items-end">
        <div className="min-w-0 flex-1">
          <label htmlFor="favorite-label" className="block text-[11px] font-semibold">Favorite label</label>
          <input id="favorite-label" value={favLabel} onChange={(e) => setFavLabel(e.target.value)} maxLength={120} placeholder="My schemes" className="w-full rounded-lg border border-[var(--border-subtle)] bg-transparent px-2.5 py-1.5 text-sm" />
        </div>
        <div className="min-w-0 w-36">
          <label htmlFor="favorite-path" className="block text-[11px] font-semibold">Favorite path</label>
          <input id="favorite-path" value={favHref} onChange={(e) => setFavHref(e.target.value)} maxLength={300} placeholder="/schemes" className="w-full rounded-lg border border-[var(--border-subtle)] bg-transparent px-2.5 py-1.5 text-sm" />
        </div>
        <button type="submit" className="rounded-lg border border-teal-600 text-teal-800 dark:text-teal-200 px-3 py-1.5 text-xs font-semibold">Add favorite</button>
      </form>
      {(v6?.favorites?.length ?? 0) === 0 ? <p className="text-xs text-[var(--text-muted)]">No quick links yet.</p> : (
        <ul className="space-y-1.5">
          {(v6?.favorites || []).map((f: any) => (
            <li key={f.id} className="flex items-center justify-between gap-2 rounded-lg border border-[var(--border-subtle)] px-2.5 py-1.5 text-sm">
              <Link href={f.href} className="font-medium text-teal-800 dark:text-teal-200 hover:underline truncate">{f.label}</Link>
              <button type="button" aria-label={`Remove favorite ${f.label}`} onClick={() => removeFavorite(f.id)} className="text-rose-700 dark:text-rose-300 shrink-0"><Trash2 className="h-3.5 w-3.5" /></button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );

  const remindersPanel = (
    <div className="space-y-2 min-w-0" data-widget-id="reminders">
      <h3 className="text-sm font-bold inline-flex items-center gap-1.5"><Clock className="h-4 w-4 text-teal-600" /> Reminders</h3>
      <form onSubmit={addReminder} className="flex flex-wrap gap-2 items-end">
        <div className="min-w-0 flex-1">
          <label htmlFor="reminder-title" className="block text-[11px] font-semibold">Reminder title</label>
          <input id="reminder-title" value={remTitle} onChange={(e) => setRemTitle(e.target.value)} maxLength={200} placeholder="Submit documents" className="w-full rounded-lg border border-[var(--border-subtle)] bg-transparent px-2.5 py-1.5 text-sm" />
        </div>
        <div>
          <label htmlFor="reminder-date" className="block text-[11px] font-semibold">Reminder due date</label>
          <input id="reminder-date" type="date" value={remDate} onChange={(e) => setRemDate(e.target.value)} className="rounded-lg border border-[var(--border-subtle)] bg-transparent px-2.5 py-1.5 text-sm" />
        </div>
        <button type="submit" className="rounded-lg border border-teal-600 text-teal-800 dark:text-teal-200 px-3 py-1.5 text-xs font-semibold">Add reminder</button>
      </form>
      {(v6?.reminders?.length ?? 0) === 0 ? <p className="text-xs text-[var(--text-muted)]">No reminders yet.</p> : (
        <ul className="space-y-1.5">
          {(v6?.reminders || []).map((r: any) => (
            <li key={r.id} className={`flex items-center justify-between gap-2 rounded-lg border px-2.5 py-1.5 text-sm ${r.status === "DONE" ? "opacity-65 border-[var(--border-subtle)]" : r.is_overdue ? "border-rose-300 dark:border-rose-800" : "border-[var(--border-subtle)]"}`}>
              <span className="min-w-0">
                <span className={`block font-medium truncate ${r.status === "DONE" ? "line-through" : ""}`}>{r.title}</span>
                <span className="text-[11px] text-[var(--text-muted)] inline-flex items-center gap-1"><CalendarDays className="h-3 w-3" /> {r.due_date} · {r.status === "DONE" ? "Completed" : r.is_overdue ? "Overdue" : "Open"}</span>
              </span>
              <span className="flex items-center gap-2 shrink-0">
                {r.status === "OPEN" && <button type="button" aria-label={`Complete reminder ${r.title}`} onClick={() => completeReminder(r.id)} className="text-xs font-semibold text-emerald-700 dark:text-emerald-300">Done</button>}
                <button type="button" aria-label={`Delete reminder ${r.title}`} onClick={() => deleteReminder(r.id)} className="text-rose-700 dark:text-rose-300"><Trash2 className="h-3.5 w-3.5" /></button>
              </span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );

  const renderWidget = (id: string) => {
    if (id === "metrics") {
      return (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4" data-widget-id="metrics">
          <div className="card-surface rounded-xl p-4">
            <div className="flex items-center justify-between text-slate-500 text-xs font-medium"><span>Saved Schemes</span><Bookmark className="h-4 w-4 text-teal-600" /></div>
            <p className="text-2xl font-bold mt-2">{m.saved_schemes_count}</p>
          </div>
          <div className="card-surface rounded-xl p-4">
            <div className="flex items-center justify-between text-slate-500 text-xs font-medium"><span>Eligibility Assessments</span><ClipboardCheck className="h-4 w-4 text-navy-700 dark:text-teal-400" /></div>
            <p className="text-2xl font-bold mt-2">{m.assessments_count}</p>
          </div>
          <div className="card-surface rounded-xl p-4">
            <div className="flex items-center justify-between text-slate-500 text-xs font-medium"><span>Checklist Readiness</span><FolderCheck className="h-4 w-4 text-emerald-600" /></div>
            <p className="text-2xl font-bold mt-2">{m.checklist_items_completed}/{m.checklist_items_total}</p>
          </div>
          <div className="card-surface rounded-xl p-4">
            <div className="flex items-center justify-between text-slate-500 text-xs font-medium"><span>Tracked Applications</span><ListChecks className="h-4 w-4 text-saffron-500" /></div>
            <p className="text-2xl font-bold mt-2">{m.tracked_applications_count}</p>
          </div>
        </div>
      );
    }
    if (id === "quick_actions") {
      return (
        <div className="card-surface rounded-xl p-4 flex flex-wrap gap-2" data-widget-id="quick_actions">
          <Link href="/schemes" className="px-3 py-1.5 rounded-lg bg-slate-100 dark:bg-navy-900 text-xs font-semibold inline-flex items-center gap-1.5 hover:bg-slate-200"><Search className="h-3.5 w-3.5" /> Explore Schemes</Link>
          <Link href="/documents" className="px-3 py-1.5 rounded-lg bg-slate-100 dark:bg-navy-900 text-xs font-semibold inline-flex items-center gap-1.5 hover:bg-slate-200"><FolderCheck className="h-3.5 w-3.5" /> View Document Checklists</Link>
          <Link href="/applications" className="px-3 py-1.5 rounded-lg bg-slate-100 dark:bg-navy-900 text-xs font-semibold inline-flex items-center gap-1.5 hover:bg-slate-200"><ListChecks className="h-3.5 w-3.5" /> Track an Application</Link>
          <Link href="/loans" className="px-3 py-1.5 rounded-lg bg-slate-100 dark:bg-navy-900 text-xs font-semibold inline-flex items-center gap-1.5 hover:bg-slate-200">Loan &amp; Subsidy Center</Link>
        </div>
      );
    }
    if (id === "activity") {
      return (
        <div className="grid sm:grid-cols-2 gap-4" data-widget-id="activity">
          {activity.map((a) => (
            <Link href={a.url} key={a.url} className="card-surface p-4 space-y-2 hover:border-teal-600">
              <h2 className="font-semibold">{a.label}</h2>
              {a.items?.length ? a.items.slice(0, 3).map((v, i) => <p key={i} className="text-sm break-words">{v}</p>) : <p className="text-sm text-[var(--text-muted)]">{a.items ? t(lang, "none_due") : "Open to view"}</p>}
            </Link>
          ))}
        </div>
      );
    }
    if (id === "workspace_customizer") {
      return (
        <section className="card-surface rounded-xl p-5 space-y-4" aria-label="Dashboard customization" data-widget-id="workspace_customizer">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="font-bold inline-flex items-center gap-1.5"><UserRound className="h-4 w-4 text-teal-600" /> Workspace profiles &amp; layout</h2>
            <div className="flex items-center gap-2 flex-wrap">
              <button
                type="button"
                onClick={() => {
                  const next = layoutDensity === "compact" ? "comfortable" : "compact";
                  if (!v6?.active_profile) return;
                  const layout = { widget_order: activeWidgets, density: next };
                  setV6((prev: any) => prev ? { ...prev, active_profile: { ...prev.active_profile, layout_json: layout } } : prev);
                  apiFetch(`/api/v6/dashboard/profiles/${v6.active_profile.id}`, {
                    method: "PUT",
                    body: JSON.stringify({ layout_json: layout }),
                  }).catch(() => {});
                }}
                className="px-2.5 py-1 rounded-lg border border-[var(--border-subtle)] text-[11px] font-semibold hover:bg-[var(--bg-surface-muted)]"
                data-testid="toggle-density"
              >
                Density: {layoutDensity}
              </button>
              {v6?.summary && <span className="text-xs text-[var(--text-muted)]">{v6.summary.profiles_count} profile(s) · {v6.summary.open_reminders_count} open reminder(s) · {v6.summary.smart_alerts_count ?? 0} smart alert(s)</span>}
            </div>
          </div>

          <div className="grid gap-4 lg:grid-cols-2">
            <div className="space-y-2">
              <label htmlFor="active-dashboard-profile" className="block text-xs font-semibold">Active dashboard profile</label>
              <select
                id="active-dashboard-profile"
                aria-label="Active dashboard profile"
                value={v6?.active_profile?.id ?? ""}
                onChange={(e) => activateProfile(Number(e.target.value))}
                className="w-full rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-3 py-2 text-sm"
              >
                {(v6?.profiles || []).map((p: any) => (
                  <option key={p.id} value={p.id}>{p.name} ({p.role_preset})</option>
                ))}
              </select>
              <form onSubmit={createProfile} className="grid grid-cols-1 sm:grid-cols-[minmax(0,1fr)_auto_auto] gap-2 items-end">
                <div>
                  <label htmlFor="profile-name" className="block text-[11px] font-semibold">Profile name</label>
                  <input id="profile-name" value={profileName} onChange={(e) => setProfileName(e.target.value)} maxLength={80} placeholder="e.g. Student planner" className="w-full rounded-lg border border-[var(--border-subtle)] bg-transparent px-2.5 py-1.5 text-sm" />
                </div>
                <div>
                  <label htmlFor="profile-preset" className="block text-[11px] font-semibold">Role preset</label>
                  <select id="profile-preset" aria-label="Role preset" value={profilePreset} onChange={(e) => setProfilePreset(e.target.value)} className="rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-2 py-1.5 text-sm">
                    {["citizen", "student", "farmer", "business", "senior"].map((r) => <option key={r} value={r}>{r}</option>)}
                  </select>
                </div>
                <button type="submit" className="rounded-lg bg-teal-700 hover:bg-teal-800 text-white px-3 py-1.5 text-xs font-semibold inline-flex items-center gap-1"><Plus className="h-3.5 w-3.5" /> Create profile</button>
              </form>
            </div>

            <fieldset className="space-y-2 min-w-0">
              <legend className="text-xs font-semibold">Visible dashboard widgets</legend>
              <div className="flex flex-wrap gap-2">
                {Object.entries(WIDGET_LABELS).map(([id, label]) => (
                  <label key={id} className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs cursor-pointer ${showWidget(id) ? "border-teal-500 bg-teal-50 dark:bg-teal-950/30" : "border-[var(--border-subtle)]"}`}>
                    <input type="checkbox" checked={showWidget(id)} onChange={() => toggleWidget(id)} aria-label={`Show ${id}`} />
                    <span>{label}</span>
                  </label>
                ))}
              </div>
              <p className="text-[11px] text-[var(--text-muted)]">Changes save to your active profile.</p>
            </fieldset>
          </div>

          <div className="border-t border-[var(--border-subtle)] pt-4 space-y-2">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h3 className="text-xs font-semibold inline-flex items-center gap-1.5"><GripVertical className="h-3.5 w-3.5 text-teal-600" /> Widget order (drag to reorder)</h3>
              <span className="text-[11px] text-[var(--text-muted)]">{savingOrder ? "Saving order..." : "Drag cards or use the move buttons. Order persists in your profile."}</span>
            </div>
            <ol className="grid grid-cols-1 sm:grid-cols-2 gap-2" data-testid="widget-order-list">
              {activeWidgets.map((widget, idx) => (
                <li
                  key={widget}
                  draggable
                  data-widget-order-item={widget}
                  onDragStart={(e) => {
                    setDraggedWidget(widget);
                    e.dataTransfer?.setData("text/plain", widget);
                    if (e.dataTransfer) e.dataTransfer.effectAllowed = "move";
                  }}
                  onDragEnd={() => setDraggedWidget(null)}
                  onDragOver={(e) => e.preventDefault()}
                  onDrop={(e) => {
                    e.preventDefault();
                    const from = e.dataTransfer?.getData("text/plain") || draggedWidget;
                    if (from && from !== widget) {
                      const next = reorderList(activeWidgets, from, widget);
                      setDraggedWidget(null);
                      persistWidgetOrder(next, "Dashboard widget order saved.");
                    }
                  }}
                  className={`flex items-center justify-between gap-2 rounded-lg border px-2.5 py-1.5 text-xs cursor-grab active:cursor-grabbing bg-[var(--bg-surface)] ${draggedWidget === widget ? "border-teal-500 opacity-70" : "border-[var(--border-subtle)]"}`}
                >
                  <span className="inline-flex items-center gap-1.5 min-w-0"><GripVertical className="h-3.5 w-3.5 shrink-0 text-[var(--text-muted)]" /><span className="truncate">{idx + 1}. {WIDGET_LABELS[widget] || widget}</span></span>
                  <span className="flex items-center gap-1 shrink-0">
                    <button type="button" aria-label={`Move ${widget} up`} disabled={idx === 0} onClick={() => moveWidget(widget, -1)} className="rounded border px-1.5 py-0.5 disabled:opacity-30">↑</button>
                    <button type="button" aria-label={`Move ${widget} down`} disabled={idx === activeWidgets.length - 1} onClick={() => moveWidget(widget, 1)} className="rounded border px-1.5 py-0.5 disabled:opacity-30">↓</button>
                  </span>
                </li>
              ))}
            </ol>
          </div>

          {(showWidget("favorites") || showWidget("reminders")) && (
            <div className="grid gap-4 lg:grid-cols-2 border-t border-[var(--border-subtle)] pt-4">
              {showWidget("favorites") && favoritesPanel}
              {showWidget("reminders") && remindersPanel}
            </div>
          )}
        </section>
      );
    }
    if (id === "favorites") {
      if (showWidget("workspace_customizer")) return null;
      return <section className="card-surface rounded-xl p-5" data-widget-id="favorites">{favoritesPanel}</section>;
    }
    if (id === "reminders") {
      if (showWidget("workspace_customizer")) return null;
      return <section className="card-surface rounded-xl p-5" data-widget-id="reminders">{remindersPanel}</section>;
    }
    if (id === "saved_schemes") {
      return (
        <section className="card-surface rounded-xl p-5 space-y-3" data-widget-id="saved_schemes">
          <div className="flex items-center justify-between">
            <h2 className="font-bold">{t(lang, "saved_items")}</h2>
            <Link href="/schemes" className="text-xs text-teal-600 font-semibold hover:underline">Browse all</Link>
          </div>
          {data.saved_schemes.length === 0 ? <p className="text-sm text-slate-500">No schemes saved yet. Explore schemes to bookmark them.</p> : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
              {data.saved_schemes.map((s: any) => (
                <Link key={s.id} href={`/schemes/${s.slug}`} className="block rounded-lg border border-slate-200 dark:border-slate-800 p-3 hover:border-teal-500">
                  <div className="flex items-center justify-between gap-2"><span className="font-semibold text-sm">{s.short_name}</span><VerificationBadge status={s.verification_status} /></div>
                  {s.notes && <p className="text-xs text-slate-500 mt-1">{s.notes}</p>}
                </Link>
              ))}
            </div>
          )}
        </section>
      );
    }
    if (id === "recommended_schemes") {
      return (
        <section className="card-surface rounded-xl p-5 space-y-3" data-widget-id="recommended_schemes">
          <h2 className="font-bold">Recommended schemes</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
            {data.recommended_schemes.map((s: any) => (
              <Link key={s.id} href={`/schemes/${s.slug}`} className="block rounded-lg border border-slate-200 dark:border-slate-800 p-3 hover:border-teal-500">
                <div className="flex items-center justify-between gap-2"><span className="font-semibold text-sm">{s.short_name}</span><VerificationBadge status={s.verification_status} /></div>
                <p className="text-xs text-slate-600 dark:text-slate-400 mt-1 line-clamp-2">{s.short_description}</p>
              </Link>
            ))}
          </div>
        </section>
      );
    }
    if (id === "recent_assessments") {
      return (
        <section className="card-surface rounded-xl p-5 space-y-3" data-widget-id="recent_assessments">
          <div className="flex items-center justify-between">
            <h2 className="font-bold">Recent Eligibility Assessments</h2>
            <Link href="/eligibility" className="text-xs text-teal-600 font-semibold hover:underline">New assessment</Link>
          </div>
          {data.recent_assessments.length === 0 ? <p className="text-sm text-slate-500">No assessments saved yet.</p> : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
              {data.recent_assessments.map((a: any) => (
                <div key={a.id} className="rounded-lg border border-slate-200 dark:border-slate-800 p-3 text-sm">
                  <p className="font-semibold">{a.title}</p>
                  <p className="text-xs text-slate-500 mt-1">Likely Eligible: {a.likely_eligible_count} · Potentially Eligible: {a.potentially_eligible_count}</p>
                </div>
              ))}
            </div>
          )}
        </section>
      );
    }
    if (id === "notifications") {
      return (
        <section className="card-surface rounded-xl p-5 space-y-3" data-widget-id="notifications">
          <div className="flex items-center justify-between">
            <h2 className="font-bold inline-flex items-center gap-1.5"><Bell className="h-4 w-4 text-saffron-500" /> Notifications ({m.unread_notifications_count} unread)</h2>
          </div>
          {data.notifications.length === 0 ? <p className="text-sm text-slate-500">No notifications.</p> : (
            <div className="space-y-2">
              {data.notifications.map((n: any) => (
                <div key={n.id} className={`rounded-lg border p-3 text-xs ${n.is_read ? "border-slate-200 dark:border-slate-800 opacity-75" : "border-teal-300 bg-teal-50/40 dark:bg-teal-950/20"}`}>
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <p className="font-semibold text-sm">{n.title}</p>
                      <p className="text-slate-600 dark:text-slate-400 mt-0.5">{n.message}</p>
                    </div>
                    {!n.is_read && (
                      <button onClick={() => markRead(n.id)} className="text-teal-600 font-semibold inline-flex items-center gap-1 shrink-0"><CheckCircle2 className="h-3.5 w-3.5" /> Read</button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      );
    }
    return null;
  };

  const alerts: any[] = v6?.alerts || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold">{t(lang, "welcome_name")}, {user?.full_name}</h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">{t(lang, "personal")}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link href="/eligibility" className="px-4 py-2 rounded-lg bg-teal-600 hover:bg-teal-500 text-white text-sm font-semibold inline-flex items-center gap-1.5"><ClipboardCheck className="h-4 w-4" /> Check Eligibility</Link>
          <Link href="/chat" className="px-4 py-2 rounded-lg bg-navy-900 hover:bg-navy-800 text-white text-sm font-semibold inline-flex items-center gap-1.5"><MessageSquareText className="h-4 w-4" /> Ask JanSeva AI</Link>
        </div>
      </div>

      <button onClick={() => window.dispatchEvent(new KeyboardEvent("keydown", { ctrlKey: true, key: "k" }))} className="card-surface w-full px-4 py-3 flex items-center gap-3 text-sm">
        <Search size={17} />{t(lang, "workspace_search")}<kbd className="ms-auto text-xs">Ctrl K</kbd>
      </button>

      <section className="card-surface rounded-xl p-4 space-y-2" aria-label="Smart alerts" data-testid="smart-alerts">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="font-bold text-sm inline-flex items-center gap-1.5"><AlertTriangle className="h-4 w-4 text-amber-600" /> Smart alerts &amp; document expiry</h2>
          <span className="text-[11px] text-[var(--text-muted)]">{alerts.length} alert(s) in the next 90 days</span>
        </div>
        {alerts.length === 0 ? (
          <p className="text-xs text-[var(--text-muted)]">No reminder, application deadline, document expiry or unread notification alerts right now.</p>
        ) : (
          <ul className="grid grid-cols-1 md:grid-cols-2 gap-2">
            {alerts.slice(0, 8).map((a, idx) => (
              <li key={`${a.kind}-${a.source_id}-${idx}`} className={`rounded-lg border px-3 py-2 text-xs ${a.severity === "critical" ? "border-rose-300 bg-rose-50/60 dark:bg-rose-950/20" : a.severity === "warning" ? "border-amber-300 bg-amber-50/60 dark:bg-amber-950/20" : "border-[var(--border-subtle)]"}`}>
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold break-words">{a.title}</span>
                  <span className="uppercase text-[10px] font-bold shrink-0">{a.severity}</span>
                </div>
                <p className="text-[11px] text-[var(--text-muted)] mt-0.5">{a.message}{a.due_date ? ` · due ${a.due_date}` : ""}</p>
                <Link href={a.href || "/dashboard"} className="text-[11px] font-semibold text-teal-700 dark:text-teal-300 underline">{a.kind === "document_expiry" ? "Review document / OCR" : a.kind === "application_deadline" ? "Open applications" : "Open related page"}</Link>
              </li>
            ))}
          </ul>
        )}
      </section>

      {customMsg && (
        <div role="status" className="rounded-lg border border-teal-200 bg-teal-50 dark:bg-teal-950/30 px-3 py-2 text-xs text-teal-800 dark:text-teal-200">
          {customMsg}
        </div>
      )}

      <div className={layoutDensity === "compact" ? "space-y-3" : "space-y-6"} data-testid="dashboard-widgets" data-density={layoutDensity}>
        {activeWidgets.map((widget) => {
          const content = renderWidget(widget);
          if (!content) return null;
          return <React.Fragment key={widget}>{content}</React.Fragment>;
        })}
      </div>
    </div>
  );
}
