import { useEffect, useState } from 'react';
import { SlidersHorizontal, X } from 'lucide-react';
import type { ExecutiveSummary } from '../types/engagement';

interface Props {
  open: boolean;
  summary: ExecutiveSummary;
  submitting: boolean;
  onClose: () => void;
  onApply: (payload: {
    include_viral_outliers: boolean;
    iqr_multiplier: number;
    robust_z_threshold: number;
    viral_er_min_pct: number;
  }) => void;
}

export function OutlierConfigModal({ open, summary, submitting, onClose, onApply }: Props) {
  const params = summary.active_params as Record<string, unknown>;
  const [includeOutliers, setIncludeOutliers] = useState(Boolean(params.include_viral_outliers ?? true));
  const [iqrMult, setIqrMult] = useState(Number(params.iqr_multiplier ?? 1.5));
  const [zThresh, setZThresh] = useState(Number(params.robust_z_threshold ?? 3.5));
  const [viralErMin, setViralErMin] = useState(Number(params.viral_er_min_pct ?? 10.0));

  useEffect(() => {
    setIncludeOutliers(Boolean(params.include_viral_outliers ?? true));
    setIqrMult(Number(params.iqr_multiplier ?? 1.5));
    setZThresh(Number(params.robust_z_threshold ?? 3.5));
    setViralErMin(Number(params.viral_er_min_pct ?? 10.0));
  }, [params, open]);

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
      <div className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white shadow-xl">
        <div className="flex items-center justify-between border-b border-slate-100 px-6 py-4">
          <div className="flex items-center gap-2">
            <SlidersHorizontal className="h-4 w-4 text-navy-700" />
            <h3 className="text-sm font-bold text-slate-900">Viral Outlier & KPI Sensitivity Controls</h3>
          </div>
          <button onClick={onClose} className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-600">
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="space-y-4 px-6 py-5 text-xs">
          <label className="flex items-center justify-between rounded-xl border border-slate-200 bg-slate-50 p-3">
            <div>
              <div className="font-semibold text-slate-900">Include Viral Outliers in KPIs</div>
              <div className="text-slate-500">Toggle off to inspect baseline content without mega-viral skew</div>
            </div>
            <input
              type="checkbox"
              checked={includeOutliers}
              onChange={(e) => setIncludeOutliers(e.target.checked)}
              className="h-4 w-4 accent-navy-700"
            />
          </label>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <label className="block">
              <span className="font-semibold text-slate-700">IQR Multiplier</span>
              <input
                type="number"
                step="0.25"
                min="1"
                max="5"
                value={iqrMult}
                onChange={(e) => setIqrMult(Number(e.target.value))}
                className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-1.5 text-slate-900"
              />
            </label>
            <label className="block">
              <span className="font-semibold text-slate-700">Robust Z Threshold</span>
              <input
                type="number"
                step="0.5"
                min="2"
                max="8"
                value={zThresh}
                onChange={(e) => setZThresh(Number(e.target.value))}
                className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-1.5 text-slate-900"
              />
            </label>
            <label className="block">
              <span className="font-semibold text-slate-700">Viral ER Min (%)</span>
              <input
                type="number"
                step="0.5"
                min="3"
                max="50"
                value={viralErMin}
                onChange={(e) => setViralErMin(Number(e.target.value))}
                className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-1.5 text-slate-900"
              />
            </label>
          </div>
        </div>

        <div className="flex justify-end gap-2 border-t border-slate-100 px-6 py-4">
          <button
            onClick={onClose}
            className="rounded-lg border border-slate-300 px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
          >
            Cancel
          </button>
          <button
            disabled={submitting}
            onClick={() =>
              onApply({
                include_viral_outliers: includeOutliers,
                iqr_multiplier: iqrMult,
                robust_z_threshold: zThresh,
                viral_er_min_pct: viralErMin,
              })
            }
            className="rounded-lg bg-navy-700 px-4 py-2 text-xs font-semibold text-white hover:bg-navy-800 disabled:opacity-50"
          >
            {submitting ? 'Recomputing...' : 'Apply & Recompute'}
          </button>
        </div>
      </div>
    </div>
  );
}
