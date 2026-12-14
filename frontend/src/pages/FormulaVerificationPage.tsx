import { useEffect, useState } from 'react';
import { CheckCircle2, ShieldCheck } from 'lucide-react';
import { ErrorState } from '../components/ErrorState';
import { KpiCard } from '../components/KpiCard';
import { LoadingState } from '../components/LoadingState';
import { api } from '../services/api';
import type { ExecutiveSummary, Verification10Response } from '../types/engagement';

export function FormulaVerificationPage({
  summary,
  datasetVersion,
}: {
  summary: ExecutiveSummary;
  datasetVersion: string;
}) {
  const [ver, setVer] = useState<Verification10Response | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      setVer(await api.getVerification10());
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load 10-post verification.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, [datasetVersion]);

  if (loading) return <LoadingState message="Verifying 10-post engagement rate calculations..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!ver) return null;

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <KpiCard
          title="10-Post Audit Status"
          value={`${ver.passed_count} / ${ver.total_checked} Passed`}
          subtitle={ver.all_matched ? '100% Exact Match' : 'Mismatch detected'}
          accent="emerald"
          icon={<CheckCircle2 className="h-4 w-4 text-emerald-600" />}
        />
        <KpiCard
          title="Mean ER (With Outliers)"
          value={`${summary.outlier_impact.with_outliers_mean_er_pct.toFixed(2)}%`}
          subtitle={`Avg Views: ${summary.outlier_impact.with_outliers_avg_views.toLocaleString()}`}
          accent="rose"
        />
        <KpiCard
          title="Mean ER (Without Outliers)"
          value={`${summary.outlier_impact.without_outliers_mean_er_pct.toFixed(2)}%`}
          subtitle={`Avg Views: ${summary.outlier_impact.without_outliers_avg_views.toLocaleString()}`}
          accent="navy"
        />
        <KpiCard
          title="Overall Median ER"
          value={`${summary.outlier_impact.overall_median_er_pct.toFixed(2)}%`}
          subtitle="Robust against mega-viral post skew"
          accent="indigo"
        />
      </div>

      {/* Documented Engagement Rate Formula Specification */}
      <div className="rounded-xl border border-emerald-200 bg-emerald-50/70 p-5 text-xs text-emerald-950">
        <div className="flex items-center gap-2 font-bold uppercase tracking-wider text-emerald-800">
          <ShieldCheck className="h-4 w-4" /> Documented Engagement Rate &amp; Edge-Case Formula
        </div>
        <p className="mt-2 font-mono text-sm font-bold text-slate-900">{ver.formula_documented}</p>
        <ul className="mt-2 list-disc space-y-1 pl-5 text-slate-700">
          <li>
            <strong>Zero Views Test Case:</strong> Guarded with <code>NULLIF(views, 0)</code> in Oracle SQL and{' '}
            <code>np.where(views &gt; 0, ..., 0.0)</code> in Python so <code>views = 0</code> never throws division-by-zero errors.
          </li>
          <li>
            <strong>Deleted Posts Test Case:</strong> Posts with <code>status = &apos;Deleted&apos;</code> or{' '}
            <code>[deleted]</code> marker are retained in the audit log (<code>FACT_POSTS.is_deleted = 1</code>) and excluded from active KPIs.
          </li>
          <li>
            <strong>Viral Outlier Test Case:</strong> Flagged via IQR upper fence (<code>Q3 + 3.0 × IQR</code>) and Robust MAD Z-Score (<code>&ge; 3.5</code>) so stakeholders can inspect baseline vs. viral-skewed averages.
          </li>
        </ul>
      </div>

      {/* 10-Post Manual Verification Table */}
      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h3 className="text-sm font-bold text-slate-900">10-Post Manual Verification Audit Table</h3>
        <p className="text-xs text-slate-500">
          Cross-checks Python &amp; SQL computed Engagement Rate against hand-calculated expected values (Acceptance Criterion)
        </p>

        <div className="mt-4 overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
            <thead className="bg-slate-50 font-semibold text-slate-600">
              <tr>
                <th className="px-3 py-2">Post ID</th>
                <th className="px-3 py-2">Platform / Type</th>
                <th className="px-3 py-2 text-right">Views</th>
                <th className="px-3 py-2 text-right">L / C / S</th>
                <th className="px-3 py-2 text-right">Expected ER</th>
                <th className="px-3 py-2 text-right">Computed ER</th>
                <th className="px-3 py-2">Formula Proof</th>
                <th className="px-3 py-2">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {ver.items.map((item) => (
                <tr key={item.post_id} className="hover:bg-slate-50">
                  <td className="px-3 py-2 font-mono font-bold text-navy-700">{item.post_id}</td>
                  <td className="px-3 py-2">
                    <div className="font-semibold text-slate-900">{item.platform}</div>
                    <div className="text-[11px] text-slate-500">{item.content_type}</div>
                  </td>
                  <td className="px-3 py-2 text-right tabular-nums">{item.views.toLocaleString()}</td>
                  <td className="px-3 py-2 text-right font-mono text-[11px] tabular-nums">
                    {item.likes.toLocaleString()} / {item.comments.toLocaleString()} / {item.shares.toLocaleString()}
                  </td>
                  <td className="px-3 py-2 text-right font-semibold tabular-nums">
                    {item.expected_engagement_rate_pct.toFixed(4)}%
                  </td>
                  <td className="px-3 py-2 text-right font-bold tabular-nums text-emerald-700">
                    {item.computed_engagement_rate_pct.toFixed(4)}%
                  </td>
                  <td className="px-3 py-2 font-mono text-[11px] text-slate-600">{item.formula_text}</td>
                  <td className="px-3 py-2">
                    <span
                      className={`inline-flex rounded-full px-2 py-0.5 text-[10px] font-bold ${
                        item.matches ? 'bg-emerald-100 text-emerald-800' : 'bg-rose-100 text-rose-800'
                      }`}
                    >
                      {item.matches ? 'MATCH' : 'FAIL'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
