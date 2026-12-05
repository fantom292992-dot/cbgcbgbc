# Source Register

All primary official documentation, data collection pipelines, third-party tools, and secondary estimate benchmarks used in this study.

## 1. Official YouTube & Google Policy Documentation (Verified HTTP 200 on 2026-12-05)
1. **YouTube Partner Program overview & eligibility** — https://support.google.com/youtube/answer/72851?hl=en (Tier 2 Full Ad Monetization: 1,000 subscribers + 4,000 valid public watch hours in 365d OR 10M qualified Shorts views in any rolling 90-day window; 55% watch-page creator share).
2. **Overview of the expanded YouTube Partner Program (Tier 1 Early Access)** — https://support.google.com/youtube/answer/13429240?hl=en (500 subscribers + 3 uploads/90d + 3,000 watch hours or 3M Shorts views/90d — fan funding & shopping only, zero ad revenue share).
3. **YouTube channel monetization policies (Reused Content & Inauthentic Content)** — https://support.google.com/youtube/answer/1311392?hl=en ("Repetitious Content" renamed "Inauthentic Content" July 2025; every applying channel undergoes human policy review; no niche is automatically approved).
4. **Disclosing use of GenAI / Altered or synthetic content** — https://support.google.com/youtube/answer/14328491?hl=en (Realistic synthetic scenes, voices, or faces such as realistic Higgsfield face-swaps require disclosure; stylized/non-realistic 3D/2D CGI animation is exempt).
5. **YouTube Shorts monetization policies** — https://support.google.com/youtube/answer/12504220?hl=en (45% allocated creator pool share after music licensing deductions; Shorts views do not count toward 4,000 long-form watch hours).
6. **Age requirement for an AdSense account (Under-18 Guardian Policy)** — https://support.google.com/adsense/answer/14230?hl=en (Publishers must be 18+; under-18 creators must link an adult parent/legal guardian's AdSense account).

## 2. Primary Empirical Data Sources (Collected & Audited 2026-12-05)
- **Public YouTube Search & Channel History Collection (`yt-dlp 2026.10.26` + `en-US` Channel Header Audit):** Unauthenticated date-filtered search + hashtag Shorts queries deduplicated from 760 rows to **741 unique videos** (`601` audit-valid English Tier-1; `575` inside 90d; `516` inside 30d), plus **195 audited channels** (`128` valid retained, `67` excluded) and **122 en-US subscriber verifications**.
- **vidIQ Vision Chrome Extension (`chrome-extension://pachckjkecffpdphbpmfolblodfkgbhl`, free/basic tier):**
  - Search Companion metrics for **13 of 23 niches** (`10` niches explicitly marked unaudited).
  - Watch Companion (`VPH`, `Outlier Score`, `Engagement %`, `SEO Score`) for **18 of 741 unique videos** (2.4% flagship sample only).
- **Downloaded Video Assets (`research/video-analysis/`):** 60 local `.jpg` thumbnails, 39 English caption/transcript files (with computed WPM), 21 caption-unavailable videos explicitly labeled `Metadata & Visual Only`, and 18 `sb0` YouTube storyboard contact sheets.

## 3. Secondary Benchmarks for Uncertain Estimates
- **AIR Media-Tech Creator RPM Guide** — https://air.io/en/monetization/what-is-rpm-on-youtube — Referenced only as an external order-of-magnitude anchor comparing Tier-1 Long-Form RPM bands (`~$3.20–$16.50` across entertainment vs engineering/tech) against pooled Shorts RPM (`~$0.04–$0.22`). Because YouTube Studio RPMs are private and creator-specific, all RPM tables and revenue projections in this project are labeled `uncertain_industry_estimate`.
