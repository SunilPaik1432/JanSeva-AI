"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowRight, Command, Search, X } from "lucide-react";
import { apiFetch } from "@/lib/api";

const WORKSPACE_COMMANDS = [
  { label: "Office, sharing and redaction", href: "/office", category:"Documents" },
  { label: "Developer Console and MCP registry", href:"/developer", category:"Tools" },
  { label: "Home — JanSeva AI Landing", href: "/", category: "Navigation" },
  { label: "Scheme Explorer (43 Verified + Demo)", href: "/schemes", category: "Citizen" },
  { label: "Deterministic Eligibility Wizard", href: "/eligibility", category: "Citizen" },
  { label: "Citizen Services & Certificates Marketplace", href: "/services", category: "Citizen" },
  { label: "All-India 28 States & 8 UTs Directory", href: "/states", category: "Citizen" },
  { label: "Knowledge Graph & Conflict Explorer", href: "/knowledge-graph", category: "Citizen" },
  { label: "Agriculture & Farmer Planning Center", href: "/agriculture", category: "Domains" },
  { label: "Finance, Banking, Tax, Housing & Utilities", href: "/finance-utilities", category: "Domains" },
  { label: "Public Services, Rural, Social Welfare & Disaster", href: "/public-services", category: "Domains" },
  { label: "Business Studio Pro (P&L, Scenarios, XLSX)", href: "/business", category: "Business" },
  { label: "Small-Business ERP (Inventory, POS, Payroll, Assets)", href: "/erp", category: "Business" },
  { label: "AI Chat Assistant (Local Ollama + SSE)", href: "/chat", category: "AI Studio" },
  { label: "AI Studio Pro (Deep Research, Fact Check, GraphRAG)", href: "/ai-studio", category: "AI Studio" },
  { label: "Document Vault, OCR & PDF Studio", href: "/documents", category: "Documents" },
  { label: "PDF Utilities, Diff, Tables & Safe CSV/DOCX", href: "/pdf-tools", category: "Documents" },
  { label: "Career, Jobs, Scholarships & RTI Studio", href: "/career", category: "Career" },
  { label: "Fraud Awareness & Cyber Safety", href: "/fraud", category: "Security" },
  { label: "Security Pro (2FA TOTP, API Keys, Privacy)", href: "/security", category: "Security" },
  { label: "Administration & AI Observatory", href: "/admin", category: "Admin" },
];

export function CommandPalette({ open, onClose }: { open: boolean; onClose: () => void }) {
  const router = useRouter();
  const [query, setQuery] = useState("");
  const [schemeHits, setSchemeHits] = useState<any[]>([]);

  useEffect(() => {
    if (!open) return;
    const onEsc = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onEsc);
    return () => window.removeEventListener("keydown", onEsc);
  }, [open, onClose]);

  useEffect(() => {
    if (!open) return;
    const q = query.trim();
    if (q.length < 2) {
      setSchemeHits([]);
      return;
    }
    const timer = setTimeout(() => {
      apiFetch(`/api/schemes/search?q=${encodeURIComponent(q)}&page_size=5`)
        .then((res) => setSchemeHits(res.items || []))
        .catch(() => setSchemeHits([]));
    }, 180);
    return () => clearTimeout(timer);
  }, [query, open]);

  if (!open) return null;

  const filteredModules = WORKSPACE_COMMANDS.filter(
    (c) =>
      !query.trim() ||
      c.label.toLowerCase().includes(query.trim().toLowerCase()) ||
      c.category.toLowerCase().includes(query.trim().toLowerCase())
  ).slice(0, 10);

  const navigate = (href: string) => {
    onClose();
    setQuery("");
    router.push(href);
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Global Command Palette"
      className="fixed inset-0 z-50 bg-slate-950/60 flex items-start justify-center pt-16 px-4"
      onClick={onClose}
    >
      <div
        className="w-full max-w-xl card-surface-elevated overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center gap-2.5 px-4 py-3 border-b border-[var(--border-subtle)]">
          <Search className="h-4 w-4 text-teal-600 shrink-0" />
          <input
            autoFocus
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search modules or government schemes (Ctrl+K)..."
            aria-label="Command palette search"
            className="flex-1 bg-transparent text-sm focus:outline-none"
          />
          <button
            type="button"
            onClick={onClose}
            aria-label="Close Command Palette"
            className="p-1 rounded hover:bg-slate-100 dark:hover:bg-navy-900"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="max-h-80 overflow-y-auto p-2 space-y-2 text-xs">
          {schemeHits.length > 0 && (
            <div className="space-y-1">
              <div className="px-2 py-1 text-[10px] font-bold uppercase tracking-wider text-[#0f766e] dark:text-teal-300">
                Matching Schemes
              </div>
              {schemeHits.map((s) => (
                <button
                  key={s.slug}
                  type="button"
                  onClick={() => navigate(`/schemes/${s.slug}`)}
                  className="w-full text-left px-3 py-2 rounded-lg hover:bg-teal-50 dark:hover:bg-navy-900 flex items-center justify-between gap-2"
                >
                  <span className="font-semibold truncate">{s.short_name}</span>
                  <span className="text-[10px] px-2 py-0.5 rounded bg-slate-100 dark:bg-navy-800">{s.verification_status}</span>
                </button>
              ))}
            </div>
          )}

          <div className="space-y-1">
            <div className="px-2 py-1 text-[10px] font-bold uppercase tracking-wider text-[var(--text-muted)]">
              Workspaces & Modules
            </div>
            {filteredModules.map((m) => (
              <button
                key={m.href}
                type="button"
                onClick={() => navigate(m.href)}
                className="w-full text-left px-3 py-2 rounded-lg hover:bg-slate-100 dark:hover:bg-navy-900 flex items-center justify-between gap-2"
              >
                <span className="inline-flex items-center gap-2 font-medium">
                  <Command className="h-3.5 w-3.5 text-[var(--text-muted)]" /> {m.label}
                </span>
                <span className="text-[10px] text-[var(--text-muted)] inline-flex items-center gap-1">
                  {m.category} <ArrowRight className="h-3 w-3" />
                </span>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
