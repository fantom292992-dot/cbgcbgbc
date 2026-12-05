# Methodology — YouTube Market Intelligence Research (Audited)

**Research Anchor Date:** `2026-12-05` (verified via YouTube HTTP `Date` header `Fri, 04 Dec 2026 23:05:06 GMT` and browser clock).  
**Strict Primary Analysis Window (30 Days):** `2026-11-05` to `2026-12-05` (`age_days <= 30.0`).  
**Strict Secondary Trend Window (90 Days):** `2026-09-06` to `2026-12-05` (`age_days <= 90.0`).  
**Outside Window / Stale Records:** Videos older than `90.0` days (37 hashtag Shorts) are retained in storage tagged `window_bucket = "outside_90d_stale"` and **excluded from 30d/90d niche statistics**.

---

## 1. Anti-Bias & Data Collection Protocol
To prevent personalization bias from logged-in YouTube history, subscriptions, or Ukrainian UI locale (`uk-UA`):
1. **Primary Discovery (`yt-dlp` unauthenticated queries):** Broad niche discovery queries executed via unauthenticated `yt-dlp --js-runtimes node` against public YouTube search endpoints with explicit date filters (`sp=EgQIBBAB`, `sp=CAMSBAgEEAE%3D`, `sp=EgQQARgB`) plus `/hashtag/<tag>/shorts`.
2. **Channel History Sampling:** Sampled latest 15–25 public `/videos` and `/shorts` uploads for **195 channels** to compute channel medians and separate isolated viral spikes from repeatable formats.
3. **English Subscriber Header Verification (`scripts/verify_subs_en.py`, `scripts/verify_remaining_subs.py`):** Verified **122 low-subscriber / missing-sub English channels** with `Accept-Language: en-US,en;q=0.9` headers to catch UA-locale `yt-dlp` decimal truncation bugs (`IBM Technology` 186 -> 1.86M, `Engineered in Asia` 165 -> 16.6K, `The BlackVeil Files` 172 -> 17.2K, `Crimes New Roman`, `DUST`, `Higgsfield AI`).
4. **vidIQ Cross-Check (Targeted URLs Only):** Free/basic-tier vidIQ Vision extension queried ONLY on **13 direct search URLs** (of 23 niches; 10 remaining niches explicitly marked **Unaudited**) and **18 flagship watch URLs** (2.4% of 741 unique videos).

---

## 2. Channel Classification & Video Deduplication Audit (`scripts/audit_dataset.py`)
Every record is preserved in the database with explicit audit tags (`audit_status`, `audit_valid`):
- **195 Sampled Channels Audited Manually Against Recent Uploads:**
  - `105` verified valid in their original niche.
  - `23` valid English Tier-1 channels **reclassified** to their true primary niche (e.g., `Toggle Lab` -> `monte-carlo-simulations`; `Era Swap` & `Mr. Extinct` -> `prehistoric-paleo-3d` with `extreme-survival-scenarios` crossover tag; `Velvet Ji`, `Codis 3DCG`, `SimOrbit 3D` -> `science-physics-simulations`; `Deep Teardown` -> `3d-engineering-explainers`; `MERIDIAN`-peer `Blackout Docs` & `CauseFrame` -> `disasters-mysteries-3d`).
  - `67` channels **excluded from niche scoring & repeatability counts** (`45` off-topic entertainment/prank/gaming/news such as `iLumesh Shorts`, `PromptPlay`, `RankEzile`, `Ballen Of File`, `Just Scoopz`; `11` meta-"How to Make Viral AI Videos" tutorial channels such as `Mark Ai Guy`, `Jacksons AI`, `Mr omi`; `11` non-English or regional non-Tier-1 channels).
- **Tightened Repeatability Criteria:** A valid channel qualifies as `repeatable_model` ONLY if `recent_sampled_count >= 3`, `strong_hits_20k >= 3`, and (`median_views >= 15,000` OR [`median_views >= 5,000` AND `outlier_hits_2x_subs >= 3`]). This downgraded 14 sub-5K-median channels (`Elsewhere chronicles`, `PRTK.`, `ANATOBITE`, `AIApply`, etc.) to `moderate_consistency`.
- **760 -> 741 Video Deduplication:** Collapsed 19 duplicate `video_id` rows into **741 unique videos**, preserving all cross-listed tags in `matched_niches`. Niche KPIs use ONLY unique, `audit_valid`, `is_english_tier1 = 1` videos within the strict 90d (`575` valid unique) and 30d (`516` valid unique) windows.

