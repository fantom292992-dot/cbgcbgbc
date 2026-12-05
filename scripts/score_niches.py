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

# Domain assessments grounded in verified YPP policy, public US/UK/CA/AU RPM tiers,
# and creator's exact toolkit (3-4h/day, <=$25/vid, Blender/Three.js/Remotion/AI/English voice).
DOMAIN_PRIORS = {
    "3d-engineering-explainers": {
        "monetization_potential": 8.6,
        "production_feasibility": 8.0,
        "long_term_sustainability": 9.2,
        "monetization_safety": 9.4,
        "competition_adj": 0.6,
        "rpm_tier": "High Tech/Education ($7-$15 LF est.)",
        "format_focus": "Long-Form + Modular Shorts",
        "multi_channel_fit": 8.4,
        "risks": [
            "3D CAD/Blender modeling of complex mechanisms can exceed 3-4h/day without modular asset libraries.",
            "Lower pure search turnover on sub-topics if titles are overly technical instead of curiosity-framed."
        ],
    },
    "extreme-survival-scenarios": {
        "monetization_potential": 7.4,
        "production_feasibility": 8.2,
        "long_term_sustainability": 7.8,
        "monetization_safety": 8.5,
        "competition_adj": 0.6,
        "rpm_tier": "General Edutainment ($5-$10 LF / $0.08-$0.22 Shorts est.)",
        "format_focus": "Hybrid (Long-Form + Shorts)",
        "multi_channel_fit": 9.0,
        "risks": [
            "Established giants (What If, Zack D. style Shorts) compete heavily on generic topics; requires sharper 3D simulation framing.",
            "Shorts-heavy channels risk lower blended RPM if not anchored by 8+ minute long-form uploads."
        ],
    },
    "prehistoric-paleo-3d": {
        "monetization_potential": 7.6,
        "production_feasibility": 8.0,
        "long_term_sustainability": 8.2,
        "monetization_safety": 9.0,
        "competition_adj": 0.8,
        "rpm_tier": "Science/Documentary ($6-$11 LF est.)",
        "format_focus": "Long-Form + Shorts",
        "multi_channel_fit": 8.2,
        "risks": [
            "Narrower total TAM than broad engineering/survival; must expand into deep-sea, Ice Age, and speculative evolution.",
            "Requires building a reusable rigged 3D creature/biome library upfront."
        ],
    },
    "monte-carlo-simulations": {
        "monetization_potential": 7.5,
        "production_feasibility": 8.8,
        "long_term_sustainability": 7.6,
        "monetization_safety": 7.8,
        "competition_adj": 0.7,
        "rpm_tier": "Science/Tech Simulation ($6-$12 LF / $0.07-$0.20 Shorts est.)",
        "format_focus": "Hybrid (Three.js/Blender LF + Shorts)",
        "multi_channel_fit": 8.8,
        "risks": [
            "Silent or un-narrated physics loops risk YouTube Inauthentic/Repetitious policy rejection—MUST include original voiceover & analytical commentary.",
            "Low exact keyword search volume; relies heavily on Browse/Suggested CTR & compelling experiment premises."
        ],
    },
    "internet-culture-docs": {
        "monetization_potential": 7.2,
        "production_feasibility": 8.0,
        "long_term_sustainability": 7.4,
        "monetization_safety": 6.4,
        "competition_adj": 0.0,
        "rpm_tier": "Entertainment/Tech Docs ($4-$9 LF est.)",
        "format_focus": "Long-Form (18-40 min)",
        "multi_channel_fit": 6.8,
        "risks": [
            "Heavy reliance on third-party creator clips/screenshots increases Copyright Claim & Reused Content scrutiny.",
            "Topic shelf life can be news-dependent; defamation/harassment guidelines apply on drama topics."
        ],
    },
    "medical-3d-anatomy": {
        "monetization_potential": 8.4,
        "production_feasibility": 7.0,
        "long_term_sustainability": 8.8,
        "monetization_safety": 7.8,
        "competition_adj": 0.0,
        "rpm_tier": "Health/Medical Education ($8-$16 LF est.)",
        "format_focus": "Hybrid (Shorts + 8-12m LF)",
        "multi_channel_fit": 7.6,
        "risks": [
            "Medical misinformation / graphic anatomy demonetization triggers if visuals look gory instead of clean stylized 3D.",
            "Discovery sample revealed meta-AI tutorial noise and heavy Shorts skew; pure 3D medical long-form requires higher anatomical accuracy."
        ],
    },
    "animated-storytelling": {
        "monetization_potential": 6.5,
        "production_feasibility": 6.8,
        "long_term_sustainability": 8.0,
        "monetization_safety": 8.6,
        "competition_adj": 0.0,
        "rpm_tier": "Entertainment/Animation ($3.50-$7 LF / $0.05-$0.14 Shorts est.)",
        "format_focus": "Shorts-Skewed / Short Films",
        "multi_channel_fit": 7.8,
        "risks": [
            "Long-form narrative animation is labor-intensive (>15-25h/video) unless tightly constrained to stylized motion-comic or AI-assisted workflows.",
            "Lower advertiser intent and RPM than education/tech/finance."
        ],
    },
    "history-visual-docs": {
        "monetization_potential": 7.8,
        "production_feasibility": 7.6,
        "long_term_sustainability": 9.0,
        "monetization_safety": 8.6,
        "competition_adj": 0.2,
        "rpm_tier": "History/Documentary ($6-$12 LF est.)",
        "format_focus": "Long-Form (12-25 min)",
        "multi_channel_fit": 7.5,
        "risks": [
            "War/conflict topics risk yellow-icon limited ads unless framed strictly educationally.",
            "Crowded established incumbents (Oversimplified, Kings and Generals, Animated History)."
        ],
    },
    "architecture-megaprojects": {
        "monetization_potential": 8.4,
        "production_feasibility": 7.3,
        "long_term_sustainability": 8.6,
        "monetization_safety": 8.6,
        "competition_adj": 0.2,
        "rpm_tier": "Engineering/Real Estate ($7-$14 LF est.)",
        "format_focus": "Long-Form + Shorts",
        "multi_channel_fit": 7.6,
        "risks": [
            "Heavy use of third-party drone/construction B-roll invites Reused Content risk unless paired with original 3D spatial overlays & analytical scripting."
        ],
    },
    "ai-agent-experiments": {
        "monetization_potential": 8.5,
        "production_feasibility": 7.8,
        "long_term_sustainability": 7.0,
        "monetization_safety": 8.8,
        "competition_adj": 0.4,
        "rpm_tier": "AI/Tech ($8-$16 LF est.)",
        "format_focus": "Long-Form (10-25 min)",
        "multi_channel_fit": 7.4,
        "risks": [
            "Fast model obsolescence; Shorts hashtag feeds contain spam noise.",
            "Requires genuine custom code/simulation runs rather than shallow ChatGPT prompt hype."
        ],
    },
    "visual-facts-scale-shorts": {
        "monetization_potential": 4.2,
        "production_feasibility": 8.6,
        "long_term_sustainability": 6.4,
        "monetization_safety": 7.4,
        "competition_adj": 0.2,
        "rpm_tier": "Shorts Fact Pool ($0.04-$0.12 Shorts est.)",
        "format_focus": "Shorts-Dominated",
        "multi_channel_fit": 8.8,
        "risks": [
            "Severe revenue dilution on Shorts ($0.04-$0.12 RPM requires ~10M+ monthly views for meaningful income).",
            "High template similarity risks Inauthentic Content flags if narration/commentary is minimal."
        ],
    },
    "pop-culture-media-essays": {
        "monetization_potential": 5.6,
        "production_feasibility": 7.2,
        "long_term_sustainability": 7.0,
        "monetization_safety": 4.2,
        "competition_adj": -0.8,
        "rpm_tier": "Film/Pop Culture ($3.50-$7 LF est.)",
        "format_focus": "Long-Form + Clip Shorts",
        "multi_channel_fit": 5.5,
        "risks": [
            "SEVERE copyright & Content ID claim exposure from studio film/TV footage; clip-based Shorts (e.g. Just Scoopz) face high Reused Content demonetization risk."
        ],
    },
    "science-physics-simulations": {
        "monetization_potential": 8.0,
        "production_feasibility": 7.2,
        "long_term_sustainability": 9.0,
        "monetization_safety": 9.2,
        "competition_adj": 0.0,
        "rpm_tier": "Science Education ($6-$12 LF est.)",
        "format_focus": "Long-Form + Shorts",
        "multi_channel_fit": 7.6,
        "risks": [
            "Lower median 30d velocity in broad search compared to narrative/survival hooks unless framed around vivid curiosity questions."
        ],
    },
    "geography-geopolitics-maps": {
        "monetization_potential": 8.2,
        "production_feasibility": 7.8,
        "long_term_sustainability": 8.8,
        "monetization_safety": 8.5,
        "competition_adj": -0.2,
        "rpm_tier": "Geopolitics/Economics ($7-$13 LF est.)",
        "format_focus": "Long-Form + Map Shorts",
        "multi_channel_fit": 7.8,
        "risks": [
            "Strong established competition (RealLifeLore, Johnny Harris clones); sensitive border/conflict topics can trigger limited ads."
        ],
    },
    "evergreen-news-explainers": {
        "monetization_potential": 8.6,
        "production_feasibility": 7.2,
        "long_term_sustainability": 8.2,
        "monetization_safety": 8.0,
        "competition_adj": -0.3,
        "rpm_tier": "Macro/Economics ($8-$15 LF est.)",
        "format_focus": "Long-Form (12-25 min)",
        "multi_channel_fit": 6.8,
        "risks": [
            "Requires fast turnaround on macro news hooks and heavy stock/archival sourcing."
        ],
    },
    "gaming-essays-challenges": {
        "monetization_potential": 5.0,
        "production_feasibility": 7.5,
        "long_term_sustainability": 7.5,
        "monetization_safety": 7.8,
        "competition_adj": -0.6,
        "rpm_tier": "Gaming ($1.80-$4.50 LF est.)",
        "format_focus": "Long-Form (15-45 min)",
        "multi_channel_fit": 6.2,
        "risks": [
            "Lowest long-form Tier-1 RPM among major categories; extreme saturation among commentary creators."
        ],
    },
    "ai-tech-workflows": {
        "monetization_potential": 9.0,
        "production_feasibility": 8.4,
        "long_term_sustainability": 6.8,
        "monetization_safety": 8.8,
        "competition_adj": -0.5,
        "rpm_tier": "B2B SaaS/AI ($10-$20 LF est.)",
        "format_focus": "Long-Form (8-18 min)",
        "multi_channel_fit": 6.5,
        "risks": [
            "Rapid tutorial decay (tools change monthly) and heavy competition from established AI creators and official brand channels."
        ],
    },
    "psychology-behavior-essays": {
        "monetization_potential": 7.4,
        "production_feasibility": 8.0,
        "long_term_sustainability": 8.4,
        "monetization_safety": 8.2,
        "competition_adj": -0.4,
        "rpm_tier": "Self-Dev/Psychology ($5-$10 LF est.)",
        "format_focus": "Long-Form",
        "multi_channel_fit": 7.2,
        "risks": [
            "Saturated 'dark psychology' low-effort faceless channels; standing out requires academic rigor and distinct visual craft."
        ],
    },
    "disasters-mysteries-3d": {
        "monetization_potential": 7.4,
        "production_feasibility": 6.6,
        "long_term_sustainability": 8.4,
        "monetization_safety": 7.6,
        "competition_adj": -0.2,
        "rpm_tier": "Documentary ($5-$10 LF est.)",
        "format_focus": "Long-Form (15-35 min)",
        "multi_channel_fit": 6.6,
        "risks": [
            "High 3D environment reconstruction effort (can exceed 3-4h/day); tragic accident topics risk advertiser suitability limits."
        ],
    },
    "business-finance-breakdowns": {
        "monetization_potential": 9.4,
        "production_feasibility": 7.4,
        "long_term_sustainability": 8.8,
        "monetization_safety": 8.6,
        "competition_adj": -0.8,
        "rpm_tier": "Finance/Business ($10-$22 LF est.)",
        "format_focus": "Long-Form (12-25 min)",
        "multi_channel_fit": 6.5,
        "risks": [
            "Brutal English Tier-1 saturation (MagnatesMedia, Moon, SunnyV2 clones); initial discovery yielded only 1 repeatable English <50k channel."
        ],
    },
    "visual-math-cs-education": {
        "monetization_potential": 8.2,
        "production_feasibility": 7.2,
        "long_term_sustainability": 9.2,
        "monetization_safety": 9.6,
        "competition_adj": 0.4,
        "rpm_tier": "STEM Education ($7-$13 LF est.)",
        "format_focus": "Long-Form (Manim/Code)",
        "multi_channel_fit": 6.8,
        "risks": [
            "Smaller mass-market ceiling than visual storytelling/engineering; high scripting rigor."
        ],
    },
    "military-aerospace-3d": {
        "monetization_potential": 8.0,
        "production_feasibility": 6.8,
        "long_term_sustainability": 8.4,
        "monetization_safety": 7.4,
        "competition_adj": -0.2,
        "rpm_tier": "Defense/Tech ($6-$12 LF est.)",
        "format_focus": "Long-Form + Shorts",
        "multi_channel_fit": 7.0,
        "risks": [
            "Weaponry/conflict themes face frequent limited-ad flags; complex CAD models require heavy Blender hours."
        ],
    },
    "cybersecurity-forensics": {
        "monetization_potential": 8.8,
        "production_feasibility": 7.0,
        "long_term_sustainability": 8.6,
        "monetization_safety": 7.6,
        "competition_adj": -0.5,
        "rpm_tier": "Cybersecurity/Tech ($8-$16 LF est.)",
        "format_focus": "Long-Form (15-30 min)",
        "multi_channel_fit": 6.2,
        "risks": [
            "Zero small repeatable English channels surfaced in discovery sample; hacking demonstrations require strict educational framing to avoid policy strikes."
        ],
    },
}


