"use client";

import React, { useEffect, useState } from "react";
import { KeyRound, Lock, ShieldCheck, Webhook } from "lucide-react";
import { apiFetch, getApiBase } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { useRouter } from "next/navigation";

export default function SecurityDeveloperCenterPage() {
  const router = useRouter();
  const { user, loading } = useApp();
  const [secOverview, setSecOverview] = useState<any>(null);
  const [totpSetup, setTotpSetup] = useState<any>(null);
  const [otpInput, setOtpInput] = useState("");
  const [totpMsg, setTotpMsg] = useState<string | null>(null);
  const [testPwd, setTestPwd] = useState("");
  const [apiKeys, setApiKeys] = useState<any[]>([]);
  const [keyName, setKeyName] = useState("Local Integration Key");
  const [newKeySecret, setNewKeySecret] = useState<string | null>(null);
  const [webhooks, setWebhooks] = useState<any[]>([]);
  const [whUrl, setWhUrl] = useState("https://example.org/janseva-webhook");
  const [whError, setWhError] = useState<string | null>(null);
  const [privacyDump, setPrivacyDump] = useState<any>(null);

  const loadAll = async () => {
    apiFetch("/api/security/overview").then(setSecOverview).catch(() => {});
    apiFetch("/api/developer/keys").then(setApiKeys).catch(() => {});
    apiFetch("/api/developer/webhooks").then(setWebhooks).catch(() => {});
  };

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
      return;
    }
    if (user) loadAll();
  }, [user, loading, router]);

  const startTotp = async () => {
    setTotpMsg(null);
    setTotpSetup(await apiFetch("/api/security/2fa/setup", { method: "POST" }));
  };

  const verifyTotp = async () => {
    try {
      await apiFetch("/api/security/2fa/verify", { method: "POST", body: JSON.stringify({ code: otpInput }) });
      setTotpMsg("TOTP 2FA verified and enabled!");
      loadAll();
    } catch (e: any) {
      setTotpMsg(e?.message || "Invalid code");
    }
  };

  const createKey = async () => {
    const res = await apiFetch("/api/developer/keys", {
      method: "POST",
      body: JSON.stringify({ name: keyName, scopes: ["read:schemes", "read:services"] }),
    });
    setNewKeySecret(res.plaintext_key_once);
    loadAll();
  };

  const createWebhook = async () => {
    setWhError(null);
    try {
      await apiFetch("/api/developer/webhooks", {
        method: "POST",
        body: JSON.stringify({ name: "Event Hook", target_url: whUrl, event_types: ["scheme.updated"] }),
      });
      loadAll();
    } catch (e: any) {
      setWhError(e?.message || "Webhook rejected");
    }
  };

  const exportPrivacy = async () => {
    setPrivacyDump(await apiFetch("/api/security/privacy-export"));
  };

  const pwdStrength = () => {
    if (!testPwd) return "Enter a password to evaluate locally (never transmitted)";
    let s = 0;
    if (testPwd.length >= 10) s++;
    if (/[A-Z]/.test(testPwd)) s++;
    if (/[0-9]/.test(testPwd)) s++;
    if (/[^A-Za-z0-9]/.test(testPwd)) s++;
    return s >= 4 ? "Strong (4/4 criteria met)" : s >= 2 ? `Moderate (${s}/4)` : "Weak — use 10+ chars, mixed case, numbers & symbols";
  };

  if (loading || !user) return <div className="py-12 text-center text-sm text-slate-500">Loading Security & Developer Center...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold inline-flex items-center gap-2">
          <ShieldCheck className="h-6 w-6 text-teal-600" /> Security Pro, Privacy & Developer Platform
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          2FA TOTP authenticator, session controls, privacy export, client-side password checker, scoped API keys & SSRF-guarded webhooks.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold text-base inline-flex items-center gap-2"><Lock className="h-4 w-4 text-teal-600" /> Two-Factor Authentication (TOTP RFC 6238)</h2>
          <p className="text-xs">Current Status: <strong>{secOverview?.two_factor_enabled ? "ENABLED" : "Not Enabled"}</strong></p>
          <button onClick={startTotp} className="px-3 py-1.5 rounded-lg bg-navy-900 text-white text-xs font-semibold">Generate 2FA Secret & QR</button>
          {totpSetup && (
            <div className="space-y-2 text-xs pt-2 border-t border-slate-200 dark:border-slate-800">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={totpSetup.qr_png_data_url} alt="TOTP QR" className="h-32 w-32 rounded border" />
              <p>Manual Secret: <code className="font-mono">{totpSetup.manual_secret}</code></p>
              <div className="flex gap-2">
                <input value={otpInput} onChange={(e) => setOtpInput(e.target.value)} placeholder="6-digit OTP" className="rounded border px-2.5 py-1.5 bg-transparent" />
                <button onClick={verifyTotp} className="px-3 py-1.5 rounded bg-teal-600 text-white font-semibold">Verify & Enable</button>
              </div>
            </div>
          )}
          {totpMsg && <p className="text-xs text-teal-600 font-semibold">{totpMsg}</p>}
        </div>

        <div className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold text-base">Local Password Strength & Privacy Export</h2>
          <input type="password" value={testPwd} onChange={(e) => setTestPwd(e.target.value)} placeholder="Test password strength locally..." className="w-full rounded border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-xs" />
          <p className="text-xs text-slate-600 dark:text-slate-400">{pwdStrength()}</p>
          <div className="pt-2 border-t border-slate-200 dark:border-slate-800 flex gap-2">
            <button onClick={exportPrivacy} className="px-3 py-1.5 rounded-lg bg-teal-600 text-white text-xs font-semibold">Export My Privacy Summary JSON</button>
            <a href={`${getApiBase()}/api/metrics`} target="_blank" rel="noreferrer" className="px-3 py-1.5 rounded-lg border text-xs font-semibold">Prometheus `/api/metrics`</a>
          </div>
          {privacyDump && <pre className="text-[11px] bg-slate-50 dark:bg-navy-900 p-2 rounded max-h-40 overflow-auto">{JSON.stringify(privacyDump, null, 2)}</pre>}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold text-base inline-flex items-center gap-2"><KeyRound className="h-4 w-4 text-teal-600" /> Scoped Developer API Keys (SHA-256 Hashed)</h2>
          <div className="flex gap-2 text-xs">
            <input value={keyName} onChange={(e) => setKeyName(e.target.value)} className="flex-1 rounded border border-slate-300 dark:border-slate-700 bg-transparent px-2.5 py-1.5" />
            <button onClick={createKey} className="px-3 py-1.5 rounded bg-navy-900 text-white font-semibold">Issue Key</button>
          </div>
          {newKeySecret && <div className="text-xs p-2 rounded bg-emerald-50 text-emerald-900 break-all">Copy Secret Once: <code>{newKeySecret}</code></div>}
          <div className="space-y-1.5 text-xs">
            {apiKeys.map((k) => (
              <div key={k.id} className="rounded border p-2 flex justify-between">
                <span><strong>{k.name}</strong> ({k.key_prefix}...) • {k.is_active ? "ACTIVE" : "REVOKED"}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="font-bold text-base inline-flex items-center gap-2"><Webhook className="h-4 w-4 text-teal-600" /> SSRF-Guarded Webhooks & API v1 Playground</h2>
          <div className="flex gap-2 text-xs">
            <input value={whUrl} onChange={(e) => setWhUrl(e.target.value)} className="flex-1 rounded border border-slate-300 dark:border-slate-700 bg-transparent px-2.5 py-1.5" />
            <button onClick={createWebhook} className="px-3 py-1.5 rounded bg-teal-600 text-white font-semibold">Register Hook</button>
          </div>
          {whError && <p className="text-xs text-rose-600">{whError}</p>}
          <div className="space-y-1.5 text-xs">
            {webhooks.map((w) => (
              <div key={w.id} className="rounded border p-2">{w.name}: {w.target_url}</div>
            ))}
          </div>
          <p className="text-[11px] text-slate-500">
            Python SDK: <code>sdk/python/janseva_sdk.py</code> • TypeScript SDK: <code>sdk/typescript/src/index.ts</code> • Swagger: <a href={`${getApiBase()}/docs`} target="_blank" rel="noreferrer" className="text-teal-600 underline">/docs</a>
          </p>
        </div>
      </div>
    </div>
  );
}
