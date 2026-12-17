"use client";

import React from "react";
import Link from "next/link";
import {
  Building2,
  ClipboardCheck,
  FolderCheck,
  ListChecks,
  MessageSquareText,
  Search,
  Volume2,
} from "lucide-react";
import { useApp } from "@/context/AppContext";

export default function SimplifiedCitizenModePage() {
  const { user, lang, setA11y } = useApp();

  const readSummary = () => {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const text =
      lang === "hi"
        ? "जनसेवा एआई में आपका स्वागत है। आप योजना खोज सकते हैं, पात्रता जांच सकते हैं, या दस्तावेज़ तैयार कर सकते हैं।"
        : lang === "mr"
        ? "जनसेवा एआय मध्ये आपले स्वागत आहे. तुम्ही योजना शोधू शकता, पात्रता तपासू शकता, किंवा कागदपत्रे तयार करू शकता."
        : "Welcome to JanSeva AI Simplified Citizen Mode. Choose an action card below to find schemes, check eligibility, prepare documents, or ask a question.";
    const utt = new SpeechSynthesisUtterance(text);
    utt.lang = lang === "hi" ? "hi-IN" : lang === "mr" ? "mr-IN" : "en-IN";
    window.speechSynthesis.speak(utt);
  };

  const actions = [
    { href: "/schemes", title: "1. Find a Scheme", desc: "Browse verified central and state schemes", icon: Search, color: "bg-navy-900" },
    { href: "/eligibility", title: "2. Check Eligibility", desc: "Answer simple questions safely", icon: ClipboardCheck, color: "bg-teal-600" },
    { href: user ? "/documents" : "/login", title: "3. Prepare Documents", desc: "Check required papers step by step", icon: FolderCheck, color: "bg-emerald-700" },
    { href: user ? "/chat" : "/login", title: "4. Ask a Question", desc: "Talk or type in English, Hindi, or Marathi", icon: MessageSquareText, color: "bg-navy-800" },
    { href: user ? "/applications" : "/login", title: "5. Track Application", desc: "Keep your personal application notes", icon: ListChecks, color: "bg-amber-800" },
    { href: "/business", title: "6. Business Assistance", desc: "Loans, costs & project report tools", icon: Building2, color: "bg-teal-700" },
  ];

  return (
    <div className="max-w-4xl mx-auto space-y-6 py-4">
      <div className="card-surface rounded-2xl p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl md:text-3xl font-bold">Simplified Citizen Mode</h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Large, clear actions designed for fast citizen navigation.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={readSummary}
            className="px-4 py-2.5 rounded-xl bg-teal-600 text-white text-sm font-semibold inline-flex items-center gap-2"
          >
            <Volume2 className="h-4 w-4" /> Read Aloud
          </button>
          <button
            onClick={() => setA11y({ simplifiedMode: false })}
            className="px-4 py-2.5 rounded-xl border text-sm font-semibold"
          >
            Standard Mode
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {actions.map((a) => {
          const Icon = a.icon;
          return (
            <Link
              key={a.title}
              href={a.href}
              className={`${a.color} text-white rounded-2xl p-6 flex items-center gap-4 hover:opacity-95 shadow-sm`}
            >
              <div className="h-14 w-14 rounded-xl bg-white/15 flex items-center justify-center shrink-0">
                <Icon className="h-7 w-7" />
              </div>
              <div>
                <h2 className="text-xl font-bold">{a.title}</h2>
                <p className="text-sm text-white">{a.desc}</p>
              </div>
            </Link>
          );
        })}
      </div>
    </div>
  );
}
