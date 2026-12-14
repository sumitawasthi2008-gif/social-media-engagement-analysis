import { useEffect, useState } from 'react';
import { CheckCircle2, FileWarning } from 'lucide-react';
import { ErrorState } from '../components/ErrorState';
import { KpiCard } from '../components/KpiCard';
import { LoadingState } from '../components/LoadingState';
import { api } from '../services/api';
import type { DataQualityReport } from '../types/engagement';

export function DataQualityPage({ datasetVersion }: { datasetVersion: string }) {
  const [dq, setDq] = useState<DataQualityReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      setDq(await api.getDataQuality());
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load data quality report.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, [datasetVersion]);

  if (loading) return <LoadingState message="Auditing data quality & cleaning log..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!dq) return null;

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <KpiCard
          title="Quality Status"
          value={dq.status}
          subtitle={`Batch ${dq.batch_id} • ${dq.date_range}`}
          accent={dq.status === 'PASS' ? 'emerald' : 'amber'}
          icon={<FileWarning className="h-4 w-4 text-amber-600" />}
        />
        <KpiCard
          title="Raw → Clean Rows"
          value={`${dq.rows_before_cleaning.toLocaleString()} → ${dq.rows_after_cleaning.toLocaleString()}`}
          subtitle={`${dq.active_posts_count.toLocaleString()} active posts`}
          accent="navy"
        />
        <KpiCard
          title="Duplicates & Invalid"
          value={dq.exact_duplicate_rows + dq.duplicate_post_ids + dq.negative_metrics_rows + dq.invalid_timestamps_rows}
          subtitle={`${dq.exact_duplicate_rows} exact dups • ${dq.negative_metrics_rows} negative • ${dq.invalid_timestamps_rows} bad dates`}
          accent="rose"
        />
        <KpiCard
          title="Key Edge Cases"
          value={`${dq.zero_view_posts} / ${dq.deleted_posts_count} / ${dq.viral_outlier_posts}`}
          subtitle="Zero-View / Deleted / Viral Outlier"
          accent="indigo"
        />
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900">Data Quality Audit Checks</h3>
          <div className="mt-4 overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
              <thead className="bg-slate-50 font-semibold text-slate-600">
                <tr>
                  <th className="px-3 py-2">Check</th>
                  <th className="px-3 py-2 text-right">Count</th>
                  <th className="px-3 py-2">Detail</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {dq.checks.map((c) => (
                  <tr key={c.check}>
                    <td className="px-3 py-2 font-semibold text-slate-900">{c.check}</td>
                    <td className="px-3 py-2 text-right font-mono font-bold text-navy-700">{c.result}</td>
                    <td className="px-3 py-2 text-slate-600">{c.detail}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900">Python Cleaning Operations Log</h3>
          <ul className="mt-4 space-y-2.5 text-xs text-slate-700">
            {dq.cleaning_operations.map((op, i) => (
              <li key={i} className="flex items-start gap-2 rounded-lg border border-slate-100 bg-slate-50 p-2.5">
                <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-emerald-600" />
                <span>{op}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
