# Research Log

## Phase 1 — Environment Verification (2026-12-05T01:04+02:00 / 2026-12-04T23:05Z)
- **Workspace inspected:** `c:\Users\Админ\Desktop\пошук ніш` initialized cleanly.
- **CLI Tools verified:**
  - `node v24.16.0` (built-in `node:sqlite` `DatabaseSync` tested and working)
  - `npm 11.13.0`
  - `python` (3.11.15 venv) & `py` (Python 3.12)
  - `yt-dlp 2026.10.26` (verified working with `--js-runtimes node` for search, full metadata JSON, captions check, and channel uploads listing)
  - `ffmpeg 9.0`
  - `sqlite3`
- **Browser & vidIQ verification (via `browser` subagent):**
  - Chrome profile is logged in (`uk-UA` locale, `UA` country code).
  - **vidIQ Vision extension (`pachckjkecffpdphbpmfolblodfkgbhl`) is installed and active** on free/basic tier.
  - Confirmed visible Search Companion metrics: Keyword Overall Score, Volume, Competition, VPH over time, Highest Views, Avg Views, Avg Subs, Last 7 Days count, and inline result card VPH & Outlier multipliers.
  - Confirmed visible Video Companion metrics: Engagement %, Outlier Score, VPH, Views/VPH over time, vidIQ SEO Score, Channel stats, and Video/Channel Tags.
  - Free-tier gates observed: full tag lists on search cards, >4 top channels/related keywords in search companion, and "Controversial Keywords" require upgrade.
- **Official YPP baseline search (`support.google.com`):**
  - Verified two-tier structure (Tier 1 Early Access: 500 subs + 3 uploads/90d + 3,000 watch hrs/365d OR 3M Shorts views/90d; Tier 2 Full Ad Monetization: 1,000 subs + 4,000 watch hrs/12mo OR 10M Shorts views/90d).
  - Verified policy update renaming "Repetitious Content" to "Inauthentic Content", plus Reused Content distinction, AI altered/synthetic disclosure rules, and Under-18 AdSense legal guardian requirement.
- **Next step:** Launch Phase 2 broad unbiased market discovery across 18 distinct niches (`scripts/collect_discovery.py`).

## Phase 2 & Channel Repeatability Summary (2026-12-04T23:31Z)
- **Broad Discovery (23 niches):** Collected **760 niche-video entries** (`697` English Tier-1 after script/language filtering, `142` Shorts, `618` Long-Form) across initial 18 niches + 5 data-discovered expansion niches (`ai-agent-experiments`, `monte-carlo-simulations`, `prehistoric-paleo-3d`, `medical-3d-anatomy`, `military-aerospace-3d`).
- **Non-English Pollution Filtered:** Detected 63 non-English/regional South-Asian & non-Latin entries (primarily in `business-finance-breakdowns`, `history-visual-docs`, and Shorts hashtags); retained transparently with `is_english_tier1: false` so they never inflate US/UK/CA/AU niche scores.
- **Channel Repeatability Audit:** Sampled recent upload histories (up to 20–25 videos/Shorts) for **195 English Tier-1 channels**. Identified **138 repeatable models**, including **102 repeatable small/emerging channels (`<=50,000` subscribers)**.
- **Stopping Criterion Met:** All 23 niches have both Long-Form and Shorts coverage, >=12 distinct English niches demonstrate multiple independent `<50k` repeatable channels, and the 5 expansion niches confirmed distinct production/RPM profiles without missing major categories.

