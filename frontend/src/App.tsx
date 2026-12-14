import {
  Activity,
  BarChart3,
  CheckSquare,
  Database,
  FileCheck2,
  RefreshCw,
  Search,
  SlidersHorizontal,
  TrendingUp,
  Upload,
} from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { ErrorState } from './components/ErrorState';
import { LoadingState } from './components/LoadingState';
import { OutlierConfigModal } from './components/OutlierConfigModal';
import { DataQualityPage } from './pages/DataQualityPage';
import { EngagementPatternsPage } from './pages/EngagementPatternsPage';
import { ExecutiveOverviewPage } from './pages/ExecutiveOverviewPage';
import { FormulaVerificationPage } from './pages/FormulaVerificationPage';
import { PostExplorerPage } from './pages/PostExplorerPage';
import { SqlAnalyticsPage } from './pages/SqlAnalyticsPage';
import { api } from './services/api';
import type { EngagementPatternsResponse, ExecutiveSummary } from './types/engagement';

type TabKey = 'overview' | 'posts' | 'patterns' | 'verification' | 'quality' | 'sql';

const NAV_ITEMS: Array<{ key: TabKey; label: string; icon: typeof Activity }> = [
  { key: 'overview', label: 'Executive Overview', icon: Activity },
  { key: 'posts', label: 'Post Explorer', icon: Search },
  { key: 'patterns', label: 'Day/Hour & Content', icon: BarChart3 },
  { key: 'verification', label: '10-Post Verification', icon: CheckSquare },
  { key: 'quality', label: 'Data Quality', icon: FileCheck2 },
  { key: 'sql', label: 'SQL Star Schema', icon: Database },
];

