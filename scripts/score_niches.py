import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "research" / "processed-data"
RAW_DIR = ROOT / "research" / "raw-data"
NICHE_DIR = ROOT / "research" / "niche-analysis"
NICHE_DIR.mkdir(parents=True, exist_ok=True)

WEIGHTS = {
    "current_demand": 0.15,
    "growth_momentum": 0.15,
    "new_channel_opportunity": 0.15,
    "competition_ease": 0.10,
    "monetization_potential": 0.15,
    "production_feasibility": 0.10,
    "repeatability": 0.10,
    "long_term_sustainability": 0.05,
    "monetization_safety": 0.05,
}

SENSITIVITY_PROFILES = {
    "baseline": WEIGHTS,
    "equal_weights": {k: round(1.0 / 9.0, 6) for k in WEIGHTS},
    "empirical_only": {
        "current_demand": 0.25,
        "growth_momentum": 0.20,
        "new_channel_opportunity": 0.25,
        "competition_ease": 0.15,
        "repeatability": 0.15,
        "monetization_potential": 0.0,
        "production_feasibility": 0.0,
        "long_term_sustainability": 0.0,
        "monetization_safety": 0.0,
    },
    "revenue_and_safety_heavy": {
        "current_demand": 0.10,
        "growth_momentum": 0.10,
        "new_channel_opportunity": 0.12,
        "competition_ease": 0.08,
        "monetization_potential": 0.25,
        "production_feasibility": 0.10,
        "repeatability": 0.08,
        "long_term_sustainability": 0.07,
        "monetization_safety": 0.10,
    },
    "zero_sub_fast_ypp": {
        "current_demand": 0.10,
        "growth_momentum": 0.18,
        "new_channel_opportunity": 0.25,
        "competition_ease": 0.12,
        "monetization_potential": 0.08,
        "production_feasibility": 0.12,
        "repeatability": 0.10,
        "long_term_sustainability": 0.0,
        "monetization_safety": 0.05,
    },
}

