"use client";

import { apiFetch } from "@/lib/api";
import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  ArrowRight,

  ClipboardCheck,

  FileCheck2,
  Globe,
  Landmark,
  Layers,
  Lock,
  MessageSquareText,
  Network,
  Package,
  Search,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  Sprout,
} from "lucide-react";
import { useApp } from "@/context/AppContext";
import { t } from "@/lib/i18n";

export default function LandingPage() {
  const router = useRouter();
  const { user, lang, demoLogin } = useApp();
  const [quickQuery, setQuickQuery] = useState("");
  const [demoLoading, setDemoLoading] = useState(false);

  const [preview,setPreview]=useState<{total:number;items:{slug:string;short_name:string;verification_status:string}[]}>();
  useEffect(()=>{
    const controller=new AbortController();
    const timer=setTimeout(()=>apiFetch("/api/schemes/search?page_size=3&q="+encodeURIComponent(quickQuery.trim()),{signal:controller.signal}).then(setPreview).catch(()=>{if(!controller.signal.aborted)setPreview(undefined)}),250);
    return ()=>{clearTimeout(timer);controller.abort()};
  },[quickQuery]);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    router.push(`/schemes${quickQuery.trim() ? `?q=${encodeURIComponent(quickQuery.trim())}` : ""}`);
  };

  const handleDemo = async () => {
    setDemoLoading(true);
    try {
      await demoLogin();
      router.push("/dashboard");
    } finally {
      setDemoLoading(false);
    }
  };

  const suites = [
    {
      icon: Search,
      title: "Scheme discovery",
      desc: "Browse central and state programmes and check each source before applying.",
      href: "/schemes",
    },
    {
      icon: ClipboardCheck,
      title: "Check eligibility",
      desc: "See how your profile matches published criteria.",
      href: "/eligibility",
    },
    {
      icon: MessageSquareText,
      title: "Ask JanSeva AI",
      desc: "Ask a question in your own words and follow the sources behind the answer.",
      href: user ? "/chat" : "/ai-studio",
    },
    {
      icon: Network,
      title: "Explore connections",
      desc: "See which departments manage a scheme and what documents you may need.",
      href: "/knowledge-graph",
    },
    {
      icon: Sprout,
      title: "Farm planning",
      desc: "Plan crop costs and compare expected farm income.",
      href: "/agriculture",
    },
    {
      icon: Package,
      title: "MSME Business Suite & ERP",
      desc: "Manage stock, record a sale and review your business finances.",
      href: user ? "/erp" : "/business",
    },
    {
      icon: FileCheck2,
      title: "Document Vault & Office Suite",
      desc: "Read scanned text, prepare documents and remove sensitive details.",
      href: user ? "/documents" : "/login",
    },
    {
      icon: ShieldAlert,
      title: "Fraud Defense & 2FA Security",
      desc: "Check suspicious messages and links before sending money or personal details.",
      href: "/fraud",
    },
  ];

  const faqs = [
    {
      q: "Is JanSeva AI an official Government of India website?",
      a: "No. This independent guide helps you prepare. You submit your application directly to the responsible authority.",
    },
    {
      q: "Do I need Aadhaar or PAN to screen eligibility or try the demo?",
      a: "No. Eligibility checks rely on non-sensitive attributes (age, state, occupation, income bracket), and document extraction automatically masks 12-digit numbers and tax patterns.",
    },
    {
      q: "How can I check an answer?",
      a: "Follow the cited links and check the latest rules with the issuing authority. An eligibility result is a guide, and the assistant can make mistakes.",
    },
  ];

  return (
    <div className="space-y-8 pb-8">
      {/* High-Contrast Enterprise Hero */}
      <section className="hero-surface relative overflow-hidden rounded-2xl p-5 sm:p-7 lg:px-9 border border-navy-800">
        <div className="relative z-10 grid grid-cols-1 lg:grid-cols-12 gap-5 items-center">
          <div className="lg:col-span-7 space-y-3">
            <div className="inline-flex flex-wrap items-center gap-2 rounded-xl sm:rounded-full bg-[#0f2945] border border-teal-400/40 px-3 py-1 text-[11px] font-semibold text-teal-200">
              <ShieldCheck className="h-3.5 w-3.5 text-teal-300 shrink-0" />
              <span>Independent citizen services</span>
            </div>

            <h1 className="text-2xl sm:text-3xl lg:text-[38px] text-balance font-bold tracking-tight leading-[1.15] text-white">
              {t(lang, "welcome")}
            </h1>

            <p className="text-slate-200 text-sm sm:text-base max-w-2xl leading-relaxed">
              {t(lang, "intro")}
            </p>

            <form onSubmit={handleSearch} className="flex flex-col sm:flex-row gap-2.5 max-w-2xl pt-1">
              <input
                type="text"
                value={quickQuery}
                onChange={(e) => setQuickQuery(e.target.value)}
                placeholder={t(lang, "quick_search")}
                aria-label="Search schemes from landing"
                className="flex-1 rounded-xl px-4 py-3 text-[#0b1e36] placeholder:text-slate-600 bg-white border border-white text-sm shadow-sm focus:outline-none focus:ring-2 focus:ring-teal-300"
              />
              <button
                type="submit"
                className="px-5 py-3 rounded-xl bg-[#14b8a6] hover:bg-[#2dd4bf] text-[#042f2e] font-bold text-sm inline-flex items-center justify-center gap-2 transition-colors shadow-sm shrink-0"
              >
                {t(lang, "explore_schemes")} <ArrowRight className="h-4 w-4" />
              </button>
            </form>

            <div className="flex flex-wrap gap-2.5 pt-1">
              {!user && <button
                onClick={handleDemo}
                disabled={demoLoading}
                className="px-4 py-2.5 rounded-xl bg-white hover:bg-slate-100 text-[#0b1e36] font-bold text-sm inline-flex items-center gap-2 shadow-sm transition-colors"
              >
                <Sparkles className="h-4 w-4 text-[#0f766e]" />
                {demoLoading ? "Signing into Synthetic Demo..." : t(lang, "try_demo")}
              </button>}
              <Link
                href="/eligibility"
                className="px-4 py-2.5 rounded-xl bg-[#132d4f] hover:bg-[#1a3c69] border border-teal-300/45 text-white font-semibold text-sm inline-flex items-center gap-2 transition-colors"
              >
                <ClipboardCheck className="h-4 w-4 text-teal-300" />
                {t(lang, "check_eligibility")}
              </Link>
              <Link
                href="/states"
                className="px-4 py-2.5 rounded-xl bg-[#0b1e36]/80 hover:bg-[#132d4f] border border-white/30 text-slate-100 font-semibold text-sm inline-flex items-center gap-2 transition-colors"
              >
                <Layers className="h-4 w-4 text-teal-300" />
                28 States + 8 UTs Directory
              </Link>
            </div>
          </div>

          {/* Solid Dark Contrast Architecture Snapshot Card */}
          <section className="lg:col-span-5 rounded-xl bg-[#071629] border border-teal-400/30 px-4 py-2 text-sm">
            <div className="flex justify-between items-center gap-2 py-2"><span className="font-semibold text-white">{t(lang,"nav_schemes")}</span>
              <span aria-live="polite" className="text-teal-200 text-xs">{preview ? preview.total+" "+(quickQuery.trim()?"matches":"catalog records") : "JanSeva AI"}</span></div>
            {preview?.items.map(item=><Link key={item.slug} href={"/schemes/"+item.slug} className="group flex items-center justify-between gap-2 border-t border-white/20 py-2.5">
              <span><span className="block text-white font-medium">{item.short_name}</span><span className="text-xs text-teal-200">{item.verification_status==="VERIFIED"?"Source marked verified":"Confirm with the authority"}</span></span>
              <ArrowRight className="text-teal-200 shrink-0 group-hover:translate-x-1" size={16}/>
            </Link>)}
            {preview?.total===0 && <p className="py-3 text-slate-200">No matches. Try a shorter search.</p>}
            <Link href="/schemes" className="block border-t border-white/20 py-2 text-teal-200">{t(lang,"explore_schemes")} →</Link>
          </section>
        </div>
      </section>

      {/* Core Workspace Grid */}
      <section className="space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-2">
          <div>
            <h2 className="text-xl sm:text-2xl font-bold text-[var(--text-primary)]">
              {t(lang,"browse")}
            </h2>
            <p className="text-sm text-[var(--text-secondary)]">
              {t(lang,"public_hint")}
            </p>
          </div>
          <Link
            href="/schemes"
            className="text-xs font-bold text-[#0f766e] dark:text-teal-300 hover:underline inline-flex items-center gap-1 shrink-0"
          >
            Browse all schemes <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {suites.map((f,index) => {
            const Icon = f.icon;
            return (
              <Link
                key={f.title}
                href={f.href}
                className={index<2?"card-surface md:col-span-1 lg:col-span-2 p-5 border-t-4 border-teal-700 flex flex-col justify-between gap-3 group":index>=6?"card-surface md:col-span-1 lg:col-span-2 p-4 flex flex-col justify-between gap-3 group":"card-surface p-4 hover:border-teal-600 flex flex-col justify-between gap-3 group"}
              >
                <div className="space-y-2.5">
                  <div className="h-9 w-9 rounded-xl bg-teal-50 dark:bg-teal-900/40 text-teal-700 dark:text-teal-300 border border-teal-200 dark:border-teal-700/60 flex items-center justify-center">
                    <Icon className="h-5 w-5" />
                  </div>
                  <h3 className="font-bold text-sm text-[var(--text-primary)] group-hover:text-teal-700 dark:group-hover:text-teal-300 transition-colors">
                    {[t(lang,"nav_schemes"),t(lang,"nav_eligibility"),t(lang,"nav_chat"),f.title,t(lang,"agri"),t(lang,"business"),t(lang,"docs"),t(lang,"nav_fraud")][index]}
                  </h3>
                  <p className="text-xs text-[var(--text-secondary)] leading-relaxed">{f.desc}</p>
                </div>
                <span className="text-xs font-bold text-[#0f766e] dark:text-teal-300 inline-flex items-center gap-1">
                  {t(lang,"open_workspace")} <ArrowRight className="h-3.5 w-3.5" />
                </span>
              </Link>
            );
          })}
        </div>
      </section>

      {/* Trust, Multilingual & Accessibility */}
      <section className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <div className="card-surface p-5 space-y-2">
          <Lock className="h-5 w-5 text-[#0f766e] dark:text-teal-300" />
          <h3 className="font-bold text-sm text-[var(--text-primary)]">Privacy-First Architecture</h3>
          <p className="text-xs text-[var(--text-secondary)] leading-relaxed">
            No Aadhaar/PAN collection required. Fernet-encrypted uploads, TOTP 2FA, private semantic cache isolation, and user-controlled data export.
          </p>
        </div>
        <div className="card-surface p-5 space-y-2">
          <Globe className="h-5 w-5 text-[#0f766e] dark:text-teal-300" />
          <h3 className="font-bold text-sm text-[var(--text-primary)]">English + 22 Scheduled Languages</h3>
          <p className="text-xs text-[var(--text-secondary)] leading-relaxed">
            Full UI localization in English, Hindi &amp; Marathi plus script selectors &amp; RTL support across all 22 scheduled Indian languages with English fallback.
          </p>
        </div>
        <div className="card-surface p-5 space-y-2">
          <Landmark className="h-5 w-5 text-[#0f766e] dark:text-teal-300" />
          <h3 className="font-bold text-sm text-[var(--text-primary)]">Zero-Cost Transparent Verification</h3>
          <p className="text-xs text-[var(--text-secondary)] leading-relaxed">
            Official `.gov.in` source URLs, retrieval dates, and SHA-256 checksums displayed upfront. Press{" "}
            <kbd className="px-1.5 py-0.5 text-[11px] font-semibold bg-[var(--bg-surface-muted)] border border-[var(--border-strong)] rounded text-[var(--text-primary)]">
              Ctrl+K
            </kbd>{" "}
            anytime to jump across modules.
          </p>
        </div>
      </section>

      {/* Frequently Asked Questions */}
      <section className="card-surface p-6 space-y-4">
        <h2 className="text-lg font-bold text-[var(--text-primary)]">Frequently Asked Questions</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {faqs.map((item) => (
            <div key={item.q} className="rounded-xl bg-[var(--bg-surface-muted)] p-4 space-y-1.5 border border-[var(--border-subtle)]">
              <h3 className="font-semibold text-xs text-[var(--text-primary)]">{item.q}</h3>
              <p className="text-xs text-[var(--text-secondary)] leading-relaxed">{item.a}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