export default function App() {
  const [activeTab, setActiveTab] = useState<TabKey>('overview');
  const [summary, setSummary] = useState<ExecutiveSummary | null>(null);
  const [patterns, setPatterns] = useState<EngagementPatternsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [busyMessage, setBusyMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [dataSourceMode, setDataSourceMode] = useState<'demo' | 'uploaded'>('demo');
  const [configModalOpen, setConfigModalOpen] = useState(false);

  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const loadCoreData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [sumRes, patRes] = await Promise.all([api.getSummary(), api.getEngagementPatterns()]);
      setSummary(sumRes);
      setPatterns(patRes);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to reach Social Media Engagement API.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadCoreData();
  }, []);

  const handleLoadDemo = async () => {
    setBusyMessage('Loading Demo Social Media Dataset...');
    setError(null);
    try {
      await api.reprocessPipeline({ source: 'demo' });
      setDataSourceMode('demo');
      await loadCoreData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load demo dataset.');
    } finally {
      setBusyMessage(null);
    }
  };

  const handleCsvUpload = async (file: File) => {
    setBusyMessage(`Validating & cleaning ${file.name}...`);
    setError(null);
    try {
      await api.uploadCsv(file);
      setDataSourceMode('uploaded');
      await loadCoreData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'CSV upload failed.');
    } finally {
      setBusyMessage(null);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const handleApplyControls = async (payload: {
    include_viral_outliers: boolean;
    iqr_multiplier: number;
    robust_z_threshold: number;
    viral_er_min_pct: number;
  }) => {
    setBusyMessage('Recomputing viral outlier flags & SQL star schema...');
    setError(null);
    try {
      await api.reprocessPipeline({ source: dataSourceMode, ...payload });
      setConfigModalOpen(false);
      await loadCoreData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to reprocess pipeline.');
    } finally {
      setBusyMessage(null);
    }
  };

  const datasetVersion = summary?.batch_id || 'init';

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="sticky top-0 z-30 border-b border-slate-200 bg-navy-900 text-white shadow-sm">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-4 py-3 sm:px-6">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-emerald-600 font-bold text-white shadow">
              <TrendingUp className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-sm font-bold tracking-tight sm:text-base">
                Social Media Engagement Analysis
              </h1>
              <p className="text-[11px] text-slate-300">
                Project 24 • Python Cleaning • Oracle/SQLite Star Schema • Viral Outlier Analytics
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {summary && (
              <span className="hidden rounded-md border border-slate-700 bg-navy-800 px-2.5 py-1 text-[11px] text-slate-200 xl:inline-block">
                Dataset: <strong>{summary.dataset_name}</strong> ({summary.total_active_posts.toLocaleString()} active)
              </span>
            )}

            <input
              ref={fileInputRef}
              type="file"
              accept=".csv"
              className="hidden"
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) void handleCsvUpload(file);
              }}
            />
            <button
              onClick={() => fileInputRef.current?.click()}
              disabled={Boolean(busyMessage)}
              className="inline-flex items-center gap-1.5 rounded-md border border-slate-600 bg-navy-800 px-3 py-1.5 text-xs font-semibold text-white hover:bg-navy-700 disabled:opacity-50"
            >
              <Upload className="h-3.5 w-3.5" /> Upload CSV
            </button>

            <button
              onClick={() => void handleLoadDemo()}
              disabled={Boolean(busyMessage)}
              className="inline-flex items-center gap-1.5 rounded-md border border-slate-600 bg-navy-800 px-3 py-1.5 text-xs font-semibold text-white hover:bg-navy-700 disabled:opacity-50"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${busyMessage ? 'animate-spin' : ''}`} /> Reload Demo
            </button>

            {summary && (
              <button
                onClick={() => setConfigModalOpen(true)}
                className="inline-flex items-center gap-1.5 rounded-md bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700"
              >
                <SlidersHorizontal className="h-3.5 w-3.5" /> Outlier Controls
              </button>
            )}
          </div>
        </div>

        <div className="border-t border-slate-800 bg-navy-800/70">
          <nav className="mx-auto flex max-w-7xl gap-1 overflow-x-auto px-4 sm:px-6" aria-label="Dashboard sections">
            {NAV_ITEMS.map(({ key, label, icon: Icon }) => {
              const active = activeTab === key;
              return (
                <button
                  key={key}
                  onClick={() => setActiveTab(key)}
                  className={`flex shrink-0 items-center gap-2 border-b-2 px-3.5 py-2.5 text-xs font-semibold transition-colors ${
                    active
                      ? 'border-emerald-400 text-white'
                      : 'border-transparent text-slate-300 hover:border-slate-500 hover:text-white'
                  }`}
                >
                  <Icon className="h-3.5 w-3.5" />
                  {label}
                </button>
              );
            })}
          </nav>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-4 py-6 sm:px-6">
        {busyMessage && (
          <div className="mb-4 rounded-lg border border-blue-200 bg-blue-50 px-4 py-2.5 text-xs font-semibold text-blue-900">
            {busyMessage}
          </div>
        )}

        {error && (
          <div className="mb-4">
            <ErrorState message={error} onRetry={loadCoreData} />
          </div>
        )}

        {loading ? (
          <LoadingState message="Initializing social engagement star-schema warehouse..." />
        ) : (
          summary &&
          patterns && (
            <>
              {activeTab === 'overview' && <ExecutiveOverviewPage summary={summary} patterns={patterns} />}
              {activeTab === 'posts' && <PostExplorerPage datasetVersion={datasetVersion} />}
              {activeTab === 'patterns' && <EngagementPatternsPage datasetVersion={datasetVersion} />}
              {activeTab === 'verification' && (
                <FormulaVerificationPage summary={summary} datasetVersion={datasetVersion} />
              )}
              {activeTab === 'quality' && <DataQualityPage datasetVersion={datasetVersion} />}
              {activeTab === 'sql' && <SqlAnalyticsPage datasetVersion={datasetVersion} />}
            </>
          )
        )}
      </main>

      <footer className="border-t border-slate-200 bg-white py-4 text-center text-[11px] text-slate-500">
        Social Media Engagement Analysis System (Project 24) • {summary?.db_mode || 'SQLite Analytical Engine'}
      </footer>

      {summary && (
        <OutlierConfigModal
          open={configModalOpen}
          summary={summary}
          submitting={Boolean(busyMessage)}
          onClose={() => setConfigModalOpen(false)}
          onApply={handleApplyControls}
        />
      )}
    </div>
  );
}