# Domain priors grounded in verified YPP policy, uncertain Tier-1 RPM industry estimates,
# and audited 8-stage solo capacity (3-4h/day = 21-28h/week, <=$25/vid).
DOMAIN_PRIORS = {
    "3d-engineering-explainers": {
        "monetization_potential": 8.6,
        "production_feasibility": 7.2,
        "long_term_sustainability": 9.2,
        "monetization_safety": 9.4,
        "rpm_tier": "High Tech/Education ($7.50-$16.50 LF uncertain est.)",
        "format_focus": "Long-Form + Modular Shorts",
        "multi_channel_fit": 8.4,
        "risks": [
            "3D CAD/Blender modeling of custom mechanisms takes ~18 hrs/video solo, limiting cadence to 1-1.5 LF/week.",
            "Only 2 valid repeatable <=50k channels surfaced in sample (0 under 10k subs), requiring high quality to win Search/Suggested.",
        ],
    },
    "extreme-survival-scenarios": {
        "monetization_potential": 7.0,
        "production_feasibility": 8.2,
        "long_term_sustainability": 7.8,
        "monetization_safety": 8.5,
        "rpm_tier": "General Edutainment ($3.50-$9.50 LF / $0.06-$0.20 Shorts uncertain est.)",
        "format_focus": "Hybrid (Narrated Long-Form + Linked Shorts)",
        "multi_channel_fit": 8.8,
        "risks": [
            "1,000-subscriber threshold (not 4,000 watch hours) is the main bottleneck when sub conversion is ~2.0-3.5 subs per 1k views.",
            "Generic superhero/anime fan animations and silent Shorts must be avoided; differentiation comes from original 3D/2D survival mechanics.",
        ],
    },
    "prehistoric-paleo-3d": {
        "monetization_potential": 7.5,
        "production_feasibility": 8.2,
        "long_term_sustainability": 8.4,
        "monetization_safety": 8.6,
        "rpm_tier": "Science/Documentary ($4.50-$11.00 LF uncertain est.)",
        "format_focus": "Long-Form + Shorts",
        "multi_channel_fit": 8.5,
        "risks": [
            "Silent size-comparison charts (PRTK./SizeRush style) face YouTube Inauthentic Content risk—MUST use original narrated survival framing.",
            "Narrower standalone TAM than broad What-If unless paired with extreme-survival gauntlet formats.",
        ],
    },
    "monte-carlo-simulations": {
        "monetization_potential": 7.4,
        "production_feasibility": 8.8,
        "long_term_sustainability": 7.6,
        "monetization_safety": 7.2,
        "rpm_tier": "Science/Tech Simulation ($5.00-$11.50 LF / $0.06-$0.20 Shorts uncertain est.)",
        "format_focus": "Hybrid (Three.js/Blender LF + Shorts)",
        "multi_channel_fit": 8.8,
        "risks": [
            "Silent physics loops (PADLOX, City Clash Sims, Satisfy Dynamics) carry Elevated Inauthentic Content rejection risk—MUST include voiceover.",
            "After channel audit, <10k narrated repeatable LF benchmarks remain sparse (Toggle Lab had 2 viral outliers amid 10 sub-5k uploads).",
        ],
    },
    "internet-culture-docs": {
        "monetization_potential": 7.0,
        "production_feasibility": 7.6,
        "long_term_sustainability": 7.4,
        "monetization_safety": 6.4,
        "rpm_tier": "Entertainment/Commentary Docs ($3.80-$9.00 LF uncertain est.)",
        "format_focus": "Long-Form (18-40 min)",
        "multi_channel_fit": 6.8,
        "risks": [
            "Heavy reliance on third-party creator clips/screenshots increases Copyright Claim & Reused Content scrutiny.",
            "News/drama topics age faster and face harassment/suitability limits.",
        ],
    },
    "medical-3d-anatomy": {
        "monetization_potential": 8.4,
        "production_feasibility": 7.0,
        "long_term_sustainability": 8.8,
        "monetization_safety": 7.8,
        "rpm_tier": "Health/Medical Education ($8.00-$16.00 LF uncertain est.)",
        "format_focus": "Hybrid (Shorts + 8-12m LF)",
        "multi_channel_fit": 7.6,
        "risks": [
            "Medical misinformation / graphic anatomy limited-ad triggers if visuals are graphic rather than clean stylized 3D.",
            "Small valid channel sample after excluding Pradeep Kumar & meta-AI tutorial noise.",
        ],
    },
    "animated-storytelling": {
        "monetization_potential": 6.5,
        "production_feasibility": 6.4,
        "long_term_sustainability": 8.0,
        "monetization_safety": 8.6,
        "rpm_tier": "Entertainment/Animation ($3.20-$8.00 LF / $0.04-$0.16 Shorts uncertain est.)",
        "format_focus": "Long-Form Short Films / Shorts",
        "multi_channel_fit": 7.2,
        "risks": [
            "After stripping 6 meta-AI tutorial channels and 3 silent physics-ASMR channels, 0 valid <10k repeatable channels remained (Khalan Studio 26.3K, ByMosX 11K, Causality 96.4K).",
            "High solo hours (~20.5h/vid) and AI video credit burn (~$24/vid) squeeze both the 21-28h/week and $25/vid caps.",
        ],
    },
    "history-visual-docs": {
        "monetization_potential": 7.8,
        "production_feasibility": 7.6,
        "long_term_sustainability": 9.0,
        "monetization_safety": 8.6,
        "rpm_tier": "History/Documentary ($5.50-$12.50 LF uncertain est.)",
        "format_focus": "Long-Form (14-25 min)",
        "multi_channel_fit": 7.5,
        "risks": [
            "War/conflict topics risk yellow-icon limited ads unless framed strictly educationally.",
            "Crowded established incumbents (Oversimplified, Kings and Generals, Animated History); avoid TV clip reuse.",
        ],
    },
    "architecture-megaprojects": {
        "monetization_potential": 8.4,
        "production_feasibility": 7.3,
        "long_term_sustainability": 8.6,
        "monetization_safety": 8.6,
        "rpm_tier": "Engineering/Infrastructure ($7.00-$14.00 LF uncertain est.)",
        "format_focus": "Long-Form + Shorts",
        "multi_channel_fit": 7.6,
        "risks": [
            "Heavy use of third-party drone/construction B-roll invites Reused Content risk unless paired with original 3D spatial overlays.",
        ],
    },
    "ai-agent-experiments": {
        "monetization_potential": 8.5,
        "production_feasibility": 7.8,
        "long_term_sustainability": 7.0,
        "monetization_safety": 8.8,
        "rpm_tier": "AI/Tech ($8.00-$16.00 LF uncertain est.)",
        "format_focus": "Long-Form (10-25 min)",
        "multi_channel_fit": 7.4,
        "risks": [
            "Rapid model obsolescence; small channel repeatability is limited (Elsewhere chronicles median is 2.6K despite 655K Claude Island hit).",
        ],
    },
    "visual-facts-scale-shorts": {
        "monetization_potential": 4.2,
        "production_feasibility": 8.6,
        "long_term_sustainability": 6.4,
        "monetization_safety": 7.4,
        "rpm_tier": "Shorts Fact Pool ($0.04-$0.12 Shorts uncertain est.)",
        "format_focus": "Shorts-Dominated",
        "multi_channel_fit": 8.5,
        "risks": [
            "Severe revenue dilution on Shorts (~10M views in 90d needed for Tier 2; ~$0.04-$0.12 uncertain Shorts RPM).",
            "High template similarity risks Inauthentic Content flags without strong narration.",
        ],
    },
    "pop-culture-media-essays": {
        "monetization_potential": 5.6,
        "production_feasibility": 7.2,
        "long_term_sustainability": 7.0,
        "monetization_safety": 4.2,
        "rpm_tier": "Film/Pop Culture ($3.50-$7.00 LF uncertain est.)",
        "format_focus": "Long-Form Commentary",
        "multi_channel_fit": 5.5,
        "risks": [
            "SEVERE copyright & Content ID claim exposure from studio film/TV footage; requires careful fair-use commentary discipline.",
        ],
    },
    "science-physics-simulations": {
        "monetization_potential": 7.4,
        "production_feasibility": 7.8,
        "long_term_sustainability": 8.8,
        "monetization_safety": 7.4,
        "rpm_tier": "Science Education / ASMR Physics ($5.50-$11.00 LF uncertain est.)",
        "format_focus": "Shorts ASMR Physics / LF Explainers",
        "multi_channel_fit": 7.8,
        "risks": [
            "Many <10k channels (Codis 3DCG, BlendRealm 3D, SimOrbit 3D) are silent Shorts/compilation physics loops facing high Inauthentic Content YPP risk.",
            "Not independently audited by vidIQ Search Companion.",
        ],
    },
    "geography-geopolitics-maps": {
        "monetization_potential": 8.2,
        "production_feasibility": 7.8,
        "long_term_sustainability": 8.8,
        "monetization_safety": 8.5,
        "rpm_tier": "Geopolitics/Economics ($7.00-$13.00 LF uncertain est.)",
        "format_focus": "Long-Form + Map Shorts",
        "multi_channel_fit": 7.8,
        "risks": [
            "Strong established competition (RealLifeLore, Johnny Harris clones); only 3 valid Tier-1 English channels remained after filtering regional/meta noise.",
        ],
    },
    "evergreen-news-explainers": {
        "monetization_potential": 8.6,
        "production_feasibility": 7.2,
        "long_term_sustainability": 8.2,
        "monetization_safety": 8.0,
        "rpm_tier": "Macro/Economics ($8.00-$15.00 LF uncertain est.)",
        "format_focus": "Long-Form (12-25 min)",
        "multi_channel_fit": 6.8,
        "risks": [
            "Requires fast turnaround on macro news hooks and heavy stock/archival sourcing; not vidIQ-validated.",
        ],
    },
    "gaming-essays-challenges": {
        "monetization_potential": 5.0,
        "production_feasibility": 7.5,
        "long_term_sustainability": 7.5,
        "monetization_safety": 7.8,
        "rpm_tier": "Gaming ($1.80-$4.50 LF uncertain est.)",
        "format_focus": "Long-Form (15-45 min)",
        "multi_channel_fit": 6.2,
        "risks": [
            "Lowest estimated Tier-1 long-form RPM among major categories; extreme saturation among commentary creators.",
        ],
    },
    "ai-tech-workflows": {
        "monetization_potential": 9.0,
        "production_feasibility": 8.4,
        "long_term_sustainability": 6.8,
        "monetization_safety": 8.8,
        "rpm_tier": "B2B SaaS/AI ($10.00-$20.00 LF uncertain est.)",
        "format_focus": "Long-Form (8-18 min)",
        "multi_channel_fit": 6.5,
        "risks": [
            "Rapid tutorial decay (tools change monthly) and heavy competition from established AI creators and official brand channels (e.g., IBM 1.86M).",
        ],
    },
    "psychology-behavior-essays": {
        "monetization_potential": 7.4,
        "production_feasibility": 8.0,
        "long_term_sustainability": 8.4,
        "monetization_safety": 8.2,
        "rpm_tier": "Self-Dev/Psychology ($5.00-$10.00 LF uncertain est.)",
        "format_focus": "Long-Form",
        "multi_channel_fit": 7.2,
        "risks": [
            "Saturated 'dark psychology' faceless channels; small valid sample (3 channels) and not vidIQ-validated.",
        ],
    },
    "disasters-mysteries-3d": {
        "monetization_potential": 7.4,
        "production_feasibility": 6.4,
        "long_term_sustainability": 8.4,
        "monetization_safety": 7.6,
        "rpm_tier": "Documentary ($5.00-$10.00 LF uncertain est.)",
        "format_focus": "Long-Form (10-30 min)",
        "multi_channel_fit": 6.6,
        "risks": [
            "Removing iLumesh Shorts / PromptPlay / RankEzile revealed true 3D disaster benchmarks (MERIDIAN 4.29K, CauseFrame 3.11K), but heavy Blender reconstruction time (>18-25h) & tragic accident ad-suitability limits apply.",
        ],
    },
    "business-finance-breakdowns": {
        "monetization_potential": 9.4,
        "production_feasibility": 7.4,
        "long_term_sustainability": 8.8,
        "monetization_safety": 8.6,
        "rpm_tier": "Finance/Business ($10.00-$22.00 LF uncertain est.)",
        "format_focus": "Long-Form (12-25 min)",
        "multi_channel_fit": 6.5,
        "risks": [
            "Brutal English Tier-1 saturation (MagnatesMedia, Moon clones); only 1 repeatable English <=50k channel (The Backstory) in sample.",
        ],
    },
    "visual-math-cs-education": {
        "monetization_potential": 8.2,
        "production_feasibility": 7.2,
        "long_term_sustainability": 9.2,
        "monetization_safety": 9.6,
        "rpm_tier": "STEM Education ($7.00-$13.00 LF uncertain est.)",
        "format_focus": "Long-Form (Manim/Code)",
        "multi_channel_fit": 6.8,
        "risks": [
            "After moving Deep Teardown & Blue Saturn to their true niches, only 2 valid channels remained; narrow mass-market ceiling.",
        ],
    },
    "military-aerospace-3d": {
        "monetization_potential": 8.0,
        "production_feasibility": 6.6,
        "long_term_sustainability": 8.4,
        "monetization_safety": 7.4,
        "rpm_tier": "Defense/Tech ($6.00-$12.00 LF uncertain est.)",
        "format_focus": "Long-Form + Shorts",
        "multi_channel_fit": 7.0,
        "risks": [
            "After removing iLumesh Shorts, War Born & CompareZone, 0 <10k repeatable channels remain; weaponry/conflict themes risk limited-ad yellow icons.",
        ],
    },
    "cybersecurity-forensics": {
        "monetization_potential": 8.8,
        "production_feasibility": 7.0,
        "long_term_sustainability": 8.6,
        "monetization_safety": 7.6,
        "rpm_tier": "Cybersecurity/Tech ($8.00-$16.00 LF uncertain est.)",
        "format_focus": "Long-Form (15-30 min)",
        "multi_channel_fit": 6.2,
        "risks": [
            "Zero valid English channels remained in the audited sample after removing off-topic Shorts/music/DIY channels; high incumbent moat.",
        ],
    },
}


