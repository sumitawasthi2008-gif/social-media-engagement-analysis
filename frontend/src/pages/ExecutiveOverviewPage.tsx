import {
  Activity,
  Award,
  BarChart3,
  Clock,
  Eye,
  Flame,
  Info,
  ShieldAlert,
  TrendingUp,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { KpiCard } from '../components/KpiCard';
import type { EngagementPatternsResponse, ExecutiveSummary } from '../types/engagement';

interface Props {
  summary: ExecutiveSummary;
  patterns: EngagementPatternsResponse;
}

const TIER_COLORS: Record<string, string> = {
  Low: '#64748B',
  Average: '#0284C7',
  High: '#059669',
  Viral: '#DC2626',
  'Zero-View': '#D97706',
};

export function ExecutiveOverviewPage({ summary, patterns }: Props) {
  return (
    <div className="space-y-6">
      {/* 8 Executive KPI Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <KpiCard
          title="Active Posts"
          value={summary.total_active_posts.toLocaleString()}
          subtitle={`Excluded ${summary.deleted_posts_excluded} deleted • ${summary.zero_view_posts} zero-view guarded`}
          accent="navy"
          icon={<Activity className="h-4 w-4 text-navy-700" />}
        />
        <KpiCard
          title="Total Views"
          value={summary.total_views.toLocaleString()}
          subtitle={`${summary.total_engagements.toLocaleString()} total interactions`}
          accent="indigo"
          icon={<Eye className="h-4 w-4 text-indigo-600" />}
        />
        <KpiCard
          title="Avg Engagement Rate"
          value={`${summary.avg_engagement_rate_pct.toFixed(2)}%`}
          subtitle={`Median: ${summary.median_engagement_rate_pct.toFixed(2)}% • Weighted: ${summary.weighted_avg_engagement_rate_pct.toFixed(2)}%`}
          accent="emerald"
          icon={<TrendingUp className="h-4 w-4 text-emerald-600" />}
        />
        <KpiCard
          title="Viral Outlier Posts"
          value={summary.viral_outlier_posts}
          subtitle={`${summary.outlier_impact.viral_views_share_pct.toFixed(1)}% of all views • Mean w/o outliers: ${summary.outlier_impact.without_outliers_mean_er_pct.toFixed(2)}%`}
          accent="rose"
          icon={<Flame className="h-4 w-4 text-rose-600" />}
        />
        <KpiCard
          title="Best Posting Day"
          value={summary.best_posting_day}
          subtitle={`Avg Engagement Rate: ${summary.best_posting_day_er_pct.toFixed(2)}%`}
          accent="navy"
          icon={<BarChart3 className="h-4 w-4 text-navy-700" />}
        />
        <KpiCard
          title="Best Posting Hour"
          value={summary.best_posting_hour_label}
          subtitle={`Peak Hour Avg ER: ${summary.best_posting_hour_er_pct.toFixed(2)}%`}
          accent="amber"
          icon={<Clock className="h-4 w-4 text-amber-600" />}
        />
        <KpiCard
          title="Top Content Type"
          value={summary.top_content_type}
          subtitle={`Ranked #1 at ${summary.top_content_type_er_pct.toFixed(2)}% Avg ER`}
          accent="emerald"
          icon={<Award className="h-4 w-4 text-emerald-600" />}
        />
        <KpiCard
          title="Top Platform"
          value={summary.top_platform}
          subtitle={`Optimal Slot: ${summary.best_day_hour_slot}`}
          accent="slate"
          icon={<ShieldAlert className="h-4 w-4 text-slate-600" />}
        />
      </div>

      {/* Documented Formula & Automated Insights Summary */}
      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
          <div className="flex items-center gap-2">
            <Info className="h-4 w-4 text-navy-700" />
            <h2 className="text-sm font-bold uppercase tracking-wider text-slate-800">
              Automated Engagement Insights &amp; Formula
            </h2>
          </div>
          <code className="rounded-md bg-slate-100 px-2.5 py-1 text-[11px] font-semibold text-navy-800">
            ER (%) = ((Likes + Comments + Shares) / Views) × 100
          </code>
        </div>
        <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-2 lg:grid-cols-3">
          {[
            ['Volume & Reach', summary.insights.volume_and_reach_insight],
            ['Best Posting Day & Hour', summary.insights.best_posting_time_insight],
            ['Content Type Ranking', summary.insights.content_type_ranking_insight],
            ['Viral Outlier Impact', summary.insights.viral_outlier_insight],
            ['Platform Efficiency', summary.insights.platform_insight],
            ['Data Quality Audit', summary.insights.data_quality_insight],
          ].map(([label, text]) => (
            <div key={label} className="rounded-lg border border-slate-200 bg-slate-50 p-3.5">
              <p className="text-xs font-bold uppercase text-navy-700">{label}</p>
              <p className="mt-1.5 text-xs leading-relaxed text-slate-700">{text}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Charts Row 1: Posting Hour & Content Type Ranking */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900">Engagement Rate by Posting Hour (00–23)</h3>
          <p className="text-xs text-slate-500">Identifies prime audience hours across active non-zero posts</p>
          <div className="mt-4 h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={patterns.by_hour}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="post_hour" tick={{ fontSize: 11 }} tickFormatter={(h) => `${h}h`} />
                <YAxis tick={{ fontSize: 11 }} unit="%" />
                <Tooltip formatter={(val: number) => `${val}%`} labelFormatter={(h) => `Hour ${h}:00`} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Line
                  type="monotone"
                  dataKey="avg_er_pct"
                  name="Avg Engagement Rate (%)"
                  stroke="#1E3A5F"
                  strokeWidth={2.5}
                  dot={{ r: 3 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900">Top Content Types Ranked by Avg Engagement Rate</h3>
          <p className="text-xs text-slate-500">Comparing average ER (%) across content formats</p>
          <div className="mt-4 h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={patterns.by_content_type} layout="vertical" margin={{ left: 25 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis type="number" tick={{ fontSize: 11 }} unit="%" />
                <YAxis type="category" dataKey="content_type" width={145} tick={{ fontSize: 11 }} />
                <Tooltip formatter={(val: number) => `${val}%`} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Bar dataKey="avg_er_pct" name="Avg ER (%)" fill="#059669" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Charts Row 2: Posting Day, Engagement Tiers, Platform Comparison */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900">Engagement Rate by Day of Week</h3>
          <p className="text-xs text-slate-500">Best Day: {summary.best_posting_day}</p>
          <div className="mt-4 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={patterns.by_day}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="post_day_name" tick={{ fontSize: 10 }} tickFormatter={(d) => d.slice(0, 3)} />
                <YAxis tick={{ fontSize: 11 }} unit="%" />
                <Tooltip formatter={(val: number) => `${val}%`} />
                <Bar dataKey="avg_er_pct" name="Avg ER (%)" fill="#1E3A5F" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900">Engagement Tier Distribution</h3>
          <p className="text-xs text-slate-500">Low / Average / High / Viral / Zero-View breakdown</p>
          <div className="mt-4 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={patterns.tier_distribution}
                  dataKey="post_count"
                  nameKey="engagement_tier"
                  cx="50%"
                  cy="50%"
                  innerRadius={48}
                  outerRadius={80}
                  paddingAngle={2}
                >
                  {patterns.tier_distribution.map((entry) => (
                    <Cell key={entry.engagement_tier} fill={TIER_COLORS[entry.engagement_tier] || '#1E3A5F'} />
                  ))}
                </Pie>
                <Tooltip formatter={(v: number) => v.toLocaleString()} />
                <Legend wrapperStyle={{ fontSize: 11 }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900">Platform Avg Engagement Rate</h3>
          <p className="text-xs text-slate-500">Multi-platform benchmark across published posts</p>
          <div className="mt-4 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={patterns.by_platform}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="platform" tick={{ fontSize: 10 }} />
                <YAxis tick={{ fontSize: 11 }} unit="%" />
                <Tooltip formatter={(val: number) => `${val}%`} />
                <Bar dataKey="avg_er_pct" name="Avg ER (%)" fill="#4F46E5" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}
