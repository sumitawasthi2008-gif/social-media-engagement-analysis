import { useEffect, useState } from 'react';
import { ChevronLeft, ChevronRight, Eye, Search, X } from 'lucide-react';
import { ErrorState } from '../components/ErrorState';
import { LoadingState } from '../components/LoadingState';
import { api } from '../services/api';
import type { PaginatedPosts, PostDetail } from '../types/engagement';

export function PostExplorerPage({ datasetVersion }: { datasetVersion: string }) {
  const [data, setData] = useState<PaginatedPosts | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [platform, setPlatform] = useState('All');
  const [contentType, setContentType] = useState('All');
  const [tier, setTier] = useState('All');
  const [edgeCase, setEdgeCase] = useState('All');
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);

  const [selectedPost, setSelectedPost] = useState<PostDetail | null>(null);

  const loadPosts = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.getPosts({
        platform,
        content_type: contentType,
        engagement_tier: tier,
        edge_case: edgeCase === 'All' ? undefined : edgeCase,
        include_deleted: edgeCase === 'deleted',
        search,
        page,
        page_size: 20,
      });
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load posts.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadPosts();
  }, [datasetVersion, platform, contentType, tier, edgeCase, page]);

  const openInspector = async (postId: string) => {
    try {
      const detail = await api.getPostDetail(postId);
      setSelectedPost(detail);
    } catch {
      // ignore
    }
  };

  return (
    <div className="space-y-5">
      {/* Filter Bar */}
      <div className="grid grid-cols-1 gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-sm sm:grid-cols-2 lg:grid-cols-6">
        <div className="relative lg:col-span-2">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input
            type="text"
            placeholder="Search post_id, title, channel..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter') {
                setPage(1);
                void loadPosts();
              }
            }}
            className="w-full rounded-lg border border-slate-300 py-1.5 pl-9 pr-3 text-xs"
          />
        </div>

        <select
          value={platform}
          onChange={(e) => {
            setPlatform(e.target.value);
            setPage(1);
          }}
          className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs"
        >
          <option value="All">All Platforms</option>
          <option value="YouTube">YouTube</option>
          <option value="Instagram">Instagram</option>
          <option value="X (Twitter)">X (Twitter)</option>
          <option value="LinkedIn">LinkedIn</option>
        </select>

        <select
          value={contentType}
          onChange={(e) => {
            setContentType(e.target.value);
            setPage(1);
          }}
          className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs"
        >
          <option value="All">All Content Types</option>
          <option value="Short-Form Video">Short-Form Video</option>
          <option value="Tutorial / How-To">Tutorial / How-To</option>
          <option value="Live Stream">Live Stream</option>
          <option value="Podcast / Interview">Podcast / Interview</option>
          <option value="Carousel / Infographic">Carousel / Infographic</option>
          <option value="Community Poll / Text">Community Poll / Text</option>
        </select>

        <select
          value={tier}
          onChange={(e) => {
            setTier(e.target.value);
            setPage(1);
          }}
          className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs"
        >
          <option value="All">All Tiers</option>
          <option value="Viral">Viral</option>
          <option value="High">High</option>
          <option value="Average">Average</option>
          <option value="Low">Low</option>
          <option value="Zero-View">Zero-View</option>
        </select>

        <select
          value={edgeCase}
          onChange={(e) => {
            setEdgeCase(e.target.value);
            setPage(1);
          }}
          className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium text-navy-800"
        >
          <option value="All">Edge Case Filter: Active</option>
          <option value="viral_outlier">Viral Outlier Posts</option>
          <option value="zero_views">Zero-View Posts</option>
          <option value="deleted">Deleted Posts (Excluded)</option>
        </select>
      </div>

      {loading && <LoadingState message="Querying star-schema post records..." />}
      {error && <ErrorState message={error} onRetry={loadPosts} />}

      {!loading && !error && data && (
        <div className="rounded-xl border border-slate-200 bg-white shadow-sm">
          <div className="flex items-center justify-between border-b border-slate-100 px-5 py-3 text-xs text-slate-600">
            <span>
              Showing <strong>{data.items.length}</strong> of <strong>{data.total.toLocaleString()}</strong> matching posts
            </span>
            <div className="flex items-center gap-2">
              <button
                disabled={page <= 1}
                onClick={() => setPage((p) => p - 1)}
                className="rounded-md border border-slate-200 p-1 hover:bg-slate-50 disabled:opacity-40"
              >
                <ChevronLeft className="h-4 w-4" />
              </button>
              <span>
                Page {data.page} / {data.total_pages}
              </span>
              <button
                disabled={page >= data.total_pages}
                onClick={() => setPage((p) => p + 1)}
                className="rounded-md border border-slate-200 p-1 hover:bg-slate-50 disabled:opacity-40"
              >
                <ChevronRight className="h-4 w-4" />
              </button>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
              <thead className="bg-slate-50 font-semibold text-slate-600">
                <tr>
                  <th className="px-4 py-2.5">Post ID</th>
                  <th className="px-4 py-2.5">Platform</th>
                  <th className="px-4 py-2.5">Content Type</th>
                  <th className="px-4 py-2.5">Title</th>
                  <th className="px-4 py-2.5">Slot</th>
                  <th className="px-4 py-2.5 text-right">Views</th>
                  <th className="px-4 py-2.5 text-right">Engagements</th>
                  <th className="px-4 py-2.5 text-right">ER (%)</th>
                  <th className="px-4 py-2.5">Tier / Flag</th>
                  <th className="px-4 py-2.5">Inspect</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data.items.map((p) => (
                  <tr key={p.post_id} className="hover:bg-slate-50">
                    <td className="px-4 py-2 font-mono font-semibold text-navy-700">{p.post_id}</td>
                    <td className="px-4 py-2">{p.platform}</td>
                    <td className="px-4 py-2">{p.content_type}</td>
                    <td className="max-w-xs truncate px-4 py-2 font-medium text-slate-900">{p.title}</td>
                    <td className="px-4 py-2 text-slate-500">
                      {p.post_day_name.slice(0, 3)} {String(p.post_hour).padStart(2, '0')}:00
                    </td>
                    <td className="px-4 py-2 text-right tabular-nums">{p.views.toLocaleString()}</td>
                    <td className="px-4 py-2 text-right tabular-nums">{p.total_engagements.toLocaleString()}</td>
                    <td className="px-4 py-2 text-right font-bold tabular-nums text-emerald-700">
                      {p.engagement_rate_pct.toFixed(2)}%
                    </td>
                    <td className="px-4 py-2">
                      <span
                        className={`inline-flex rounded-full px-2 py-0.5 text-[10px] font-bold ${
                          p.is_deleted
                            ? 'bg-slate-200 text-slate-700'
                            : p.is_zero_views
                            ? 'bg-amber-100 text-amber-800'
                            : p.is_viral_outlier
                            ? 'bg-rose-100 text-rose-800'
                            : 'bg-emerald-50 text-emerald-700'
                        }`}
                      >
                        {p.is_viral_outlier ? 'Viral Outlier' : p.engagement_tier}
                      </span>
                    </td>
                    <td className="px-4 py-2">
                      <button
                        onClick={() => openInspector(p.post_id)}
                        className="inline-flex items-center gap-1 rounded-md border border-slate-200 px-2 py-1 text-[11px] font-semibold text-navy-700 hover:bg-slate-100"
                      >
                        <Eye className="h-3 w-3" /> Detail
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Post Formula Inspector Modal */}
      {selectedPost && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
          <div className="w-full max-w-xl rounded-2xl border border-slate-200 bg-white p-6 shadow-xl">
            <div className="flex items-start justify-between border-b border-slate-100 pb-3">
              <div>
                <span className="font-mono text-xs font-bold text-navy-700">{selectedPost.post_id}</span>
                <h3 className="mt-0.5 text-base font-bold text-slate-900">{selectedPost.title}</h3>
                <p className="text-xs text-slate-500">
                  {selectedPost.platform} • {selectedPost.content_type} • {selectedPost.channel_name}
                </p>
              </div>
              <button onClick={() => setSelectedPost(null)} className="rounded-lg p-1 text-slate-400 hover:bg-slate-100">
                <X className="h-4 w-4" />
              </button>
            </div>

            <div className="mt-4 grid grid-cols-2 gap-3 text-xs sm:grid-cols-4">
              <div className="rounded-lg bg-slate-50 p-3">
                <div className="text-slate-500">Views</div>
                <div className="mt-1 text-sm font-bold">{selectedPost.views.toLocaleString()}</div>
              </div>
              <div className="rounded-lg bg-slate-50 p-3">
                <div className="text-slate-500">Likes</div>
                <div className="mt-1 text-sm font-bold">{selectedPost.likes.toLocaleString()}</div>
              </div>
              <div className="rounded-lg bg-slate-50 p-3">
                <div className="text-slate-500">Comments</div>
                <div className="mt-1 text-sm font-bold">{selectedPost.comments.toLocaleString()}</div>
              </div>
              <div className="rounded-lg bg-slate-50 p-3">
                <div className="text-slate-500">Shares</div>
                <div className="mt-1 text-sm font-bold">{selectedPost.shares.toLocaleString()}</div>
              </div>
            </div>

            <div className="mt-4 space-y-2 rounded-xl border border-slate-200 bg-slate-50 p-4 text-xs">
              <div>
                <span className="font-bold text-slate-700">Formula Audit: </span>
                <code className="font-mono text-emerald-800">{selectedPost.formula_breakdown}</code>
              </div>
              <div>
                <span className="font-bold text-slate-700">ER by Reach: </span>
                <span>{selectedPost.er_by_reach_pct.toFixed(4)}%</span>
                <span className="ml-4 font-bold text-slate-700">Weighted Score: </span>
                <span>{selectedPost.weighted_engagement_score.toLocaleString()}</span>
              </div>
              <div>
                <span className="font-bold text-slate-700">Outlier Diagnostics (Z={selectedPost.outlier_z_score}): </span>
                <span>{selectedPost.outlier_reason}</span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