---

## 3. Orthogonal 9-Criterion Scoring Framework (`scripts/score_niches.py`)
Subjective/prior scores are explicitly separated from observed mathematical formulas (`weighted_total` blends 65% observed formulas + 35% domain assessments; scores are analytical decision aids, never statistical probabilities):

1. **Current Demand (15%, `observed_formula`)** — Strict 90d velocity & p90 ceiling (zero vidIQ asymmetric bonus):  
   `clamp(1.5 + min(5.0, log10(max(10, med_vpd_90d + 10)) * 1.15) + min(3.5, log10(max(100, p90_views_90d + 100)) * 0.55 - 0.5))`
2. **Growth Momentum (15%, `observed_formula`)** — Strict 30d velocity + fresh `<=14d` breakout channels + 30d share of 90d pool:  
   `clamp(2.0 + min(4.2, log10(max(10, med_vpd_30d + 10)) * 0.95) + min(2.6, fresh_14d_channels * 0.45) + min(1.2, (v30 / v90) * 1.2))`
3. **New Channel Opportunity (15%, `observed_formula`)** — Weighted `<10k` (`1.25x`) & `10k–50k` (`0.65x`) valid repeatable channels + median `<50k` views-to-subs ratio:  
   `clamp(1.8 + min(6.2, (<10k_rep * 1.25 + 10-50k_rep * 0.65) * 0.95) + min(2.0, log10(max(1, med_small_V/S + 1)) * 1.2))`
4. **Competition Ease (10%, `observed_formula + centered_vidiq`)** — Computed strictly on **winning valid videos (`>=10,000` views)** so 0-view uploads cannot spoof low entry barriers, plus centered vidIQ competition (`Low: +0.75`, `Medium/Unaudited: 0.0`, `High: -0.75`; capped at `4.5` if `<2` winning videos or `0` valid channels). No overlap with small-channel counts.
5. **Repeatability (10%, `observed_formula`)** — Laplace-smoothed repeatability ratio `(rep_valid + 0.5) / (valid_ch + 2.0)` + median `strong_hits_20k` among valid channels (`2.0` if `0` valid channels).
6. **Monetization Potential (15%, `estimate`)** — Observed `>=8m` LF suitability + uncertain Tier-1 RPM category tier.
7. **Production Feasibility (10%, `estimate`)** — Calibrated against 8-stage solo hours vs `21–28 hrs/week` and `<= $25/vid`.
8. **Long-Term Sustainability (5%, `estimate`)** — Evergreen shelf-life & series compounding assessment.
9. **Monetization Safety (5%, `estimate`)** — Official YPP Reused/Inauthentic/GenAI policy alignment (penalizing silent-loop niches such as physics ASMR).

### Sensitivity Analysis (5 Weight Profiles)
Rankings were stress-tested across **Baseline (65/35)**, **Equal Weights (11.1% each)**, **Empirical Only (100% observed formulas, 0% analytical priors)**, **Revenue & Safety Heavy**, and **Zero-Sub Fast YPP**. Across all 5 profiles, **Extreme Survival Scenarios** (#1 in 4/5 profiles, #2 in Revenue/Safety) and **Prehistoric & Paleo 3D** (#2 in 4/5, #1 in Revenue/Safety) locked #1 and #2, while **Monte Carlo Simulations** held #3–#5 across all 5 profiles.

---

## 4. Data Provenance Taxonomy
- `observed` / `observed_formula`: Directly returned by YouTube metadata, verified en-US headers, `support.google.com`, or deterministic formulas over audited counts.
- `third_party_vidiq`: Directly observed in free-tier vidIQ Vision (`13/23` niches search, `18/741` watch pages).
- `estimate` / `uncertain_industry_estimate`: Modeled RPM tiers, YPP timelines, 8-stage production hours, and analytical priors. Never guaranteed.
