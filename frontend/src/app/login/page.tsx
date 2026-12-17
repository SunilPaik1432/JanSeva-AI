"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { ShieldCheck, UserPlus, LogIn } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { t } from "@/lib/i18n";
import { useApp, UserState } from "@/context/AppContext";

export default function LoginPage() {
  const router = useRouter();
  const { loginWithToken, demoLogin, lang } = useApp();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      const endpoint = mode === "login" ? "/api/auth/login" : "/api/auth/register";
      const payload =
        mode === "login"
          ? { email, password }
          : { email, password, full_name: fullName, language: lang };
      const res = await apiFetch<{ access_token: string; user: UserState }>(endpoint, {
        method: "POST",
        body: JSON.stringify(payload),
      });
      loginWithToken(res.access_token, res.user);
      const dashboard = new URLSearchParams(window.location.search).get("next") === "dashboard";
      router.push(res.user.role === "admin" && !dashboard ? "/admin" : "/dashboard");
    } catch (err: any) {
      setError(err?.message || "Authentication failed");
    } finally {
      setBusy(false);
    }
  };

  const handleDemo = async () => {
    setError(null);
    setBusy(true);
    try {
      await demoLogin();
      router.push("/dashboard");
    } catch (err: any) {
      setError(err?.message || "Demo sign-in failed");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="max-w-md mx-auto py-8">
      <div className="card-surface rounded-2xl p-6 shadow-sm space-y-5">
        <div className="space-y-1 text-center">
          <div className="mx-auto h-11 w-11 rounded-xl bg-navy-900 text-white flex items-center justify-center">
            <ShieldCheck className="h-6 w-6 text-teal-400" />
          </div>
          <h1 className="text-2xl font-bold">
            {mode === "login" ? t(lang,"sign_title") : t(lang,"create_account")}
          </h1>
          <p className="text-xs text-slate-500">
            Save schemes, run assessments, manage checklists, and consult the grounded AI assistant.
          </p>
        </div>

        <div className="grid grid-cols-2 rounded-lg bg-slate-100 dark:bg-navy-900 p-1 text-sm font-medium">
          <button
            type="button"
            onClick={() => setMode("login")}
            className={`py-1.5 rounded-md ${mode === "login" ? "bg-white dark:bg-navy-800 shadow-sm" : ""}`}
          >
            {t(lang,"sign_in")}
          </button>
          <button
            type="button"
            onClick={() => setMode("register")}
            className={`py-1.5 rounded-md ${mode === "register" ? "bg-white dark:bg-navy-800 shadow-sm" : ""}`}
          >
            {t(lang,"register")}
          </button>
        </div>

        {error && (
          <div className="rounded-lg bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 px-3 py-2 text-sm text-rose-700 dark:text-rose-300">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-3.5">
          {mode === "register" && (
            <div>
              <label className="block text-xs font-semibold mb-1">Full Name</label>
              <input
                type="text"
                required
                minLength={2}
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="e.g. Priya Kulkarni"
                className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm"
              />
            </div>
          )}
          <div>
            <label className="block text-xs font-semibold mb-1">{t(lang,"email_address")}</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="citizen@example.com"
              className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">{t(lang,"password_label")}</label>
            <input
              type="password"
              required
              minLength={mode === "register" ? 8 : 1}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Minimum 8 characters"
              className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm"
            />
          </div>
          <button
            type="submit"
            disabled={busy}
            className="w-full py-2.5 rounded-lg bg-navy-900 hover:bg-navy-800 text-white font-semibold text-sm inline-flex items-center justify-center gap-2"
          >
            {mode === "login" ? <LogIn className="h-4 w-4" /> : <UserPlus className="h-4 w-4" />}
            {busy ? t(lang,"waiting") : mode === "login" ? t(lang,"sign_in") : t(lang,"create_account")}
          </button>
        </form>

        <div className="border-t border-slate-200 dark:border-slate-800 pt-4 space-y-2">
          <button
            type="button"
            onClick={handleDemo}
            disabled={busy}
            className="w-full py-2.5 rounded-lg border border-teal-600 text-teal-700 dark:text-teal-300 font-semibold text-sm hover:bg-teal-50 dark:hover:bg-navy-900"
          >
            {t(lang,"demo_account")}
          </button>
          <p className="text-[11px] text-slate-500 text-center">
            Demo account uses synthetic data (`demo.citizen@janseva.example.org`). Never share real Aadhaar or PAN numbers.
          </p>
        </div>
      </div>
    </div>
  );
}