def clamp(x, lo=1.0, hi=10.0):
    return round(max(lo, min(hi, x)), 2)


def main():
    vids = json.loads((PROCESSED_DIR / "videos_audited.json").read_text(encoding="utf-8"))
    chans = json.loads((PROCESSED_DIR / "channels_audited.json").read_text(encoding="utf-8"))
    meta = json.loads((PROCESSED_DIR / "niches_meta.json").read_text(encoding="utf-8"))
    vidiq_list = json.loads((RAW_DIR / "vidiq_search.json").read_text(encoding="utf-8")) if (RAW_DIR / "vidiq_search.json").exists() else []
    vidiq_map = {x["niche_slug"]: x for x in vidiq_list}

    # Group strictly audited, English Tier-1 unique videos by window
    by_niche_v90 = defaultdict(list)
    by_niche_v30 = defaultdict(list)
    by_niche_stale = defaultdict(int)
    by_niche_excluded_vids = defaultdict(int)

    for v in vids:
        slug = v["niche_slug"]
        if not v.get("audit_valid") or not v.get("is_english_tier1", True):
            by_niche_excluded_vids[slug] += 1
            continue
        if v.get("window_bucket") == "outside_90d_stale":
            by_niche_stale[slug] += 1
            continue
        by_niche_v90[slug].append(v)
        if v.get("window_bucket") == "within_30d":
            by_niche_v30[slug].append(v)

    by_niche_valid_chans = defaultdict(list)
    by_niche_excluded_chans = defaultdict(int)
    for c in chans:
        if c.get("audit_valid") and c.get("audited_niche"):
            by_niche_valid_chans[c["audited_niche"]].append(c)
        else:
            by_niche_excluded_chans[c.get("original_niche") or "unknown"] += 1

    scored = []
    for n in meta:
        slug = n["slug"]
        v90 = by_niche_v90[slug]
        v30 = by_niche_v30[slug]
        clist = by_niche_valid_chans[slug]
        prior = DOMAIN_PRIORS[slug]
        vq = vidiq_map.get(slug)

        longs90 = [v for v in v90 if v["format"] == "long_form"]
        shorts90 = [v for v in v90 if v["format"] == "shorts"]
        longs_8m = [v for v in longs90 if (v.get("duration_sec") or 0) >= 480]

        views90 = sorted([v["view_count"] for v in v90 if v.get("view_count") is not None])
        vpd90 = [v["views_per_day"] for v in v90 if v.get("views_per_day") is not None]
        vpd30 = [v["views_per_day"] for v in v30 if v.get("views_per_day") is not None]
        lf_vpd90 = [v["views_per_day"] for v in longs90 if v.get("views_per_day") is not None]

        med_views_90 = round(statistics.median(views90), 1) if views90 else 0
        med_vpd_90 = round(statistics.median(vpd90), 1) if vpd90 else 0
        med_vpd_30 = round(statistics.median(vpd30), 1) if vpd30 else 0
        med_lf_vpd_90 = round(statistics.median(lf_vpd90), 1) if lf_vpd90 else 0
        p90_views_90 = views90[int(0.9 * (len(views90) - 1))] if views90 else 0
        max_views_90 = max(views90) if views90 else 0

        # Valid small repeatable channels from audited channel pool
        rep_chans = [c for c in clist if c["repeatability_status"] == "repeatable_model"]
        small_10k_rep = [c for c in rep_chans if c["channel_tier"] in ("nano_<1k", "emerging_1k_10k")]
        small_10_50k_rep = [c for c in rep_chans if c["channel_tier"] == "small_10k_50k"]
        small_50k_rep = small_10k_rep + small_10_50k_rep

        # Strict 30d small breakouts (unique valid <=50k channels hitting >=20k views inside 30d)
        small_30d_vids = [
            v for v in v30
            if (v.get("subscriber_count") or 999999) <= 50000 and (v.get("view_count") or 0) >= 20000
        ]
        small_30d_cids = {v.get("channel_id") for v in small_30d_vids if v.get("channel_id")}
        fresh_14d_cids = {
            v.get("channel_id") for v in v30
            if (v.get("age_days") or 999) <= 14.0 and (v.get("view_count") or 0) >= 10000 and v.get("channel_id")
        }

        # 1. Current Demand (90d log velocity + p90 ceiling; zero asymmetric vidIQ bias)
        current_demand = clamp(
            1.5
            + min(5.0, math.log10(max(10.0, med_vpd_90 + 10.0)) * 1.15)
            + min(3.5, math.log10(max(100.0, p90_views_90 + 100.0)) * 0.55 - 0.5)
        )

        # 2. Growth Momentum (strict 30d median velocity + 14d breakouts + 30d share of 90d supply)
        share_30d = (len(v30) / len(v90)) if v90 else 0.0
        growth_momentum = clamp(
            2.0
            + min(4.2, math.log10(max(10.0, med_vpd_30 + 10.0)) * 0.95)
            + min(2.6, len(fresh_14d_cids) * 0.45)
            + min(1.2, share_30d * 1.2)
        )

        # 3. New Channel Opportunity (<10k & 10k-50k valid repeatable models + median <50k V/S ratio)
        small_ratios = [
            min(50.0, v["views_to_subs_ratio"])
            for v in v90
            if v.get("views_to_subs_ratio") is not None
            and (v.get("subscriber_count") or 999999) <= 50000
            and (v.get("subscriber_count") or 0) >= 200
        ]
        med_small_vs = round(statistics.median(small_ratios), 2) if small_ratios else 0.0
        weighted_small = len(small_10k_rep) * 1.25 + len(small_10_50k_rep) * 0.65
        new_channel_opportunity = clamp(
            1.8
            + min(6.2, weighted_small * 0.95)
            + min(2.0, math.log10(max(1.0, med_small_vs + 1.0)) * 1.2)
        )

        # 4. Competition Ease (ONLY winning valid videos >=10k views so 0-view uploads don't spoof low subs!)
        win_vids = [v for v in v90 if (v.get("view_count") or 0) >= 10000 and (v.get("subscriber_count") or 0) > 0]
        win_subs = [v["subscriber_count"] for v in win_vids]
        med_win_subs = statistics.median(win_subs) if win_subs else 100000
        non_giant_win_share = (sum(1 for s in win_subs if s <= 250000) / len(win_subs)) if win_subs else 0.0
        subs_ease = max(0.0, min(4.5, (6.0 - math.log10(max(500.0, med_win_subs))) * 1.5))
        vq_comp_mod = 0.0
        if vq:
            if vq.get("competition") == "Low":
                vq_comp_mod = 0.75
            elif vq.get("competition") in ("High", "Very high"):
                vq_comp_mod = -0.75
        raw_comp = 2.4 + subs_ease + non_giant_win_share * 2.2 + vq_comp_mod
        if len(win_vids) < 2 or len(clist) == 0:
            raw_comp = min(raw_comp, 4.5)
        competition_ease = clamp(raw_comp)

        # 5. Repeatability (Laplace-smoothed repeatable share among VALID sampled channels + median hits>=20k)
        n_valid = len(clist)
        n_rep = len(rep_chans)
        raw_rep_ratio = round(n_rep / n_valid, 3) if n_valid > 0 else 0.0
        smoothed_rep_rate = (n_rep + 0.5) / (n_valid + 2.0) if n_valid > 0 else 0.0
        med_hits_20k = statistics.median([c.get("strong_hits_20k") or 0 for c in clist]) if clist else 0.0
        if n_valid == 0:
            repeatability = 2.0
        else:
            repeatability = clamp(1.8 + smoothed_rep_rate * 6.0 + min(2.2, med_hits_20k * 0.25))

        scores = {
            "current_demand": current_demand,
            "growth_momentum": growth_momentum,
            "new_channel_opportunity": new_channel_opportunity,
            "competition_ease": competition_ease,
            "monetization_potential": prior["monetization_potential"],
            "production_feasibility": prior["production_feasibility"],
            "repeatability": repeatability,
            "long_term_sustainability": prior["long_term_sustainability"],
            "monetization_safety": prior["monetization_safety"],
        }

        weighted_total = round(sum(scores[k] * WEIGHTS[k] for k in WEIGHTS), 2)

        # Sensitivity profile totals
        sensitivity_scores = {
            pname: round(sum(scores[k] * w[k] for k in WEIGHTS), 2)
            for pname, w in SENSITIVITY_PROFILES.items()
        }

        # Specialized decision sub-indices
        fastest_ypp_idx = round(
            0.30 * new_channel_opportunity
            + 0.25 * growth_momentum
            + 0.20 * repeatability
            + 0.15 * prior["production_feasibility"]
            + 0.10 * prior["monetization_safety"],
            2,
        )
        long_term_rev_idx = round(
            0.35 * prior["monetization_potential"]
            + 0.25 * prior["long_term_sustainability"]
            + 0.20 * prior["monetization_safety"]
            + 0.10 * current_demand
            + 0.10 * competition_ease,
            2,
        )
        balance_idx = round(
            0.28 * prior["production_feasibility"]
            + 0.25 * new_channel_opportunity
            + 0.20 * prior["monetization_potential"]
            + 0.15 * repeatability
            + 0.12 * prior["monetization_safety"],
            2,
        )
        new_creator_idx = round(
            0.30 * new_channel_opportunity
            + 0.20 * competition_ease
            + 0.20 * repeatability
            + 0.15 * prior["production_feasibility"]
            + 0.15 * prior["monetization_safety"],
            2,
        )
        multi_idx = round(
            0.35 * prior["multi_channel_fit"]
            + 0.25 * repeatability
            + 0.20 * prior["production_feasibility"]
            + 0.20 * new_channel_opportunity,
            2,
        )

        # Transparent Data Quality / Confidence Score (0-100)
        q_notes = []
        dq_pts = 0
        dq_pts += min(35, n_valid * 5)
        dq_pts += min(25, len(v90))
        if vq is not None:
            dq_pts += 25
        else:
            q_notes.append("Not independently validated by vidIQ Search Companion (10/23 unaudited set).")
        if n_valid >= 4:
            dq_pts += 15
        elif n_valid >= 2:
            dq_pts += 7
            q_notes.append(f"Small valid audited channel sample (only {n_valid} valid channels after audit).")
        else:
            q_notes.append(f"Critical sample weakness: only {n_valid} valid niche channels retained after excluding off-topic noise.")
        if by_niche_stale[slug] > 0:
            q_notes.append(f"{by_niche_stale[slug]} stale (>90d) videos excluded from 90d velocity metrics.")
        if len(win_vids) < 5:
            q_notes.append(f"Only {len(win_vids)} winning (>=10k) valid videos in 90d window.")
        if not q_notes:
            q_notes.append("Strong multi-channel repeatability sample + direct vidIQ Search validation.")

        if dq_pts >= 80 and vq is not None and n_valid >= 6:
            dq_level = "High"
        elif dq_pts >= 60 and n_valid >= 4:
            dq_level = "Medium-High"
        elif dq_pts >= 40 and n_valid >= 2:
            dq_level = "Medium"
        else:
            dq_level = "Low"

        # Inspectable evidence links (top valid channels + top 90d videos)
        top_ev_chans = [
            {
                "channel_id": c["channel_id"],
                "channel_name": c["channel_name"],
                "channel_url": c["channel_url"],
                "subscriber_count": c.get("subscriber_count"),
                "median_views": c.get("median_views"),
                "strong_hits_20k": c.get("strong_hits_20k"),
                "repeatability_status": c.get("repeatability_status"),
                "narration_profile": c.get("narration_profile"),
            }
            for c in sorted(clist, key=lambda x: (x["repeatability_status"] != "repeatable_model", -(x.get("median_views") or 0)))[:5]
        ]
        top_ev_vids = [
            {
                "video_id": v["video_id"],
                "title": v["title"],
                "url": v["url"],
                "channel_name": v["channel_name"],
                "view_count": v["view_count"],
                "subscriber_count": v.get("subscriber_count"),
                "age_days": v.get("age_days"),
                "vph_display": v.get("vph_display"),
            }
            for v in sorted(v90, key=lambda x: -(x.get("view_count") or 0))[:5]
        ]

        score_breakdown = [
            {
                "criterion": "Current Demand (15%)",
                "key": "current_demand",
                "score": current_demand,
                "weight": 0.15,
                "provenance": "observed_formula",
                "formula": "1.5 + min(5.0, log10(med_vpd_90d + 10)*1.15) + min(3.5, log10(p90_views_90d + 100)*0.55 - 0.5)",
                "inputs": f"90d Median VPD={med_vpd_90}, 90d p90 Views={int(p90_views_90)}",
            },
            {
                "criterion": "Growth Momentum (15%)",
                "key": "growth_momentum",
                "score": growth_momentum,
                "weight": 0.15,
                "provenance": "observed_formula",
                "formula": "2.0 + min(4.2, log10(med_vpd_30d + 10)*0.95) + min(2.6, fresh_14d_ch*0.45) + min(1.2, share_30d*1.2)",
                "inputs": f"30d Med VPD={med_vpd_30}, <=14d >=10k Channels={len(fresh_14d_cids)}, 30d/90d Share={round(share_30d*100)}%",
            },
            {
                "criterion": "New Channel Opportunity (15%)",
                "key": "new_channel_opportunity",
                "score": new_channel_opportunity,
                "weight": 0.15,
                "provenance": "observed_formula",
                "formula": "1.8 + min(6.2, (<10k_rep*1.25 + 10-50k_rep*0.65)*0.95) + min(2.0, log10(med_small_V/S + 1)*1.2)",
                "inputs": f"<10k Rep={len(small_10k_rep)}, 10-50k Rep={len(small_10_50k_rep)}, Med <=50k V/S={med_small_vs}x",
            },
            {
                "criterion": "Competition Ease (10%)",
                "key": "competition_ease",
                "score": competition_ease,
                "weight": 0.10,
                "provenance": "observed_formula",
                "formula": "2.4 + subs_ease(win_med_subs) + non_giant_win_share*2.2 + centered_vidiq_comp (capped 4.5 if <2 win vids)",
                "inputs": f"Winning (>=10k) Med Subs={int(med_win_subs)}, Non-Giant Share={round(non_giant_win_share*100)}%, vidIQ Comp={vq.get('competition') if vq else 'Unaudited'}",
            },
            {
                "criterion": "Repeatability (10%)",
                "key": "repeatability",
                "score": repeatability,
                "weight": 0.10,
                "provenance": "observed_formula",
                "formula": "1.8 + ((rep_valid+0.5)/(valid+2.0))*6.0 + min(2.2, med_hits_20k*0.25) [2.0 if 0 valid]",
                "inputs": f"Valid Rep={n_rep}/{n_valid} ({round(raw_rep_ratio*100)}%), Med >=20k Hits={med_hits_20k}",
            },
            {
                "criterion": "Monetization Potential (15%)",
                "key": "monetization_potential",
                "score": prior["monetization_potential"],
                "weight": 0.15,
                "provenance": "estimate",
                "formula": "Analytical Tier-1 RPM category tier + observed >=8m long-form suitability",
                "inputs": f"{len(longs_8m)}/{len(v90)} 90d videos are >=8m LF; {prior['rpm_tier']}",
            },
            {
                "criterion": "Production Feasibility (10%)",
                "key": "production_feasibility",
                "score": prior["production_feasibility"],
                "weight": 0.10,
                "provenance": "estimate",
                "formula": "Analytical 8-stage solo capacity vs 21-28h/week & <=$25/vid Blender/Remotion/Three.js cap",
                "inputs": f"Format focus: {prior['format_focus']}",
            },
            {
                "criterion": "Long-Term Sustainability (5%)",
                "key": "long_term_sustainability",
                "score": prior["long_term_sustainability"],
                "weight": 0.05,
                "provenance": "estimate",
                "formula": "Analytical evergreen topic shelf-life & series compounding assessment",
                "inputs": "Evergreen search vs news/trend half-life",
            },
            {
                "criterion": "Monetization Safety (5%)",
                "key": "monetization_safety",
                "score": prior["monetization_safety"],
                "weight": 0.05,
                "provenance": "estimate",
                "formula": "Official YPP policy alignment (Reused, Inauthentic/silent-loop risk, Copyright, Suitability)",
                "inputs": "No format automatically guaranteed safe; manual YPP review applies",
            },
        ]

        scored.append({
            "slug": slug,
            "name": n["name"],
            "category": n["category"],
            "format_focus": prior["format_focus"],
            "rpm_tier": prior["rpm_tier"],
            "scores": scores,
            "weighted_total": weighted_total,
            "sensitivity_scores": sensitivity_scores,
            "indices": {
                "fastest_ypp": fastest_ypp_idx,
                "long_term_revenue": long_term_rev_idx,
                "difficulty_balance": balance_idx,
                "new_creator": new_creator_idx,
                "multi_channel": multi_idx,
            },
            "metrics": {
                "english_videos": len(v90),
                "videos_30d": len(v30),
                "stale_over_90d_excluded": by_niche_stale[slug],
                "excluded_videos": by_niche_excluded_vids[slug],
                "long_form_videos": len(longs90),
                "long_form_8m_plus": len(longs_8m),
                "shorts_videos": len(shorts90),
                "median_views": med_views_90,
                "median_views_per_day": med_vpd_90,
                "median_vpd_30d": med_vpd_30,
                "median_lf_views_per_day": med_lf_vpd_90,
                "max_views": max_views_90,
                "small_30d_breakouts": len(small_30d_cids),
                "small_10k_repeatable_channels": len(small_10k_rep),
                "small_repeatable_channels": len(small_50k_rep),
                "total_repeatable_channels": n_rep,
                "sampled_channels": n_valid,
                "excluded_channels": by_niche_excluded_chans[slug],
                "repeatable_ratio": raw_rep_ratio,
                "winning_videos_10k_plus": len(win_vids),
            },
            "vidiq_search": vq,
            "confidence": dq_level,
            "data_quality": {
                "level": dq_level,
                "score_0_100": min(100, dq_pts),
                "vidiq_validated": vq is not None,
                "valid_channels": n_valid,
                "excluded_channels": by_niche_excluded_chans[slug],
                "v90_count": len(v90),
                "v30_count": len(v30),
                "notes": q_notes,
            },
            "score_breakdown": score_breakdown,
            "evidence_channels": top_ev_chans,
            "evidence_videos": top_ev_vids,
            "risks": prior["risks"],
            "shortlisted": False,
        })

    # Assign ranks across all 6 decision dimensions + 5 sensitivity profiles
    def assign_rank(key_fn, field_name, target="ranks"):
        ordered = sorted(scored, key=key_fn, reverse=True)
        for idx, item in enumerate(ordered, 1):
            item.setdefault(target, {})[field_name] = idx

    assign_rank(lambda x: x["weighted_total"], "overall")
    assign_rank(lambda x: x["indices"]["fastest_ypp"], "fastest_ypp")
    assign_rank(lambda x: x["indices"]["long_term_revenue"], "long_term_revenue")
    assign_rank(lambda x: x["indices"]["difficulty_balance"], "difficulty_balance")
    assign_rank(lambda x: x["indices"]["new_creator"], "new_creator")
    assign_rank(lambda x: x["indices"]["multi_channel"], "multi_channel")

    for pname in SENSITIVITY_PROFILES:
        assign_rank(lambda x, p=pname: x["sensitivity_scores"][p], pname, target="sensitivity_ranks")

    scored.sort(key=lambda x: x["ranks"]["overall"])
    for item in scored[:5]:
        item["shortlisted"] = True

    sensitivity_payload = {
        "profiles": {
            "baseline": {"label": "Audited Baseline (65% Empirical / 35% Analytical)", "weights": SENSITIVITY_PROFILES["baseline"]},
            "equal_weights": {"label": "Equal Weights (11.1% each)", "weights": SENSITIVITY_PROFILES["equal_weights"]},
            "empirical_only": {"label": "100% Observed Formula Criteria (0% Subjective Priors)", "weights": SENSITIVITY_PROFILES["empirical_only"]},
            "revenue_and_safety_heavy": {"label": "Revenue, Sustainability & Policy Safety Heavy", "weights": SENSITIVITY_PROFILES["revenue_and_safety_heavy"]},
            "zero_sub_fast_ypp": {"label": "Zero-Sub Creator & Fast YPP Heavy", "weights": SENSITIVITY_PROFILES["zero_sub_fast_ypp"]},
        },
        "top_5_by_profile": {
            pname: [
                {
                    "rank": idx + 1,
                    "slug": item["slug"],
                    "name": item["name"],
                    "score": item["sensitivity_scores"][pname],
                }
                for idx, item in enumerate(sorted(scored, key=lambda x: -x["sensitivity_scores"][pname])[:5])
            ]
            for pname in SENSITIVITY_PROFILES
        },
        "niche_rank_matrix": [
            {
                "slug": item["slug"],
                "name": item["name"],
                "baseline_rank": item["ranks"]["overall"],
                "baseline_score": item["weighted_total"],
                "ranks": item["sensitivity_ranks"],
                "scores": item["sensitivity_scores"],
                "min_rank": min(item["sensitivity_ranks"].values()),
                "max_rank": max(item["sensitivity_ranks"].values()),
                "rank_spread": max(item["sensitivity_ranks"].values()) - min(item["sensitivity_ranks"].values()),
            }
            for item in scored
        ],
    }

    (NICHE_DIR / "niche_scores.json").write_text(json.dumps(scored, indent=2, ensure_ascii=False), encoding="utf-8")
    (PROCESSED_DIR / "niches_scored.json").write_text(json.dumps(scored, indent=2, ensure_ascii=False), encoding="utf-8")
    (NICHE_DIR / "sensitivity_analysis.json").write_text(json.dumps(sensitivity_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"{'RK':2s} | {'NICHE':28s} | {'TOT':5s} | {'<10k':4s} | {'<=50':4s} | {'v90':3s} | {'v30':3s} | {'DQ':11s} | {'VQ':3s} | {'MIN-MAX RK'}")
    print("-" * 102)
    for x in scored:
        m = x["metrics"]
        r = x["ranks"]
        s_rks = list(x["sensitivity_ranks"].values())
        mark = "*" if x["shortlisted"] else " "
        vq_flag = "YES" if x["data_quality"]["vidiq_validated"] else "NO"
        print(
            f"{r['overall']:2d}{mark}| {x['slug']:28s} | {x['weighted_total']:5.2f} | "
            f"{m['small_10k_repeatable_channels']:4d} | {m['small_repeatable_channels']:4d} | "
            f"{m['english_videos']:3d} | {m['videos_30d']:3d} | {x['confidence']:11s} | {vq_flag:3s} | #{min(s_rks)}-#{max(s_rks)}"
        )


if __name__ == "__main__":
    main()
