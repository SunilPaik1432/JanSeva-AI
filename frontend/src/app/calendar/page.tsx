"use client";

import React, { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { CalendarDays, Download, Plus, Trash2 } from "lucide-react";
import { apiFetch, getApiBase, getStoredToken } from "@/lib/api";
import { useApp } from "@/context/AppContext";

export default function CalendarPage() {
  const router = useRouter();
  const { user, loading } = useApp();
  const [events, setEvents] = useState<any[]>([]);
  const [title, setTitle] = useState("");
  const [eventDate, setEventDate] = useState("2026-12-30");
  const [deadlineType, setDeadlineType] = useState("USER_CREATED_REMINDER");
  const [desc, setDesc] = useState("");

  const load = useCallback(async () => {
    const res = await apiFetch("/api/calendar");
    setEvents(res);
  }, []);

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
      return;
    }
    if (user) load();
  }, [user, loading, router, load]);

  const addEvent = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch("/api/calendar", {
      method: "POST",
      body: JSON.stringify({ title, event_date: eventDate, deadline_type: deadlineType, description: desc }),
    });
    setTitle("");
    setDesc("");
    load();
  };

  const deleteEvent = async (id: number) => {
    await apiFetch(`/api/calendar/${id}`, { method: "DELETE" });
    load();
  };

  const downloadIcs = async (id: number) => {
    const token = getStoredToken();
    const res = await fetch(`${getApiBase()}/api/calendar/${id}/ics`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      credentials: "include",
    });
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `janseva_event_${id}.ics`;
    a.click();
  };

  if (loading || !user) return <div className="py-12 text-center text-sm text-slate-500">Loading Calendar...</div>;

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold inline-flex items-center gap-2">
          <CalendarDays className="h-6 w-6 text-teal-600" /> Deadline Calendar & Reminders
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          Distinguishes user-created reminders from verified official deadlines. No external SMS/emails are sent automatically.
        </p>
      </div>

      <form onSubmit={addEvent} className="card-surface rounded-xl p-5 grid grid-cols-1 md:grid-cols-4 gap-3 items-end text-sm">
        <div>
          <label className="block text-xs font-semibold mb-1">Reminder Title</label>
          <input required value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g. Renew Income Certificate" className="w-full rounded-lg border px-3 py-2 bg-transparent" />
        </div>
        <div>
          <label className="block text-xs font-semibold mb-1">Date</label>
          <input required type="date" value={eventDate} onChange={(e) => setEventDate(e.target.value)} className="w-full rounded-lg border px-3 py-2 bg-transparent" />
        </div>
        <div>
          <label className="block text-xs font-semibold mb-1">Deadline Type</label>
          <select value={deadlineType} onChange={(e) => setDeadlineType(e.target.value)} className="w-full rounded-lg border px-3 py-2 bg-white dark:bg-navy-950">
            <option value="USER_CREATED_REMINDER">USER_CREATED_REMINDER</option>
            <option value="OFFICIAL_VERIFIED_DEADLINE">OFFICIAL_VERIFIED_DEADLINE</option>
            <option value="UNVERIFIED_DATE">UNVERIFIED_DATE</option>
          </select>
        </div>
        <button type="submit" className="px-4 py-2 rounded-lg bg-navy-900 text-white font-semibold inline-flex items-center justify-center gap-1.5">
          <Plus className="h-4 w-4" /> Add Reminder
        </button>
      </form>

      <div className="space-y-3">
        {events.map((ev) => (
          <div key={ev.id} className="card-surface rounded-xl p-4 flex items-center justify-between gap-3">
            <div>
              <p className="font-bold">{ev.title}</p>
              <p className="text-xs text-slate-500">{ev.event_date} • {ev.deadline_type}</p>
            </div>
            <div className="flex items-center gap-2">
              <button onClick={() => downloadIcs(ev.id)} className="px-2.5 py-1.5 rounded-lg border text-xs font-semibold inline-flex items-center gap-1">
                <Download className="h-3.5 w-3.5" /> .ICS
              </button>
              <button onClick={() => deleteEvent(ev.id)} className="p-1.5 text-rose-600 hover:bg-rose-50 rounded-lg">
                <Trash2 className="h-4 w-4" />
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