## Phase 3 — vidIQ Cross-Check & 23-Niche Scoring (2026-12-04T23:38Z)
- **vidIQ Search Companion Audit:** Collected direct search metrics for 13 core English queries via Chrome extension (zero homepage usage). Top Keyword Scores observed: `how it works 3d animation` (`72 HIGH`, Very high volume, `Exploded Works` at `8.1K VPH` / `18.1x`), `what if 3d simulation` (`70 HIGH`, Low competition), `3d animation facts` (`69 HIGH`, Low competition). Observed low exact-match search volume on long-tail Browse-driven formats (`we simulated 1000 times`, `prehistoric ocean 3d documentary`) paired with `Low` competition and high recent turnover (`3/14` in last 7 days for `we simulated 1000 times`).
- **Anti-Spam Scoring Fix:** Initially counted small-channel breakouts per video, which inflated `pop-culture-media-essays` via 6 clip-repost Shorts from one channel (`Just Scoopz`). Corrected to count unique small `<50k` breakout channels and applied Content ID / Reused Content risk adjustments.
- **Top 5 Overall Shortlist Selected:**
  1. `extreme-survival-scenarios` (8.96 — #1 Fastest YPP, #1 Balance)
  2. `prehistoric-paleo-3d` (8.48 — #3 Fastest YPP, #2 Balance, #3 Long-Term Revenue)
  3. `internet-culture-docs` (8.21 — #5 Fastest YPP, #4 Balance, highest median velocity 21,386 VPD)
  4. `animated-storytelling` (8.20 — #2 Fastest YPP, #3 Balance)
  5. `history-visual-docs` (8.02 — #2 Long-Term Revenue, #6 Fastest YPP)
- **Additional Deep Benchmark Allocations:** Added `3d-engineering-explainers` (#1 Long-Term Revenue, 9.4 Safety, vidIQ 72 HIGH) and `monte-carlo-simulations` (Top Code/Three.js production fit, 9.8 Competition Ease) as 5-video deep benchmark sets alongside 10 videos each from the Top 5 (60 deep video analyses total).
- **Rejected Hypotheses Logged:** `business-finance-breakdowns` (ranked #22 overall; high RPM 9.4 offset by brutal English saturation and only 1 repeatable `<50k` English channel after removing South-Asian regional pollution); `cybersecurity-forensics` (#23; 0 small repeatable English channels in sample); `pop-culture-media-essays` (#6; high studio film Content ID & Reused Content risk, Safety 4.2).

## Phase 4, 5 & 6 — Deep Video Analysis, Policy/Production Modeling & Final Strategy (2026-12-04T23:54Z)
- **Visual & Storyboard Inspection:** Downloaded 60/60 real thumbnails + 7 niche thumbnail grids, 39/60 real English transcripts, and 18/18 flagship `sb0` storyboard sprite sheets via `i.ytimg.com`. Visually inspected all 7 thumbnail grids and all 18 storyboard contact sheets via `read_file`.
- **vidIQ Watch Page Audit:** Collected vidIQ Video Companion metrics (`VPH`, `Outlier`, `Engagement %`, `SEO Score`, `Tags`, `Channel Total Views`) for all 18 flagship videos via direct watch URLs (`research/raw-data/vidiq_videos.json`).
- **Critical Integrity Discoveries:**
  - Fixed `yt-dlp` UA-locale subscriber parsing bug across 93 verified channels (correcting `Crimes New Roman` 663 -> 66.3K, `DUST` 353 -> 3.53M, `Higgsfield AI` 565 -> 565K).
  - Visual storyboard inspection revealed top-performing breakout channels use lightweight stylized Blender/2D/Remotion workflows (`Mr. Extinct`, `Extinction Shift`, `Elsewhere chronicles`, `Exploded Works`) paced tightly at **164–173 WPM**, while exposing `Cat Toon` as a repurposed cartoon recap and `PADLOX` (`8.3 WPM`) as an Inauthentic-Content risk unless narrated.
- **Models & Strategy Completed:** Generated `analyses.json` (60 deep video breakdowns), `monetization_models.json` (verified YPP, Under-18 AdSense, RPM scenarios, 10-factor safety scores, Time-to-YPP curves), `production_models.json`, `strategy.json`, and `docs/final-recommendations.md`.

## Phase 8 — Build, Browser QA & Persistence Verification (2026-12-05T00:05Z)
- **Production Build:** `npm run build` compiled cleanly with zero TypeScript or bundler errors across all 8 routes and 12 API endpoints.
- **Browser QA (8 Pages + Exports):** Verified all 8 pages (`/`, `/niches`, `/videos`, `/channels`, `/analysis`, `/monetization`, `/production`, `/strategy`), Recharts visualizations, table sorting/filtering/expansion, local thumbnail & storyboard contact sheet rendering, and `/api/export/csv` & `/api/export/json` attachments.
- **Fixes Applied During QA:** Added explicit `'en-US'` locale to `.toLocaleString()` calls in `MonetizationClient.tsx` and `StrategyClient.tsx` to eliminate SSR/CSR hydration number-formatting mismatches, and added `src/app/icon.svg` to eliminate the `/favicon.ico` 404.
- **Persistence Verified:** Killed and restarted `npm run dev` on port 3000; confirmed SQLite database (`data/database/youtube_intel.db`) retained all 23 niches, 195 channels, 760 video entries, and 60 deep analyses intact.

## Phase 7 — Final Research Quality Audit & Strategy Validation (2026-12-05T19:05Z)
- **en-US Subscriber Re-Verification (`scripts/verify_remaining_subs.py`):** Checked 122 suspicious/low-sub English channels via `Accept-Language: en-US,en;q=0.9` headers (`122/122` verified). Caught and fixed additional hidden UA-locale `yt-dlp` decimal truncations: `IBM Technology` (`186` -> `1.86M`), `Engineered in Asia` (`165` -> `16.6K`), `The BlackVeil Files` (`172` -> `17.2K`), plus missing subs on `Stefan 3D AI` (`224K`), `WeAreBuilding` (`118K`), `Stupid Dupid` (`41.8K`), and `Jurassiko` (`8.05K`). Confirmed core `<10k` proof channels (`Mr. Extinct` 1.71K, `Era Swap` 3.85K, `Extinction Shift` 829, `What1fy` 4.87K, `Possiblo` 8.89K, `Suddenly You` 7.43K, `StewyVerse` 1.9K, `Toggle Lab` 355, `Visual Mathematics Lab` 926) are genuinely under 10,000 subscribers.
- **195-Channel Classification Audit & Deduplication (`scripts/audit_dataset.py`):**
  - Preserved all 195 channels and audited every entry: **128 valid retained** (`105` in original niche + `23` reclassified, including moving `Toggle Lab` -> `monte-carlo-simulations`, `Era Swap` & `Mr. Extinct` -> `prehistoric-paleo-3d`, `Deep Teardown` -> `3d-engineering-explainers`, `Velvet Ji`/`Codis 3DCG`/`SimOrbit 3D` -> `science-physics-simulations`), and **67 excluded** (`45` off-topic entertainment/prank/comedy including `iLumesh Shorts`, `11` meta-AI tutorial channels, `11` non-English/regional).
  - Tightened `repeatable_model` definition (`median >= 15K` OR `median >= 5K` & `outlier_2x_subs >= 3`), downgrading 14 low-median channels (`Elsewhere chronicles`, `PRTK.`, `ANATOBITE`, etc.) to `moderate_consistency`. Valid repeatable counts: `81` total, `60` `<=50k`, `31` `<10k`.
  - Collapsed **760 raw rows -> 741 unique videos** (`19` duplicate rows merged into `matched_niches`), separated **37 stale `>90d` Shorts** (`outside_90d_stale`) from strict 30d (`516` valid unique) and 90d (`575` valid unique) niche metrics.
- **Orthogonal Scoring & 5-Profile Sensitivity Analysis (`scripts/score_niches.py`):**
  - Eliminated double-counting (separated 90d demand, 30d momentum, `<10k`/`10k–50k` repeatability, winning-video `>=10k` competition ease, and smoothed repeatability; removed asymmetric vidIQ demand bonus).
  - Stress-tested rankings across 5 weight profiles (`baseline`, `equal_weights`, `empirical_only`, `revenue_and_safety_heavy`, `zero_sub_fast_ypp`): **`extreme-survival-scenarios`** (#1 Overall `8.35`, #1 in 4/5 profiles, #2 in Revenue/Safety) and **`prehistoric-paleo-3d`** (#2 Overall `8.27`, #1 Fastest YPP & #1 in Revenue/Safety) held the top 2 spots across all 5 profiles. **`monte-carlo-simulations`** held #3–#5 (`#4` at `7.62`). **`animated-storytelling`** dropped from #3 to **#9** (`6.89`, 0 `<10k` repeatable benchmarks after stripping meta-tutorials & ASMR physics).
- **Deep Analyses, Monetization & Production Recalibration (`build_deep_analyses.py`, `build_models.py`):**
  - Labeled 21/60 caption-less deep analyses explicitly as `Metadata & Visual Only (No Transcript)` and flagged `Cat Toon` (`UxYCHi3OMXg`) reclassification.
  - Recalibrated YPP subscriber conversion to observed `<10k` rates (`1.1–4.3 subs/1k`), revealing **1,000 subscribers (Month 6 realistic, not guaranteed) — rather than 4,000 watch hours (Month 2) — is the binding YPP gate**. Expanded solo production estimates to all **8 stages** (`13.0–13.5h/vid` for Survival/Paleo -> realistic `6 LF/month` launch cadence).
- **Final Strategy Validation & Rebuilt Database (`build_database.py`):** Updated `strategy.json` with a 5-niche head-to-head comparison, invalidation criteria, verified `<10k` citations (removing `Elsewhere chronicles` from Survival and `Guitar Assembly` from Engineering), and a full `Verified Facts / Estimates / Assumptions / Unresolved Uncertainties` ledger. Rebuilt SQLite DB and `src/data/db_snapshot.json` with all automated integrity assertions passing.
