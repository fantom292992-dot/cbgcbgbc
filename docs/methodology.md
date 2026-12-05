# Methodology — YouTube Market Intelligence Research

**Research Anchor Date:** `2026-12-05` (verified via YouTube HTTP `Date` header `Fri, 04 Dec 2026 23:05:06 GMT` and browser clock).  
**Primary Analysis Window (30 Days):** `2026-11-05` to `2026-12-05`.  
**Secondary Trend Window (90 Days):** `2026-09-06` to `2026-12-05`.  

## 1. Anti-Bias & Data Collection Protocol
To avoid personalization bias from the user's logged-in YouTube history, subscriptions, or Ukrainian UI locale (`uk-UA`):
1. **Primary Discovery (`yt-dlp` unauthenticated queries):** All broad niche discovery queries are executed via unauthenticated `yt-dlp --js-runtimes node` against public YouTube search endpoints with explicit date filters:
   - `sp=EgQIBBAB` (Last 30 days, relevance)
   - `sp=CAMSBAgEEAE%3D` (Last 30 days, sorted by view count)
   - `sp=EgQQARgB` / Shorts queries (to sample vertical Shorts alongside long-form)
2. **Channel History Verification:** For key channels discovered in Phase 2 (especially emerging `1,000–50,000` subscriber channels and category benchmarks), public `/videos` and `/shorts` tabs are sampled (latest 15–20 uploads) to calculate channel median views and distinguish isolated viral hits from repeatable content models.
3. **vidIQ Cross-Check (Targeted URLs Only):** The browser subagent accesses the user's active vidIQ Vision (free/basic tier) extension ONLY on direct YouTube search URLs (`youtube.com/results?search_query=...`) and direct watch URLs (`youtube.com/watch?v=...`). The YouTube homepage feed is strictly excluded.

## 2. Data Provenance Taxonomy
Every numeric metric and qualitative finding is labeled with one of four provenance tags:
- `observed`: Directly returned by YouTube public metadata (`view_count`, `subscriber_count`, `upload_date`, `duration`, `like_count`, `comment_count`) or official Google documentation.
- `calculated`: Derived mathematically from observed metrics (`age_days`, `views_per_day`, `views_to_subs_ratio`, `channel_median_views`, `channel_outlier_multiplier`, `words_per_minute`).
- `third_party_vidiq`: Observed directly in the vidIQ Vision Chrome extension UI (Search Companion Keyword Score, Volume, Competition, VPH, Outlier Score, Engagement %, SEO Score). Proprietary vidIQ scores are treated as directional signals, never objective probabilities.
- `estimate`: Analytical model or assessment (RPM bands, time-to-YPP scenarios, production hour estimates, 1–10 niche criterion scores).

Unavailable metrics (e.g., hidden subscriber counts, disabled captions, uncollected VPH, private CTR/AVD/RPM) are explicitly stored as `null` / `Unavailable` and never fabricated.

## 3. Niche Scoring Framework
All 18 niches are evaluated on a 1–10 analytical scale across 9 weighted criteria:
- Current demand (15%)
- Growth momentum (15%)
- Opportunity for new channels (15%)
- Competition & saturation (10% — higher score = lower saturation / easier entry)
- Monetization potential (15%)
- Production feasibility for 3–4 hrs/day & ≤$25/video (10%)
- Repeatability (10%)
- Long-term sustainability (5%)
- Monetization safety (5%)

Scores are grounded in observable sample metrics (30d views/day, `<50k` subscriber breakout share, repeatable channel ratio, duration/RPM tier, vidIQ competition/volume) and reflect analytical assessments rather than statistical probabilities.
