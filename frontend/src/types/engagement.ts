export interface DataQualityCheckItem {
  check: string;
  result: number | string;
  detail: string;
}

export interface DataQualityReport {
  batch_id: string;
  dataset_name: string;
  status: 'PASS' | 'WARNING' | 'FAIL';
  rows_before_cleaning: number;
  rows_after_cleaning: number;
  active_posts_count: number;
  exact_duplicate_rows: number;
  duplicate_post_ids: number;
  missing_values_count: number;
  invalid_numeric_values: number;
  negative_metrics_rows: number;
  invalid_timestamps_rows: number;
  zero_view_posts: number;
  deleted_posts_count: number;
  viral_outlier_posts: number;
  normalized_text_count: number;
  column_count: number;
  date_range: string;
  checks: DataQualityCheckItem[];
  cleaning_operations: string[];
  warnings: string[];
}

export interface InsightsSummary {
  volume_and_reach_insight: string;
  best_posting_time_insight: string;
  content_type_ranking_insight: string;
  viral_outlier_insight: string;
  platform_insight: string;
  data_quality_insight: string;
}

export interface OutlierImpactComparison {
  with_outliers_mean_er_pct: number;
  without_outliers_mean_er_pct: number;
  overall_median_er_pct: number;
  with_outliers_avg_views: number;
  without_outliers_avg_views: number;
  viral_outlier_count: number;
  viral_views_share_pct: number;
}

export interface ExecutiveSummary {
  batch_id: string;
  dataset_name: string;
  db_mode: string;
  total_active_posts: number;
  total_views: number;
  total_engagements: number;
  avg_engagement_rate_pct: number;
  median_engagement_rate_pct: number;
  weighted_avg_engagement_rate_pct: number;
  zero_view_posts: number;
  deleted_posts_excluded: number;
  viral_outlier_posts: number;
  best_posting_day: string;
  best_posting_day_er_pct: number;
  best_posting_hour: number;
  best_posting_hour_label: string;
  best_posting_hour_er_pct: number;
  best_day_hour_slot: string;
  top_content_type: string;
  top_content_type_er_pct: number;
  top_platform: string;
  outlier_impact: OutlierImpactComparison;
  insights: InsightsSummary;
  active_params: Record<string, unknown>;
}

export interface PostSummaryItem {
  post_id: string;
  platform: string;
  channel_name: string;
  content_type: string;
  category: string;
  title: string;
  published_at_iso: string;
  post_day_name: string;
  post_hour: number;
  time_bucket: string;
  views: number;
  reach: number;
  likes: number;
  comments: number;
  shares: number;
  total_engagements: number;
  engagement_rate_pct: number;
  engagement_tier: 'Low' | 'Average' | 'High' | 'Viral' | 'Zero-View' | 'Deleted';
  is_zero_views: number;
  is_deleted: number;
  is_viral_outlier: number;
  outlier_z_score: number;
}

export interface PostDetail extends PostSummaryItem {
  batch_id: string;
  er_by_reach_pct: number;
  weighted_engagement_score: number;
  duration_seconds: number;
  outlier_reason: string;
  formula_breakdown: string;
}

export interface PaginatedPosts {
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  items: PostSummaryItem[];
}

export interface VerificationPostItem {
  post_id: string;
  platform: string;
  content_type: string;
  published_at: string;
  views: number;
  likes: number;
  comments: number;
  shares: number;
  expected_total_engagements: number;
  computed_total_engagements: number;
  expected_engagement_rate_pct: number;
  computed_engagement_rate_pct: number;
  formula_text: string;
  edge_case_note: string;
  matches: boolean;
}

export interface Verification10Response {
  formula_documented: string;
  total_checked: number;
  passed_count: number;
  all_matched: boolean;
  items: VerificationPostItem[];
}

export interface EngagementPatternsResponse {
  by_day: Array<{
    post_day_num: number;
    post_day_name: string;
    total_posts: number;
    total_views: number;
    total_engagements: number;
    avg_er_pct: number;
  }>;
  by_hour: Array<{
    post_hour: number;
    time_bucket: string;
    total_posts: number;
    total_views: number;
    total_engagements: number;
    avg_er_pct: number;
  }>;
  day_hour_heatmap: Array<{
    post_day_num: number;
    post_day_name: string;
    post_hour: number;
    post_count: number;
    avg_er_pct: number;
  }>;
  by_content_type: Array<{
    content_type: string;
    total_posts: number;
    total_views: number;
    avg_views: number;
    total_engagements: number;
    avg_er_pct: number;
    viral_posts: number;
    er_rank: number;
  }>;
  by_platform: Array<{
    platform: string;
    total_posts: number;
    total_views: number;
    total_engagements: number;
    avg_er_pct: number;
    viral_posts: number;
  }>;
  tier_distribution: Array<{
    engagement_tier: string;
    post_count: number;
    total_views: number;
    avg_er_pct: number;
  }>;
  monthly_trend: Array<{
    month: string;
    total_posts: number;
    total_views: number;
    total_engagements: number;
    avg_er_pct: number;
  }>;
}

export interface SqlAnalyticsResponse {
  execution_mode: string;
  summary_view: Record<string, number>;
  content_ranking: Array<Record<string, string | number>>;
  top_posting_slots: Array<Record<string, string | number>>;
  outlier_impact: Array<Record<string, string | number>>;
  edge_cases_audit: Array<Record<string, string | number>>;
  top_viral_posts: Array<Record<string, string | number>>;
}

export interface UploadResponse {
  filename: string;
  rows_detected: number;
  columns_detected: number;
  schema_valid: boolean;
  validation_messages: string[];
  summary: ExecutiveSummary;
  data_quality: DataQualityReport;
}
