import { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { ErrorState } from '../components/ErrorState';
import { LoadingState } from '../components/LoadingState';
import { api } from '../services/api';
import type { EngagementPatternsResponse } from '../types/engagement';

const DAYS_ORDER = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

function heatColor(er: number): string {
  if (er >= 7.5) return 'bg-emerald-700 text-white';
  if (er >= 6.0) return 'bg-emerald-500 text-white';
  if (er >= 4.5) return 'bg-emerald-200 text-emerald-950';
  if (er >= 3.0) return 'bg-sky-100 text-sky-900';
  return 'bg-slate-100 text-slate-600';
}

export function EngagementPatternsPage({ datasetVersion }: { datasetVersion: string }) {
  const [data, setData] = useState<EngagementPatternsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [platform, setPlatform] = useState('All');
  const [includeOutliers, setIncludeOutliers] = useState(true);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      setData(
        await api.getEngagementPatterns({
          platform,
          include_viral_outliers: includeOutliers,
        }),
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load engagement patterns.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, [datasetVersion, platform, includeOutliers]);

  if (loading) return <LoadingState message="Computing Day × Hour heatmap and content rankings..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!data) return null;

  const cellMap = new Map<string, { er: number; count: number }>();
  for (const cell of data.day_hour_heatmap) {
    cellMap.set(`${cell.post_day_name}-${cell.post_hour}`, {
      er: cell.avg_er_pct || 0,
      count: cell.post_count || 0,
    });
  }

  return (
    <div className="space-y-6">
      {/* Interactive Slicers */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <div className="flex flex-wrap items-center gap-3 text-xs">
          <span className="font-bold text-slate-700">Platform Slicer:</span>
          {['All', 'YouTube', 'Instagram', 'X (Twitter)', 'LinkedIn'].map((p) => (
            <button
              key={p}
              onClick={() => setPlatform(p)}
              className={`rounded-lg px-3 py-1.5 font-semibold transition ${
                platform === p ? 'bg-navy-700 text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
              }`}
            >
              {p}
            </button>
          ))}
        </div>
        <label className="flex items-center gap-2 text-xs font-semibold text-slate-700">
          <input
            type="checkbox"
            checked={includeOutliers}
            onChange={(e) => setIncludeOutliers(e.target.checked)}
            className="h-4 w-4 accent-navy-700"
          />
          Include Viral Outliers
        </label>
      </div>

      {/* 7 x 24 Day-by-Hour Posting Time Heatmap */}
      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h3 className="text-sm font-bold text-slate-900">Best Posting Day × Hour Heatmap (Avg Engagement Rate %)</h3>
        <p className="text-xs text-slate-500">
          Darker emerald cells highlight peak posting windows across all 7 days and 24 hours
        </p>
        <div className="mt-4 overflow-x-auto">
          <table className="min-w-full border-separate border-spacing-1 text-center text-[10px]">
            <thead>
              <tr>
                <th className="px-2 py-1 text-left font-bold text-slate-600">Day / Hour</th>
                {Array.from({ length: 24 }, (_, h) => (
                  <th key={h} className="px-1 py-1 font-semibold text-slate-500">
                    {String(h).padStart(2, '0')}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {DAYS_ORDER.map((day) => (
                <tr key={day}>
                  <td className="pr-3 text-left text-xs font-bold text-slate-700">{day.slice(0, 3)}</td>
                  {Array.from({ length: 24 }, (_, h) => {
                    const info = cellMap.get(`${day}-${h}`);
                    const er = info?.er ?? 0;
                    return (
                      <td
                        key={h}
                        title={`${day} ${h}:00 — Avg ER: ${er.toFixed(2)}% (${info?.count ?? 0} posts)`}
                        className={`rounded px-1 py-1.5 font-semibold tabular-nums ${heatColor(er)}`}
                      >
                        {info ? er.toFixed(1) : '—'}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Content Type Ranking Table */}
      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h3 className="text-sm font-bold text-slate-900">Ranked Content Types Scorecard</h3>
        <p className="text-xs text-slate-500">Ranked by SQL RANK() OVER (ORDER BY Avg Engagement Rate DESC)</p>
        <div className="mt-4 overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
            <thead className="bg-slate-50 font-semibold text-slate-600">
              <tr>
                <th className="px-3 py-2">Rank</th>
                <th className="px-3 py-2">Content Type</th>
                <th className="px-3 py-2 text-right">Posts</th>
                <th className="px-3 py-2 text-right">Total Views</th>
                <th className="px-3 py-2 text-right">Avg Views/Post</th>
                <th className="px-3 py-2 text-right">Total Engagements</th>
                <th className="px-3 py-2 text-right">Viral Outliers</th>
                <th className="px-3 py-2 text-right">Avg ER (%)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {data.by_content_type.map((ct) => (
                <tr key={ct.content_type} className="hover:bg-slate-50">
                  <td className="px-3 py-2 font-bold text-navy-700">#{ct.er_rank}</td>
                  <td className="px-3 py-2 font-semibold text-slate-900">{ct.content_type}</td>
                  <td className="px-3 py-2 text-right tabular-nums">{ct.total_posts.toLocaleString()}</td>
                  <td className="px-3 py-2 text-right tabular-nums">{ct.total_views.toLocaleString()}</td>
                  <td className="px-3 py-2 text-right tabular-nums">{ct.avg_views.toLocaleString()}</td>
                  <td className="px-3 py-2 text-right tabular-nums">{ct.total_engagements.toLocaleString()}</td>
                  <td className="px-3 py-2 text-right tabular-nums">{ct.viral_posts}</td>
                  <td className="px-3 py-2 text-right font-bold tabular-nums text-emerald-700">
                    {ct.avg_er_pct.toFixed(2)}%
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Monthly Trend & Volume vs ER */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900">Monthly Engagement Rate Trend</h3>
          <div className="mt-4 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data.monthly_trend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="month" tick={{ fontSize: 10 }} />
                <YAxis tick={{ fontSize: 11 }} unit="%" />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Line type="monotone" dataKey="avg_er_pct" name="Avg ER (%)" stroke="#059669" strokeWidth={2.5} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900">Monthly Post Volume</h3>
          <div className="mt-4 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.monthly_trend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="month" tick={{ fontSize: 10 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Bar dataKey="total_posts" name="Published Posts" fill="#1E3A5F" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}
