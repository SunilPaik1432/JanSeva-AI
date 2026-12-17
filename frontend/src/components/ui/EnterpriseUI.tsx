import React from "react";

export type ButtonVariant = "primary" | "secondary" | "teal" | "ghost" | "danger";

export function Button({
  variant = "primary",
  className = "",
  children,
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: ButtonVariant;
}) {
  const variantCls: Record<ButtonVariant, string> = {
    primary: "btn-primary px-4 py-2 text-sm inline-flex items-center justify-center gap-2 disabled:opacity-50",
    secondary: "btn-secondary px-4 py-2 text-sm inline-flex items-center justify-center gap-2 disabled:opacity-50",
    teal: "bg-[#0f766e] hover:bg-[#115e59] text-white font-semibold rounded-lg px-4 py-2 text-sm inline-flex items-center justify-center gap-2 disabled:opacity-50 transition-colors",
    ghost: "hover:bg-[var(--bg-surface-muted)] text-[var(--text-primary)] font-medium rounded-lg px-3 py-1.5 text-sm inline-flex items-center justify-center gap-2 disabled:opacity-50 transition-colors",
    danger: "bg-[#be123c] hover:bg-[#9f1239] text-white font-semibold rounded-lg px-4 py-2 text-sm inline-flex items-center justify-center gap-2 disabled:opacity-50 transition-colors",
  };
  return (
    <button className={`${variantCls[variant]} ${className}`} {...props}>
      {children}
    </button>
  );
}

export function Card({
  variant = "default",
  className = "",
  children,
}: {
  variant?: "default" | "elevated" | "muted";
  className?: string;
  children: React.ReactNode;
}) {
  const cls =
    variant === "elevated"
      ? "card-surface-elevated p-5"
      : variant === "muted"
      ? "rounded-xl bg-[var(--bg-surface-muted)] border border-[var(--border-subtle)] p-5 text-[var(--text-primary)]"
      : "card-surface p-5";
  return <div className={`${cls} ${className}`}>{children}</div>;
}

export function PageHeader({
  title,
  subtitle,
  icon: Icon,
  badge,
  actions,
}: {
  title: string;
  subtitle?: string;
  icon?: any;
  badge?: string;
  actions?: React.ReactNode;
}) {
  return (
    <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-3 pb-4 border-b border-[var(--border-subtle)]">
      <div className="space-y-1">
        <div className="flex items-center gap-2.5 flex-wrap">
          {Icon && (
            <span className="h-9 w-9 rounded-xl bg-teal-50 dark:bg-teal-900/40 text-teal-700 dark:text-teal-300 border border-teal-200 dark:border-teal-700/60 flex items-center justify-center shrink-0">
              <Icon className="h-5 w-5" />
            </span>
          )}
          <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-[var(--text-primary)]">{title}</h1>
          {badge && (
            <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-navy-100 dark:bg-teal-900/50 text-navy-900 dark:text-teal-200 border border-navy-200 dark:border-teal-700/50">
              {badge}
            </span>
          )}
        </div>
        {subtitle && <p className="text-sm text-[var(--text-secondary)] max-w-3xl">{subtitle}</p>}
      </div>
      {actions && <div className="flex items-center gap-2 shrink-0">{actions}</div>}
    </div>
  );
}

export function MetricTile({
  label,
  value,
  hint,
  accent = "teal",
}: {
  label: string;
  value: string | number;
  hint?: string;
  accent?: "teal" | "navy" | "amber" | "emerald";
}) {
  const accentCls =
    accent === "emerald"
      ? "text-emerald-700 dark:text-emerald-300"
      : accent === "amber"
      ? "text-amber-700 dark:text-amber-300"
      : accent === "navy"
      ? "text-[var(--text-primary)]"
      : "text-teal-700 dark:text-teal-300";
  return (
    <div className="card-surface p-4 flex flex-col justify-between gap-1">
      <span className="text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">{label}</span>
      <span className={`text-2xl font-bold tabular-nums ${accentCls}`}>{value}</span>
      {hint && <span className="text-[11px] text-[var(--text-secondary)]">{hint}</span>}
    </div>
  );
}

export function InfoCallout({
  title,
  children,
  tone = "info",
}: {
  title?: string;
  children: React.ReactNode;
  tone?: "info" | "warning";
}) {
  const cls =
    tone === "warning"
      ? "bg-amber-50 dark:bg-amber-950/40 border-amber-300 dark:border-amber-700 text-amber-950 dark:text-amber-100"
      : "bg-teal-50 dark:bg-navy-900 border-teal-300 dark:border-teal-700 text-navy-950 dark:text-teal-100";
  return (
    <div className={`rounded-xl border px-4 py-3 text-xs leading-relaxed ${cls}`}>
      {title && <div className="font-bold mb-0.5">{title}</div>}
      <div>{children}</div>
    </div>
  );
}