def clamp(x, lo=1.0, hi=10.0):
    return round(max(lo, min(hi, x)), 2)


def main():
    vids = json.load(open(PROCESSED_DIR / "videos_enriched.json", encoding="utf-8"))
    chans = json.load(open(PROCESSED_DIR / "channels_enriched.json", encoding="utf-8"))
    meta = json.load(open(PROCESSED_DIR / "niches_meta.json", encoding="utf-8"))
    vidiq_list = json.load(open(RAW_DIR / "vidiq_search.json", encoding="utf-8")) if (RAW_DIR / "vidiq_search.json").exists() else []
    vidiq_map = {x["niche_slug"]: x for x in vidiq_list}

    chan_map = {c["channel_id"]: c for c in chans}
    by_niche = defaultdict(list)
    for v in vids:
        if v.get("is_english_tier1", True):
            by_niche[v["niche_slug"]].append(v)

    scored = []
    for n in meta:
        slug = n["slug"]
        nv = by_niche[slug]
        prior = DOMAIN_PRIORS[slug]
        vq = vidiq_map.get(slug)

        longs = [v for v in nv if v["format"] == "long_form"]
        shorts = [v for v in nv if v["format"] == "shorts"]
        longs_8m = [v for v in longs if (v.get("duration_sec") or 0) >= 480]

        views_arr = [v["view_count"] for v in nv if v.get("view_count") is not None]
        vpd_arr = [v["views_per_day"] for v in nv if v.get("views_per_day") is not None]
        lf_vpd_arr = [v["views_per_day"] for v in longs if v.get("views_per_day") is not None]
        ratios = [v["views_to_subs_ratio"] for v in nv if v.get("views_to_subs_ratio") is not None and (v.get("subscriber_count") or 0) >= 200]

        med_views = round(statistics.median(views_arr), 1) if views_arr else 0
        med_vpd = round(statistics.median(vpd_arr), 1) if vpd_arr else 0
        med_lf_vpd = round(statistics.median(lf_vpd_arr), 1) if lf_vpd_arr else 0
        max_views = max(views_arr) if views_arr else 0

        small_30d = [v for v in nv if (v.get("age_days") or 999) <= 35 and (v.get("subscriber_count") or 999999) <= 50000 and (v.get("view_count") or 0) >= 20000]
        small_30d_chans = {v.get("channel_id") for v in small_30d if v.get("channel_id")}
        small_rep_cids = set()
        all_rep_cids = set()
        sampled_cids = set()
        for v in nv:
            cid = v.get("channel_id")
            ch = chan_map.get(cid)
            if ch:
                sampled_cids.add(cid)
                if ch["repeatability_status"] == "repeatable_model":
                    all_rep_cids.add(cid)
                    if ch["channel_tier"] in ("nano_<1k", "emerging_1k_10k", "small_10k_50k"):
                        small_rep_cids.add(cid)

        # Objective signal transformations (1-10 scale)
        # Current Demand: log scale of median VPD + max views + vidIQ volume boost
        demand_raw = 3.0 + min(5.5, math.log10(max(10, med_vpd + 10)) * 1.3) + (1.2 if max_views >= 2_000_000 else (0.6 if max_views >= 500_000 else 0.0))
        if vq and vq.get("volume") in ("Very high", "High"):
            demand_raw += 1.0
        current_demand = clamp(demand_raw)

        # Growth Momentum: unique small 30d breakout channels + recent 7d turnover + med_lf_vpd
        recent_7d = len({v.get("channel_id") for v in nv if (v.get("age_days") or 999) <= 14 and (v.get("view_count") or 0) >= 10000})
        growth_raw = 3.0 + min(4.2, len(small_30d_chans) * 0.40) + min(2.0, recent_7d * 0.35) + (0.6 if med_lf_vpd >= 500 else 0.0)
        if vq and vq.get("last_7_days", "").startswith(("2/", "3/")):
            growth_raw += 0.6
        growth_momentum = clamp(growth_raw)

        # Opportunity for New Channels: small repeatable channels (<50k) + unique small 30d breakouts
        opp_raw = 2.6 + min(5.0, len(small_rep_cids) * 0.55) + min(2.4, len(small_30d_chans) * 0.25)
        new_channel_opportunity = clamp(opp_raw)

        # Competition Ease (higher = easier entry / less saturated)
        comp_base = 5.6 + prior["competition_adj"]
        if vq:
            if vq.get("competition") == "Low":
                comp_base += 1.8
            elif vq.get("competition") == "Medium":
                comp_base += 0.6
            # Lower avg_subs in search results signals lower barrier
            avg_subs_str = (vq.get("avg_subs") or "").upper()
            if "K" in avg_subs_str and "M" not in avg_subs_str:
                comp_base += 0.9
        if len(small_rep_cids) >= 5:
            comp_base += 0.8
        competition_ease = clamp(comp_base)

        # Repeatability: ratio of repeatable channels + number of small repeatable models
        rep_ratio = (len(all_rep_cids) / len(sampled_cids)) if sampled_cids else 0.3
        repeatability = clamp(3.5 + rep_ratio * 4.0 + min(2.5, len(small_rep_cids) * 0.28))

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

        # Specialized ranking sub-indices (analytical composites)
        # 1. Fastest YPP: favors new_channel_opp (30%), growth_momentum (25%), repeatability (20%), production_feasibility (15%), safety (10%)
        fastest_ypp_idx = round(
            0.30 * new_channel_opportunity + 0.25 * growth_momentum + 0.20 * repeatability
            + 0.15 * prior["production_feasibility"] + 0.10 * prior["monetization_safety"], 2
        )
        # 2. Long-term ad revenue: monetization (35%), long_term_sustainability (25%), safety (20%), demand (10%), competition (10%)
        long_term_rev_idx = round(
            0.35 * prior["monetization_potential"] + 0.25 * prior["long_term_sustainability"]
            + 0.20 * prior["monetization_safety"] + 0.10 * current_demand + 0.10 * competition_ease, 2
        )
        # 3. Balance of production difficulty & opportunity
        balance_idx = round(
            0.28 * prior["production_feasibility"] + 0.25 * new_channel_opportunity
            + 0.20 * prior["monetization_potential"] + 0.15 * repeatability + 0.12 * prior["monetization_safety"], 2
        )
        # 4. Best for completely new creator: new_channel_opp (30%), competition_ease (20%), repeatability (20%), production_feasibility (15%), safety (15%)
        new_creator_idx = round(
            0.30 * new_channel_opportunity + 0.20 * competition_ease + 0.20 * repeatability
            + 0.15 * prior["production_feasibility"] + 0.15 * prior["monetization_safety"], 2
        )
        # 5. Best for multi-channel scaling
        multi_idx = round(
            0.35 * prior["multi_channel_fit"] + 0.25 * repeatability + 0.20 * prior["production_feasibility"]
            + 0.20 * new_channel_opportunity, 2
        )

        confidence = "High" if (len(sampled_cids) >= 8 and vq is not None) else ("Medium-High" if len(sampled_cids) >= 6 or vq is not None else "Medium")

        scored.append({
            "slug": slug,
            "name": n["name"],
            "category": n["category"],
            "format_focus": prior["format_focus"],
            "rpm_tier": prior["rpm_tier"],
            "scores": scores,
            "weighted_total": weighted_total,
            "indices": {
                "fastest_ypp": fastest_ypp_idx,
                "long_term_revenue": long_term_rev_idx,
                "difficulty_balance": balance_idx,
                "new_creator": new_creator_idx,
                "multi_channel": multi_idx,
            },
            "metrics": {
                "english_videos": len(nv),
                "long_form_videos": len(longs),
                "long_form_8m_plus": len(longs_8m),
                "shorts_videos": len(shorts),
                "median_views": med_views,
                "median_views_per_day": med_vpd,
                "median_lf_views_per_day": med_lf_vpd,
                "max_views": max_views,
                "small_30d_breakouts": len(small_30d),
                "small_repeatable_channels": len(small_rep_cids),
                "total_repeatable_channels": len(all_rep_cids),
                "sampled_channels": len(sampled_cids),
                "repeatable_ratio": round(rep_ratio, 3),
            },
            "vidiq_search": vq,
            "confidence": confidence,
            "risks": prior["risks"],
            "shortlisted": False,
        })

    # Assign ranks across all 6 dimensions
    def assign_rank(key_fn, field_name):
        ordered = sorted(scored, key=key_fn, reverse=True)
        for idx, item in enumerate(ordered, 1):
            item.setdefault("ranks", {})[field_name] = idx

    assign_rank(lambda x: x["weighted_total"], "overall")
    assign_rank(lambda x: x["indices"]["fastest_ypp"], "fastest_ypp")
    assign_rank(lambda x: x["indices"]["long_term_revenue"], "long_term_revenue")
    assign_rank(lambda x: x["indices"]["difficulty_balance"], "difficulty_balance")
    assign_rank(lambda x: x["indices"]["new_creator"], "new_creator")
    assign_rank(lambda x: x["indices"]["multi_channel"], "multi_channel")

    scored.sort(key=lambda x: x["ranks"]["overall"])
    # Mark Top 5 Overall as shortlisted
    for item in scored[:5]:
        item["shortlisted"] = True

    (NICHE_DIR / "niche_scores.json").write_text(json.dumps(scored, indent=2, ensure_ascii=False), encoding="utf-8")
    (PROCESSED_DIR / "niches_scored.json").write_text(json.dumps(scored, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"{'RK':2s} | {'NICHE':30s} | {'TOT':5s} | {'DEM':4s} | {'GRW':4s} | {'NEW':4s} | {'CMP':4s} | {'MON':4s} | {'PRD':4s} | {'REP':4s} | {'SAF':4s} | {'YPP':2s} | {'REV':2s} | {'BAL':2s}")
    print("-" * 105)
    for x in scored:
        s = x["scores"]
        r = x["ranks"]
        mark = "*" if x["shortlisted"] else " "
        print(f"{r['overall']:2d}{mark}| {x['slug']:30s} | {x['weighted_total']:5.2f} | {s['current_demand']:4.1f} | {s['growth_momentum']:4.1f} | {s['new_channel_opportunity']:4.1f} | {s['competition_ease']:4.1f} | {s['monetization_potential']:4.1f} | {s['production_feasibility']:4.1f} | {s['repeatability']:4.1f} | {s['monetization_safety']:4.1f} | #{r['fastest_ypp']:<2d}| #{r['long_term_revenue']:<2d}| #{r['difficulty_balance']:<2d}")


if __name__ == "__main__":
    main()
