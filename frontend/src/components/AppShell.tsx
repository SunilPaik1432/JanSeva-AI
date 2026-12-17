"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Accessibility,
  Briefcase,
  Building2,
  CalendarDays,
  ChevronDown,
  ChevronRight,
  ClipboardCheck,
  Command,

  Cpu,
  FileSearch,
  FileText,
  FolderCheck,
  Gift,
  Globe,
  GraduationCap,
  HeartHandshake,
  Home,
  Landmark,
  LayoutDashboard,
  ListChecks,
  LogOut,
  Menu,
  MessageSquareText,
  Moon,
  Network,
  Package,
  Route,
  Scissors,
  Search,
  Settings,
  Shield,
  ShieldAlert,
  Sparkles,
  Sprout,
  Sun,
  Users,
  Wallet,
  Wrench,
  X,
} from "lucide-react";
import { useApp } from "@/context/AppContext";
import { LANGUAGE_LABELS, LangCode, SUPPORTED_LANG_CODES, t } from "@/lib/i18n";
import { CommandPalette } from "@/components/CommandPalette";

interface NavLink {
  href: string;
  label: string;
  icon: any;
  auth?: boolean;
  adminOnly?: boolean;
}

interface NavGroup {
  id: string;
  title: string;
  items: NavLink[];
}

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, lang, setLang, theme, setTheme, a11y, logout, demoLogin } = useApp();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [moduleFilter, setModuleFilter] = useState("");
  const [expanded, setExpanded] = useState<{path: string; id: string} | null>(null);
  const landing = pathname === "/";
  const [compact, setCompact] = useState(false);
  const switchLabel = t(lang, landing ? "nav_dashboard" : "nav_home");

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setPaletteOpen((prev) => !prev);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const groups: NavGroup[] = [
    {id:"overview", title:t(lang,"overview"), items:[
      { href: "/dashboard", label: t(lang,"overview"), icon: LayoutDashboard, auth:true },
    ]},
    {id:"assistant", title:t(lang,"assistant"), items:[
      { href: "/chat", label: t(lang, "nav_chat"), icon: MessageSquareText, auth: true },
      { href: "/ai-studio", label: "AI Studio Pro & Fact Check", icon: Cpu, auth: true },
      { href: "/research", label: "Live Research Studio", icon: FileSearch, auth: true },
      { href: "/workspace-tools", label: "Form & Grievance AI", icon: Wrench, auth: true },
    ]},
    {id:"citizen", title:t(lang,"citizen"), items:[
      { href: "/schemes", label: t(lang, "nav_schemes"), icon: Search },
      { href: "/eligibility", label: t(lang, "nav_eligibility"), icon: ClipboardCheck },
      { href: "/services", label: "Certificates & Life Events", icon: Gift },
      { href: "/states", label: "States & UTs (28+8)", icon: Globe },
      { href: "/knowledge-graph", label: "Knowledge Graph", icon: Network },
      { href: "/offices", label: "Offices & CSC Locator", icon: Building2 },
      { href: "/simplified", label: "Simplified Mode", icon: Sparkles },
    ]},
    {id:"finance", title:t(lang,"finance"), items:[
      { href: "/finance-utilities", label: "Banking, Tax & Solar", icon: Wallet },
      { href: "/loans", label: t(lang, "nav_loans"), icon: Landmark },
    ]},
    {id:"business", title:t(lang,"business"), items:[
      { href: "/business", label: "Business Studio Pro", icon: Briefcase },
      { href: "/erp", label: "Small-Business ERP", icon: Package, auth: true },
    ]},
    {id:"agri", title:t(lang,"agri"), items:[
      { href: "/agriculture", label: "Agriculture & Farmers", icon: Sprout },
    ]},
    {id:"docs", title:t(lang,"docs"), items:[
      { href: "/documents", label: t(lang, "nav_documents"), icon: FolderCheck, auth: true },
      { href: "/office", label: t(lang, "office"), icon: FileText, auth: true },
      { href: "/pdf-tools", label: "PDF, Diff & Export Suite", icon: Scissors, auth: true },
    ]},
    {id:"career", title:t(lang,"career"), items:[
      { href: "/career", label: "Career, Jobs & RTI", icon: GraduationCap, auth: true },
    ]},
    {id:"public_services", title:t(lang,"public_services"), items:[
      { href: "/public-services", label: "Rural, Welfare & Safety", icon: HeartHandshake },
      { href: "/fraud", label: t(lang, "nav_fraud"), icon: ShieldAlert },
    ]},
    {id:"personal", title:t(lang,"personal"), items:[
      { href: "/benefits", label: "Family & Benefits", icon: Users, auth: true },
      { href: "/journey", label: "Citizen Journey", icon: Route, auth: true },
      { href: "/applications", label: t(lang, "nav_applications"), icon: ListChecks, auth: true },
      { href: "/calendar", label: "Deadline Calendar", icon: CalendarDays, auth: true },
      { href: "/reports", label: t(lang, "nav_reports"), icon: FileText, auth: true },
    ]},
    {id:"settings_group", title:t(lang,"settings_group"), items:[
      { href: "/settings", label: t(lang, "nav_settings"), icon: Settings, auth: true },
      { href: "/security", label: "Security 2FA & Dev SDK", icon: Shield, auth: true },
      { href: "/settings#accessibility", label: "Accessibility Center", icon: Accessibility, auth: true },
    ]},
    {id:"developer", title:t(lang,"developer"), items:[
      { href: "/developer", label: t(lang,"developer"), icon: Cpu, auth:true },
    ]},
    {id:"admin_console", title:t(lang,"admin_console"), items:[
      { href: "/admin", label: t(lang,"admin_console"), icon: Shield, auth: true, adminOnly: true },
    ]},
  ];

  const filterTerm = moduleFilter.trim().toLowerCase();
  const filterGroupItems = (items: NavLink[], title:string) =>
    items.filter((it) => {
      if (it.auth && !user) return false;
      if (it.adminOnly && user?.role !== "admin") return false;
      if (filterTerm && !(title+" "+it.label).toLowerCase().includes(filterTerm)) return false;
      return true;
    });

  const handleDemo = async () => {
    await demoLogin();
    router.push("/dashboard");
  };

  const renderSidebarNav = (closeMobile?: boolean) => (
    <div className="space-y-1">
      <div className="px-1 mb-3">
        <input
          type="text"
          value={moduleFilter}
          onChange={(e) => setModuleFilter(e.target.value)}
          placeholder={t(lang,"workspace_search")}
          aria-label="Filter Navigation Modules"
          className="w-full rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface-muted)] px-2.5 py-1.5 text-xs focus:outline-none focus:border-teal-500"
        />
      </div>

      {groups.map((grp) => {
        const visible = filterGroupItems(grp.items,grp.title);
        if (visible.length === 0) return null;
        if (grp.items.length === 1) {
          const item=visible[0], Icon=item.icon;
          const active=item.href===pathname;
          return <Link key={grp.id} href={item.href} aria-current={active?"page":undefined}
            onClick={()=>setMobileOpen(false)}
            className={`flex items-center gap-2 px-2 py-2 text-sm rounded-lg font-semibold ${active?"bg-navy-900 text-white dark:bg-teal-800":"hover:bg-[var(--bg-surface-muted)]"}`}>
            <Icon size={16}/>{grp.title}
          </Link>;
        }
        const GroupIcon=visible[0].icon;
        const isOpen = !!filterTerm || (expanded?.path === pathname ? expanded.id === grp.id : visible.some(item => item.href === pathname));
        return (
          <div key={grp.id} className="space-y-0.5">
            <button
              type="button"
              aria-expanded={isOpen}
              onClick={() => setExpanded({path: pathname, id: isOpen ? "" : grp.id})}
              className="w-full flex items-center justify-between px-2 py-2 text-xs font-bold text-[var(--text-muted)] hover:text-[var(--text-primary)]"
            >
              <span className="inline-flex gap-2 items-center text-sm font-semibold text-[var(--text-primary)]"><GroupIcon size={16}/>{grp.title}</span>
              {isOpen ? <ChevronDown className="h-3.5 w-3.5" /> : <ChevronRight className="h-3.5 w-3.5" />}
            </button>
            {isOpen &&
              visible.map((item) => {
                const Icon = item.icon;
                const baseHref = item.href.split("#")[0];
                const active = pathname === baseHref && !item.href.includes("#");
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    aria-current={active?"page":undefined}
                    onClick={() => closeMobile && setMobileOpen(false)}
                    className={`flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                      active
                        ? "bg-navy-900 dark:bg-teal-600 text-white font-semibold shadow-sm border-l-4 border-teal-400"
                        : "text-[var(--text-secondary)] hover:bg-[var(--bg-surface-muted)] hover:text-[var(--text-primary)]"
                    }`}
                  >
                    <Icon className="h-3.5 w-3.5 shrink-0" />
                    <span className="truncate">{item.label}</span>
                  </Link>
                );
              })}
          </div>
        );
      })}
    </div>
  );

  const crumbLabel = pathname === "/" ? "Overview" : pathname.replace(/^\//, "").replaceAll("-", " ").replaceAll("/", " / ");

  return (
    <div className="min-h-screen flex flex-col">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:px-3 focus:py-1.5 focus:rounded-lg focus:bg-teal-600 focus:text-white focus:text-xs font-semibold"
      >
        Skip to main content
      </a>

      <div className="bg-[var(--brand-navy-950)] text-slate-200 text-[11px] py-1.5 px-4 text-center border-b border-slate-800">
        {t(lang, "disclaimer")}
      </div>

      <div className="flex flex-1 min-w-0">
        {!landing && !compact && <aside className="hidden sticky top-0 h-screen lg:flex lg:w-64 shrink-0 lg:flex-col border-r border-[var(--border-subtle)] bg-[var(--bg-sidebar)]">
          <div className="p-4 border-b border-[var(--border-subtle)] flex items-center gap-2">
            <div className="h-9 w-9 shrink-0 rounded-xl bg-gradient-to-br from-[#06111e] to-[#0f766e] text-white flex items-center justify-center font-bold shadow-sm">
              JS
            </div>
            <div className="min-w-0 flex-1">
              <Link href="/" className="font-bold text-base tracking-tight block truncate text-[var(--text-primary)]">
                {t(lang, "brand")}
              </Link>
              <span className="inline-block text-[10px] font-bold uppercase tracking-wider px-1.5 py-0.5 rounded bg-navy-100 dark:bg-teal-900/50 text-navy-900 dark:text-teal-200">
                Workspace
              </span>
            </div>
            <Link
              href="/"
              aria-label="Home"
              title={switchLabel}
              className="inline-flex shrink-0 items-center justify-center gap-1 rounded-lg bg-teal-800 hover:bg-teal-900 text-white px-2 py-1.5 text-[11px] font-semibold focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-teal-500"
            >
              <Home size={14} />
              <span>Home</span>
            </Link>
          </div>

          <nav aria-label="Primary Workspace Navigation" className="flex-1 min-h-0 p-3 overflow-y-auto">
            {renderSidebarNav(false)}
          </nav>

          <div className="p-3 border-t border-[var(--border-subtle)] space-y-2">
            {user ? (
              <div className="text-xs px-2.5 py-2 rounded-lg bg-[var(--bg-surface-muted)] border border-[var(--border-subtle)]">
                <p className="font-semibold truncate">{user.full_name}</p>
                <p className="text-[var(--text-muted)] truncate">{user.email}</p>
                <button
                  onClick={async () => {
                    await logout();
                    router.push("/");
                  }}
                  className="mt-2 inline-flex items-center gap-1 text-rose-700 dark:text-rose-300 hover:underline font-semibold"
                >
                  <LogOut className="h-3.5 w-3.5" /> {t(lang, "logout")}
                </button>
              </div>
            ) : (
              <div className="space-y-1.5">
                <Link
                  href="/login"
                  className="block w-full text-center px-3 py-2 rounded-lg btn-primary text-xs"
                >
                  {t(lang, "login")}
                </Link>
                <button
                  onClick={handleDemo}
                  className="block w-full text-center px-3 py-2 rounded-lg border border-[#0f766e] dark:border-teal-400 text-[#0f766e] dark:text-teal-300 text-xs font-bold hover:bg-teal-50 dark:hover:bg-navy-900"
                >
                  {t(lang, "try_demo")}
                </button>
              </div>
            )}
          </div>
        </aside>}

        <div className="flex-1 flex flex-col min-w-0">
          <header className="sticky top-0 z-20 h-14 border-b border-[var(--border-subtle)] bg-[var(--bg-surface)] px-2 sm:px-4 flex items-center justify-between gap-1 sm:gap-2">
            <div className="flex items-center gap-1 sm:gap-2 min-w-0">
              {!landing && (
                <button aria-label="Toggle sidebar" aria-expanded={!compact} className="hidden lg:inline-flex p-2 shrink-0" onClick={() => setCompact(!compact)}>
                  <Menu size={18} />
                </button>
              )}
              <button
                aria-label="Toggle Menu" aria-expanded={mobileOpen}
                onClick={() => setMobileOpen(!mobileOpen)}
                className="lg:hidden p-2 shrink-0 rounded-lg border border-[var(--border-subtle)]"
              >
                {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
              </button>
              {landing && (
                <>
                  <Link href="/" className="font-bold text-sm sm:text-base whitespace-nowrap shrink-0 text-[var(--text-primary)]">
                    {t(lang, "brand")}
                  </Link>
                  <Link
                    href={user ? "/dashboard" : "/login?next=dashboard"}
                    aria-label={switchLabel}
                    title={switchLabel}
                    className="inline-flex shrink-0 items-center justify-center gap-1.5 rounded-lg bg-teal-800 hover:bg-teal-900 text-white px-2 sm:px-3 py-2 text-xs font-semibold focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-teal-500"
                  >
                    <LayoutDashboard size={16} />
                    <span className="hidden sm:inline whitespace-nowrap">{switchLabel}</span>
                  </Link>
                </>
              )}
              {!landing && (
                <>
                  <Link href="/" className={`${compact ? "" : "lg:hidden"} font-bold text-sm sm:text-base whitespace-nowrap shrink-0 text-[var(--text-primary)]`}>
                    {t(lang, "brand")}
                  </Link>
                  <Link
                    href="/"
                    aria-label="Home"
                    title={switchLabel}
                    className={`${compact ? "" : "lg:hidden"} inline-flex shrink-0 items-center justify-center gap-1.5 rounded-lg bg-teal-800 hover:bg-teal-900 text-white px-2 sm:px-3 py-2 text-xs font-semibold focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-teal-500`}
                  >
                    <Home size={16} />
                    <span className="hidden sm:inline whitespace-nowrap">{switchLabel}</span>
                  </Link>
                </>
              )}
              {!landing && (
                <div className="hidden lg:flex items-center gap-2 text-xs text-[var(--text-muted)] truncate">
                  <span className="font-semibold text-[var(--text-primary)] capitalize">{groups.find(g=>g.items.some(i=>i.href===pathname))?.title || crumbLabel}</span>
                  {a11y.simplifiedMode && (
                    <Link href="/simplified" className="rounded-full bg-teal-50 text-teal-700 px-2 py-0.5 font-semibold">
                      Simplified Mode Active
                    </Link>
                  )}
                </div>
              )}
            </div>

            <div className="flex items-center gap-1 sm:gap-1.5 shrink-0">
              {!landing && (
                <Link
                  href={`/chat?prompt=${encodeURIComponent(`Help me with the ${crumbLabel} page in JanSeva AI.`)}&page_context=${encodeURIComponent(crumbLabel)}`}
                  aria-label="Ask Copilot about this page"
                  title="Ask Copilot about this page"
                  className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border border-teal-600 text-teal-800 dark:text-teal-200 text-xs font-semibold hover:bg-teal-50 dark:hover:bg-navy-900"
                >
                  <Sparkles className="h-3.5 w-3.5" /> <span className="hidden sm:inline">Copilot</span>
                </Link>
              )}
              <button
                type="button"
                onClick={() => setPaletteOpen(true)}
                aria-label="Open Command Search"
                className="hidden sm:inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] text-xs hover:border-teal-500"
              >
                <Command className="h-3.5 w-3.5 text-teal-600" />
                <span className="hidden sm:inline">Search</span>
                <kbd className="hidden xl:inline text-[10px] px-1 rounded bg-white dark:bg-navy-900 border border-[var(--border-subtle)]">Ctrl+K</kbd>
              </button>

              <Link
                href="/simplified"
                className="hidden xl:inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] text-xs font-medium hover:bg-slate-100 dark:hover:bg-navy-900"
              >
                <Sparkles className="h-3.5 w-3.5 text-teal-600" /> Simple View
              </Link>

              <div className="relative focus-within:ring-2 focus-within:ring-teal-500 flex items-center gap-1 border border-[var(--border-subtle)] rounded-lg px-2 py-1 bg-[var(--bg-surface-muted)]">
                <Globe className="hidden lg:block h-3.5 w-3.5 text-[var(--text-muted)]" />
                <span aria-hidden="true" className="text-xs uppercase lg:hidden">{lang}</span>
                <select
                  aria-label="Language Selector"
                  value={lang}
                  onChange={(e) => setLang(e.target.value as LangCode)}
                  className="bg-transparent text-xs font-medium focus:outline-none absolute inset-0 w-full opacity-0 lg:static lg:opacity-100 lg:max-w-[150px]"
                >
                  {SUPPORTED_LANG_CODES.map((code) => (
                    <option key={code} value={code}>
                      {LANGUAGE_LABELS[code]}
                    </option>
                  ))}
                </select>
              </div>

              <button
                aria-label="Toggle Theme"
                onClick={() => setTheme(theme === "light" ? "dark" : "light")}
                className="p-2 rounded-lg border border-[var(--border-subtle)] hover:bg-slate-100 dark:hover:bg-navy-900"
              >
                {theme === "light" ? <Moon className="h-4 w-4" /> : <Sun className="h-4 w-4" />}
              </button>

              {user && !landing && <details className="hidden lg:block relative">
                <summary className="cursor-pointer list-none rounded-full bg-[var(--bg-surface-muted)] border border-[var(--border-subtle)] w-9 h-9 flex items-center justify-center" aria-label="Account menu">{user.full_name.slice(0,1)}</summary>
                <div className="absolute end-0 top-11 card-surface p-4 w-56 grid gap-3 text-sm shadow-lg">
                  <span className="truncate">{user.full_name}</span><Link href="/settings">{t(lang,"nav_settings")}</Link>
                  <button className="text-start" onClick={async()=>{await logout();router.push("/")}}>{t(lang,"logout")}</button>
                </div>
              </details>}
              {!user && landing && <Link className="hidden lg:block px-2 text-sm whitespace-nowrap" href="/login">{t(lang,"login")}</Link>}
            </div>
          </header>

          {mobileOpen && (
            <div className="lg:hidden border-b border-[var(--border-subtle)] bg-[var(--bg-surface)] p-3 space-y-2 max-h-[75vh] overflow-y-auto">
              <button className="sm:hidden text-sm mb-3" onClick={()=>{setMobileOpen(false);setPaletteOpen(true)}}>Search workspaces</button>
              {renderSidebarNav(true)}
              {user ? (
                <button
                  onClick={async () => {
                    await logout();
                    setMobileOpen(false);
                    router.push("/");
                  }}
                  className="flex items-center gap-2 px-3 py-2 text-sm text-rose-600 font-medium"
                >
                  <LogOut className="h-4 w-4" /> {t(lang, "logout")}
                </button>
              ) : (
                <button
                  onClick={async () => {
                    setMobileOpen(false);
                    await handleDemo();
                  }}
                  className="w-full text-left px-3 py-2 text-sm text-[#0f766e] dark:text-teal-300 font-semibold"
                >
                  {t(lang, "try_demo")}
                </button>
              )}
            </div>
          )}

          <main id="main-content" className="flex-1 p-4 md:p-6 max-w-7xl w-full mx-auto">
            {children}
          </main>

          <footer className="border-t border-[var(--border-subtle)] bg-[var(--bg-surface)] px-6 py-4 text-xs text-[var(--text-muted)] flex flex-col sm:flex-row justify-between gap-2">
            <span>JanSeva AI v6.0.0-rc2 — Intelligent Citizen &amp; Business Operating Platform</span>
            <span>Not an official Government of India website. Confirm details on official .gov.in portals.</span>
          </footer>
        </div>
      </div>

      <CommandPalette open={paletteOpen} onClose={() => setPaletteOpen(false)} />
    </div>
  );
}
