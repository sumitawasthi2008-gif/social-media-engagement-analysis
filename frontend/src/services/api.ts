import type {
  DataQualityReport,
  EngagementPatternsResponse,
  ExecutiveSummary,
  PaginatedPosts,
  PostDetail,
  SqlAnalyticsResponse,
  UploadResponse,
  Verification10Response,
} from '../types/engagement';

const API_BASE = import.meta.env.VITE_API_BASE_URL || '';

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_BASE}${url}`, init);
  } catch {
    throw new Error(
      'Failed to reach the backend server (port 8000). Make sure uvicorn is running in PowerShell and open http://127.0.0.1:8000.'
    );
  }
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const payload = await res.json();
      if (payload?.detail) detail = String(payload.detail);
    } catch {
      // ignore non-json
    }
    throw new Error(detail);
  }
  return (await res.json()) as T;
}

export const api = {
  getSummary: () => requestJson<ExecutiveSummary>('/api/summary'),
  getDataQuality: () => requestJson<DataQualityReport>('/api/data-quality'),
  getVerification10: () => requestJson<Verification10Response>('/api/verification-10'),
  getEngagementPatterns: (params: {
    platform?: string;
    content_type?: string;
    include_viral_outliers?: boolean;
  } = {}) => {
    const qs = new URLSearchParams();
    if (params.platform && params.platform !== 'All') qs.set('platform', params.platform);
    if (params.content_type && params.content_type !== 'All') qs.set('content_type', params.content_type);
    if (params.include_viral_outliers === false) qs.set('include_viral_outliers', 'false');
    const q = qs.toString();
    return requestJson<EngagementPatternsResponse>(`/api/engagement-patterns${q ? `?${q}` : ''}`);
  },
  getSqlAnalytics: () => requestJson<SqlAnalyticsResponse>('/api/sql-analytics'),
  getPosts: (params: Record<string, string | number | boolean | undefined>) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== '' && v !== 'All') {
        qs.set(k, String(v));
      }
    });
    return requestJson<PaginatedPosts>(`/api/posts?${qs.toString()}`);
  },
  getPostDetail: (postId: string) => requestJson<PostDetail>(`/api/posts/${encodeURIComponent(postId)}`),
  uploadCsv: async (file: File): Promise<UploadResponse> => {
    const form = new FormData();
    form.append('file', file);
    return requestJson<UploadResponse>('/api/upload', { method: 'POST', body: form });
  },
  reprocessPipeline: (payload: {
    source: 'demo' | 'uploaded';
    include_viral_outliers?: boolean;
    iqr_multiplier?: number;
    robust_z_threshold?: number;
    viral_er_min_pct?: number;
  }) =>
    requestJson<{ summary: ExecutiveSummary; data_quality: DataQualityReport }>('/api/process', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  getExportUrl: (format: 'cleaned' | 'powerbi' | 'verification') =>
    `${API_BASE}/api/export?format=${format}`,
};
