// Paste into Power BI Desktop -> Home -> Transform Data -> New Source -> Blank Query -> Advanced Editor
let
    Source = Csv.Document(
        File.Contents("C:\Users\sumit\hcl datanalyst\powerbi\powerbi_export.csv"),
        [Delimiter=",", Columns=37, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"post_id", type text},
            {"platform", type text},
            {"channel_name", type text},
            {"content_type", type text},
            {"category", type text},
            {"title", type text},
            {"published_at_iso", type datetime},
            {"post_date", type date},
            {"post_year", Int64.Type},
            {"post_month", Int64.Type},
            {"post_day_num", Int64.Type},
            {"post_day_name", type text},
            {"post_hour", Int64.Type},
            {"time_bucket", type text},
            {"is_weekend", Int64.Type},
            {"is_prime_time", Int64.Type},
            {"status", type text},
            {"duration_seconds", Int64.Type},
            {"views", Int64.Type},
            {"reach", Int64.Type},
            {"likes", Int64.Type},
            {"comments", Int64.Type},
            {"shares", Int64.Type},
            {"total_engagements", Int64.Type},
            {"engagement_rate_pct", type number},
            {"er_by_reach_pct", type number},
            {"weighted_engagement_score", type number},
            {"engagement_tier", type text},
            {"is_zero_views", Int64.Type},
            {"is_deleted", Int64.Type},
            {"is_viral_outlier", Int64.Type},
            {"outlier_z_score", type number},
            {"outlier_reason", type text},
            {"formula_breakdown", type text},
            {"post_status_flag", type text},
            {"outlier_flag_label", type text},
            {"zero_views_label", type text}
        }
    )
in
    ChangedTypes
