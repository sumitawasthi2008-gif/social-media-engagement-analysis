import { useEffect, useState } from 'react';
import { Database, Download } from 'lucide-react';
import { ErrorState } from '../components/ErrorState';
import { LoadingState } from '../components/LoadingState';
import { api } from '../services/api';
import type { SqlAnalyticsResponse } from '../types/engagement';

export function SqlAnalyticsPage({ datasetVersion }: { datasetVersion: string }) {
  const [data, setData] = useState<SqlAnalyticsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      setData(await api.getSqlAnalytics());
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load SQL analytics.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, [datasetVersion]);

  if (loading) return <LoadingState message="Executing Star Schema SQL views..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!data) return null;

  return (
    <div className="space-y-6">
      {/* Execution Banner & Exports */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-navy-700 text-white">
            <Database className="h-5 w-5" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-slate-900">{data.execution_mode}</h3>
            <p className="text-xs text-slate-500">
              Star Schema: FACT_POSTS joined to DIM_TIME, DIM_PLATFORM, DIM_CONTENT_TYPE, DIM_ENGAGEMENT_TIER, DIM_INGESTION_BATCH
            </p>
          </div>
        </div>

        <div className="flex flex-wrap gap-2">
          <a
            href={api.getExportUrl('powerbi')}
            className="inline-flex items-center gap-1.5 rounded-lg bg-amber-500 px-3 py-2 text-xs font-bold text-white hover:bg-amber-600"
          >
            <Download className="h-3.5 w-3.5" /> Power BI CSV
          </a>
          <a
            href={api.getExportUrl('cleaned')}
            className="inline-flex items-center gap-1.5 rounded-lg bg-navy-700 px-3 py-2 text-xs font-bold text-white hover:bg-navy-800"
          >
            <Download className="h-3.5 w-3.5" /> Cleaned CSV
          </a>
          <a
            href={api.getExportUrl('verification')}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-bold text-slate-700 hover:bg-slate-50"
          >
            <Download className="h-3.5 w-3.5" /> 10-Post Sheet
          </a>
        </div>
      </div>

      {/* Top Posting Slots via SQL DENSE_RANK */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900">VW_BEST_POSTING_TIME (Top 12 Slots via DENSE_RANK)</h3>
          <div className="mt-4 overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
              <thead className="bg-slate-50 font-semibold text-slate-600">
                <tr>
                  <th className="px-3 py-2">Rank</th>
                  <th className="px-3 py-2">Day</th>
                  <th className="px-3 py-2">Hour</th>
                  <th className="px-3 py-2 text-right">Posts</th>
                  <th className="px-3 py-2 text-right">Avg ER (%)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data.top_posting_slots.map((r, i) => (
                  <tr key={i}>
                    <td className="px-3 py-2 font-bold text-navy-700">#{r.slot_rank}</td>
                    <td className="px-3 py-2 font-semibold">{r.post_day_name}</td>
                    <td className="px-3 py-2">{String(r.post_hour).padStart(2, '0')}:00</td>
                    <td className="px-3 py-2 text-right tabular-nums">{r.total_posts}</td>
                    <td className="px-3 py-2 text-right font-bold text-emerald-700">{Number(r.avg_er_pct).toFixed(2)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Edge Cases & Outlier Impact */}
        <div className="space-y-6">
          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
            <h3 className="text-sm font-bold text-slate-900">VW_EDGE_CASES_AUDIT</h3>
            <div className="mt-3 overflow-x-auto">
              <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
                <thead className="bg-slate-50 font-semibold text-slate-600">
                  <tr>
                    <th className="px-3 py-2">Cohort</th>
                    <th className="px-3 py-2 text-right">Posts</th>
                    <th className="px-3 py-2 text-right">Avg Views</th>
                    <th className="px-3 py-2 text-right">Avg ER (%)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {data.edge_cases_audit.map((r, i) => (
                    <tr key={i}>
                      <td className="px-3 py-2 font-semibold">{r.edge_case_category}</td>
                      <td className="px-3 py-2 text-right tabular-nums">{Number(r.post_count).toLocaleString()}</td>
                      <td className="px-3 py-2 text-right tabular-nums">{Number(r.avg_views).toLocaleString()}</td>
                      <td className="px-3 py-2 text-right font-bold">{Number(r.avg_er_pct).toFixed(2)}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
            <h3 className="text-sm font-bold text-slate-900">VW_VIRAL_OUTLIER_IMPACT</h3>
            <div className="mt-3 overflow-x-auto">
              <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
                <thead className="bg-slate-50 font-semibold text-slate-600">
                  <tr>
                    <th className="px-3 py-2">Cohort</th>
                    <th className="px-3 py-2 text-right">Posts</th>
                    <th className="px-3 py-2 text-right">Total Views</th>
                    <th className="px-3 py-2 text-right">Avg ER (%)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {data.outlier_impact.map((r, i) => (
                    <tr key={i}>
                      <td className="px-3 py-2 font-semibold">{r.cohort}</td>
                      <td className="px-3 py-2 text-right tabular-nums">{Number(r.post_count).toLocaleString()}</td>
                      <td className="px-3 py-2 text-right tabular-nums">{Number(r.total_views).toLocaleString()}</td>
                      <td className="px-3 py-2 text-right font-bold text-navy-700">{Number(r.avg_er_pct).toFixed(2)}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
