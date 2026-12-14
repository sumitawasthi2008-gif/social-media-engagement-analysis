import type { ReactNode } from 'react';

interface KpiCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  accent?: 'navy' | 'emerald' | 'amber' | 'rose' | 'indigo' | 'slate';
  icon?: ReactNode;
}

const ACCENT_MAP: Record<NonNullable<KpiCardProps['accent']>, string> = {
  navy: 'border-t-4 border-t-navy-700',
  emerald: 'border-t-4 border-t-emerald-600',
  amber: 'border-t-4 border-t-amber-500',
  rose: 'border-t-4 border-t-rose-600',
  indigo: 'border-t-4 border-t-indigo-600',
  slate: 'border-t-4 border-t-slate-500',
};

export function KpiCard({ title, value, subtitle, accent = 'navy', icon }: KpiCardProps) {
  return (
    <div className={`rounded-xl border border-slate-200 bg-white p-4 shadow-sm ${ACCENT_MAP[accent]}`}>
      <div className="flex items-center justify-between">
        <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500">{title}</span>
        {icon}
      </div>
      <div className="mt-2 text-2xl font-bold tracking-tight text-slate-900 tabular-nums">{value}</div>
      {subtitle && <p className="mt-1 text-xs text-slate-500">{subtitle}</p>}
    </div>
  );
}
