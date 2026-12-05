import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "research" / "processed-data"
NICHE_DIR = ROOT / "research" / "niche-analysis"
SOURCES_DIR = ROOT / "research" / "sources"


def simulate_ypp_curve(uploads_per_month, views_per_upload, avd_min, subs_per_1k, is_shorts=False):
    """Deterministic month-by-month 12-month growth simulation from repeatable median assumptions."""
    months = []
    cum_views = 0
    cum_hours = 0.0
    cum_subs = 0
    ramps = [0.35, 0.55, 0.75, 0.90, 1.0, 1.05, 1.1, 1.15, 1.2, 1.25, 1.3, 1.35]
    tier1_month = None
    tier2_month = None
    watch_4k_month = None
    subs_1k_month = None

    monthly_shorts_views = []
    for m in range(1, 13):
        mv = int(round(uploads_per_month * views_per_upload * ramps[m - 1]))
        cum_views += mv
        if is_shorts:
            monthly_shorts_views.append(mv)
            rolling_90d = sum(monthly_shorts_views[-3:])
            m_hours = 0.0
        else:
            m_hours = mv * (avd_min / 60.0)
            cum_hours += m_hours
            rolling_90d = 0
        cum_subs += int(round((mv / 1000.0) * subs_per_1k))

        if not is_shorts and watch_4k_month is None and cum_hours >= 4000:
            watch_4k_month = m
        if subs_1k_month is None and cum_subs >= 1000:
            subs_1k_month = m

        if tier1_month is None:
            if is_shorts:
                if cum_subs >= 500 and rolling_90d >= 3_000_000:
                    tier1_month = m
            else:
                if cum_subs >= 500 and cum_hours >= 3000:
                    tier1_month = m
        if tier2_month is None:
            if is_shorts:
                if cum_subs >= 1000 and rolling_90d >= 10_000_000:
                    tier2_month = m
            else:
                if cum_subs >= 1000 and cum_hours >= 4000:
                    tier2_month = m

        months.append({
            "month": m,
            "monthly_views": mv,
            "cumulative_views": cum_views,
            "cumulative_watch_hours": round(cum_hours, 1),
            "rolling_90d_shorts_views": rolling_90d if is_shorts else None,
            "cumulative_subs": cum_subs,
        })

    if not is_shorts:
        if watch_4k_month and (subs_1k_month is None or subs_1k_month > watch_4k_month):
            binding_bottleneck = "1,000 subscribers (4,000 watch hours reached earlier)"
        elif subs_1k_month and (watch_4k_month is None or watch_4k_month > subs_1k_month):
            binding_bottleneck = "4,000 watch hours (1,000 subs reached earlier)"
        else:
            binding_bottleneck = "Not reached inside 12-month horizon"
    else:
        binding_bottleneck = "10M rolling 90-day qualified Shorts views"

    return {
        "tier1_month": tier1_month,
        "tier2_month": tier2_month,
        "watch_4k_month": watch_4k_month,
        "subs_1k_month": subs_1k_month,
        "binding_bottleneck": binding_bottleneck,
        "trajectory": months,
    }


def main():
    policies = json.loads((SOURCES_DIR / "ypp_policies.json").read_text(encoding="utf-8"))
    niches = json.loads((PROCESSED_DIR / "niches_scored.json").read_text(encoding="utf-8"))
    sensitivity = json.loads((NICHE_DIR / "sensitivity_analysis.json").read_text(encoding="utf-8"))
    audit_summary = json.loads((PROCESSED_DIR / "audit_summary.json").read_text(encoding="utf-8"))
    niche_map = {n["slug"]: n for n in niches}

    # Phase 5A: Audited Monetization & YPP Models (with calibrated <10k sub conversion rates)
    monetization_entries = [
        {
            "niche_slug": "extreme-survival-scenarios",
            "niche_name": niche_map["extreme-survival-scenarios"]["name"],
            "primary_format": "Long-Form (8-12 min) + Linked Teaser Shorts",
            "rpm_estimates_usd": {
                "long_form_conservative": 3.50,
                "long_form_moderate": 5.80,
                "long_form_optimistic": 9.50,
                "shorts_conservative": 0.05,
                "shorts_moderate": 0.11,
                "shorts_optimistic": 0.20,
                "provenance": "uncertain_industry_estimate",
                "source_basis": "Uncertain industry estimate: general US/UK/CA/AU edutainment range derived from secondary creator disclosures (AIR Media-Tech public Shorts vs LF guides). Actual private Studio RPM varies widely by viewer age and non-Tier-1 spillover.",
            },
            "revenue_scenarios_at_scale": {
                "conservative_monthly_usd": 525,    # 150k * $3.50
                "moderate_monthly_usd": 2320,      # 400k * $5.80
                "optimistic_monthly_usd": 7600,    # 800k * $9.50
                "assumptions": "Uncertain estimate at 150k / 400k / 800k monthly Tier-1 LF views; assumes >80% Tier-1 audience. No revenue guaranteed.",
            },
            "safety_score": 8.5,
            "safety_factors": {
                "copyright_exposure": "Low (100% original Blender low-poly / 2D scenes & Remotion charts)",
                "third_party_footage_reliance": "None to Minimal",
                "original_narration": "Yes (own English voiceover ~165-171 WPM)",
                "original_scripting": "Yes (custom survival constraints & escalation)",
                "original_animation": "Yes (Blender + Remotion HUD)",
                "transformative_contribution": "Very High (original educational simulation & survival mechanics)",
                "repetitiveness_risk": "Low (each constraint creates distinct physics/biology mechanics)",
                "reused_content_risk": "Very Low",
                "inauthentic_content_risk": "Low when narrated; HIGH if silent compilation without voiceover",
                "ai_disclosure_needed": "No for stylized 3D/2D; Yes ONLY if realistic synthetic scenes or Higgsfield face-swap are used",
            },
            "safety_remediation": [
                "Keep injury/survival outcomes stylized and clinical (oxygen/health bars like Mr. Extinct) rather than graphic gore to avoid limited-ad yellow icons.",
                "Never guarantee automatic YPP approval: every channel undergoes manual human review where continuous original narration + script value must be unmistakable.",
                "Add clear mid-video and end-screen subscribe calls because observed <10k survival channels convert only ~1.2-4.3 subs per 1,000 views.",
            ],
            "ypp_scenarios": {
                "format_modeled": "Solo Long-Form Primary (6 uploads/mo @ ~13.5h/vid = ~20h/wk, 4.8-min AVD, calibrated 2.0/3.0/4.2 subs per 1k views)",
                "pessimistic": {
                    "assumptions": "6 uploads/mo @ 4,500 views/video, 4.2 min AVD, 2.0 subs/1k views (matches low end of observed Mr. Extinct 1.5/1k & What1fy 1.7/1k)",
                    **simulate_ypp_curve(6, 4500, 4.2, 2.0, is_shorts=False),
                },
                "realistic": {
                    "assumptions": "6 uploads/mo @ 14,000 views/video (below What1fy 51.5k & Possiblo 21k medians), 4.8 min AVD, 3.0 subs/1k views",
                    **simulate_ypp_curve(6, 14000, 4.8, 3.0, is_shorts=False),
                },
                "optimistic": {
                    "assumptions": "6 uploads/mo @ 32,000 views/video (matching Mr. Extinct observed median), 5.2 min AVD, 4.2 subs/1k views (Possiblo 4.27/1k)",
                    **simulate_ypp_curve(6, 32000, 5.2, 4.2, is_shorts=False),
                },
            },
        },
        {
            "niche_slug": "prehistoric-paleo-3d",
            "niche_name": niche_map["prehistoric-paleo-3d"]["name"],
            "primary_format": "Long-Form (8-16 min) + Linked Prehistoric Shorts",
            "rpm_estimates_usd": {
                "long_form_conservative": 4.50,
                "long_form_moderate": 7.20,
                "long_form_optimistic": 11.00,
                "shorts_conservative": 0.05,
                "shorts_moderate": 0.10,
                "shorts_optimistic": 0.18,
                "provenance": "uncertain_industry_estimate",
                "source_basis": "Uncertain industry estimate: Science/Nature Documentary Tier-1 range; young-skewing dinosaur Shorts pull blended RPM down if Shorts-heavy.",
            },
            "revenue_scenarios_at_scale": {
                "conservative_monthly_usd": 540,
                "moderate_monthly_usd": 2160,
                "optimistic_monthly_usd": 8800,
                "assumptions": "Uncertain estimate at 120k / 300k / 800k monthly Tier-1 LF views; excludes Shorts.",
            },
            "safety_score": 8.6,
            "safety_factors": {
                "copyright_exposure": "Very Low (original Blender/2D creatures & biomes)",
                "third_party_footage_reliance": "None",
                "original_narration": "Yes (CRITICAL: narrated survival/ecology, NOT silent size charts!)",
                "original_scripting": "Yes (fossil mechanics + pass/fail gauntlets)",
                "original_animation": "Yes (reusable creature/biome library)",
                "transformative_contribution": "High when narrated",
                "repetitiveness_risk": "HIGH if silent sliding size-charts (PRTK./SizeRush style); LOW when narrated survival narrative (Mr. Extinct / Extinction Shift)",
                "reused_content_risk": "Very Low",
                "inauthentic_content_risk": "Low if narrated; High if silent",
                "ai_disclosure_needed": "No for stylized 3D/2D paleo animation",
            },
            "safety_remediation": [
                "NEVER publish silent linear size-comparison pans without voiceover—YouTube Inauthentic Content reviewers flag silent sliding charts as repetitious.",
                "Anchor every video on paleobiology, bite force, oxygen constraints, and survival narratives (Extinction Shift / Era Swap / Mr. Extinct style).",
            ],
            "ypp_scenarios": {
                "format_modeled": "Solo Long-Form Primary (6 uploads/mo @ ~13.0h/vid, 5.0-min AVD, calibrated 1.8/2.8/3.8 subs per 1k views)",
                "pessimistic": {
                    "assumptions": "6 uploads/mo @ 4,000 views/video, 4.4 min AVD, 1.8 subs/1k (observed Mr. Extinct 1.5/1k & Era Swap 1.1/1k range)",
                    **simulate_ypp_curve(6, 4000, 4.4, 1.8, is_shorts=False),
                },
                "realistic": {
                    "assumptions": "6 uploads/mo @ 14,000 views/video (conservative vs Extinction Shift 42k & Mr. Extinct 32k medians), 5.0 min AVD, 2.8 subs/1k",
                    **simulate_ypp_curve(6, 14000, 5.0, 2.8, is_shorts=False),
                },
                "optimistic": {
                    "assumptions": "6 uploads/mo @ 35,000 views/video (near Extinction Shift / Era Swap lower range), 5.5 min AVD, 3.8 subs/1k (Extinction Shift 3.35/1k)",
                    **simulate_ypp_curve(6, 35000, 5.5, 3.8, is_shorts=False),
                },
            },
        },
        {
            "niche_slug": "history-visual-docs",
            "niche_name": niche_map["history-visual-docs"]["name"],
            "primary_format": "Long-Form (14-25 min) + Historical Fact Shorts",
            "rpm_estimates_usd": {
                "long_form_conservative": 5.50,
                "long_form_moderate": 8.50,
                "long_form_optimistic": 12.50,
                "shorts_conservative": 0.06,
                "shorts_moderate": 0.12,
                "shorts_optimistic": 0.22,
                "provenance": "uncertain_industry_estimate",
                "source_basis": "Uncertain industry estimate: History/Education Tier-1 range; conflict topics may see occasional yellow-icon limited ads.",
            },
            "revenue_scenarios_at_scale": {
                "conservative_monthly_usd": 660,
                "moderate_monthly_usd": 2550,
                "optimistic_monthly_usd": 10000,
                "assumptions": "Uncertain estimate at 120k / 300k / 800k monthly Tier-1 LF views.",
            },
            "safety_score": 8.6,
            "safety_factors": {
                "copyright_exposure": "Low using original illustrated maps/frames (HIGH if ripping History Channel TV clips)",
                "third_party_footage_reliance": "None if illustrated + public domain maps",
                "original_narration": "Yes (~173 WPM documentary voiceover)",
                "original_scripting": "Yes",
                "original_animation": "Yes (consistent comic/map motion graphics)",
                "transformative_contribution": "Very High",
                "repetitiveness_risk": "Low",
                "reused_content_risk": "Low when avoiding TV documentary clips",
                "inauthentic_content_risk": "Low",
                "ai_disclosure_needed": "No for stylized comic/2D illustration; Yes if photorealistic synthetic historical video",
            },
            "safety_remediation": [
                "Use The Entire War's clean illustrated + map model rather than pulling watermarked TV footage (observed in never Told You storyboard).",
                "Frame war/conflict topics objectively and academically without graphic violence.",
            ],
            "ypp_scenarios": {
                "format_modeled": "Solo Illustrated History LF (6 uploads/mo @ ~15.5h/vid = ~23h/wk, 7.5-min AVD, 3.5/4.9/6.0 subs per 1k)",
                "pessimistic": {
                    "assumptions": "6 uploads/mo @ 4,000 views/video, 6.5 min AVD, 3.5 subs/1k",
                    **simulate_ypp_curve(6, 4000, 6.5, 3.5, is_shorts=False),
                },
                "realistic": {
                    "assumptions": "6 uploads/mo @ 14,000 views/video (vs The Entire War 24k median), 7.5 min AVD, 4.9 subs/1k (matching The Entire War 4.9/1k)",
                    **simulate_ypp_curve(6, 14000, 7.5, 4.9, is_shorts=False),
                },
                "optimistic": {
                    "assumptions": "6 uploads/mo @ 26,000 views/video (The Entire War / Ultimate Finding range), 8.2 min AVD, 6.0 subs/1k",
                    **simulate_ypp_curve(6, 26000, 8.2, 6.0, is_shorts=False),
                },
            },
        },
        {
            "niche_slug": "monte-carlo-simulations",
            "niche_name": niche_map["monte-carlo-simulations"]["name"],
            "primary_format": "Hybrid (Narrated Three.js/Blender 8-12m LF + Shorts)",
            "rpm_estimates_usd": {
                "long_form_conservative": 5.00,
                "long_form_moderate": 7.80,
                "long_form_optimistic": 11.50,
                "shorts_conservative": 0.06,
                "shorts_moderate": 0.12,
                "shorts_optimistic": 0.22,
                "provenance": "uncertain_industry_estimate",
                "source_basis": "Uncertain industry estimate assuming narrated analytical LF simulations; silent physics compilations often monetize poorly or fail YPP review.",
            },
            "revenue_scenarios_at_scale": {
                "conservative_monthly_usd": 600,
                "moderate_monthly_usd": 2340,
                "optimistic_monthly_usd": 9200,
                "assumptions": "Uncertain estimate at 120k / 300k / 800k monthly Tier-1 LF views.",
            },
            "safety_score": 7.2,
            "safety_factors": {
                "copyright_exposure": "Near Zero (100% original Three.js / Python / Blender code renders)",
                "third_party_footage_reliance": "None",
                "original_narration": "REQUIRED (silent loops like PADLOX 8.3 WPM risk Inauthentic Content rejection!)",
                "original_scripting": "Yes (explain probability/physics rules & counterintuitive outcomes)",
                "original_animation": "Yes (procedural Three.js/Blender)",
                "transformative_contribution": "High when narrated; Low if un-narrated compilation",
                "repetitiveness_risk": "HIGH if reusing identical ball-bounce templates without narrative framing",
                "reused_content_risk": "Very Low",
                "inauthentic_content_risk": "Elevated if silent; Low if narrated (Toggle Lab style)",
                "ai_disclosure_needed": "No (procedural 3D/code simulation)",
            },
            "safety_remediation": [
                "MANDATORY: Every upload MUST include original English voiceover explaining the experiment setup, edge cases, and statistical results.",
                "Note observed sub conversion on simulation channels is very low (0.55/1k Visual Math Lab, 0.97/1k Toggle Lab, 2.5/1k PADLOX) — integrate clear subscribe prompts.",
            ],
            "ypp_scenarios": {
                "format_modeled": "Narrated Code-Sim LF (8 uploads/mo @ ~9.5h/vid = ~19h/wk, 4.5-min AVD, calibrated 1.5/2.5/3.8 subs per 1k)",
                "pessimistic": {
                    "assumptions": "8 uploads/mo @ 3,500 views/video, 4.0 min AVD, 1.5 subs/1k (near Toggle Lab 0.97/1k)",
                    **simulate_ypp_curve(8, 3500, 4.0, 1.5, is_shorts=False),
                },
                "realistic": {
                    "assumptions": "8 uploads/mo @ 11,000 views/video (vs PADLOX 10.5k median), 4.5 min AVD, 2.5 subs/1k (PADLOX 2.54/1k)",
                    **simulate_ypp_curve(8, 11000, 4.5, 2.5, is_shorts=False),
                },
                "optimistic": {
                    "assumptions": "8 uploads/mo @ 26,000 views/video (near Visual Math Lab 29k median), 5.0 min AVD, 3.8 subs/1k",
                    **simulate_ypp_curve(8, 26000, 5.0, 3.8, is_shorts=False),
                },
            },
        },
        {
            "niche_slug": "animated-storytelling",
            "niche_name": niche_map["animated-storytelling"]["name"],
            "primary_format": "Long-Form Animated Short Films (6-12 min)",
            "rpm_estimates_usd": {
                "long_form_conservative": 3.20,
                "long_form_moderate": 5.20,
                "long_form_optimistic": 8.00,
                "shorts_conservative": 0.04,
                "shorts_moderate": 0.09,
                "shorts_optimistic": 0.16,
                "provenance": "uncertain_industry_estimate",
                "source_basis": "Uncertain industry estimate: Entertainment/Sci-Fi Short Film range; general entertainment attracts lower ad bids than tech/science.",
            },
            "revenue_scenarios_at_scale": {
                "conservative_monthly_usd": 384,
                "moderate_monthly_usd": 1560,
                "optimistic_monthly_usd": 6400,
                "assumptions": "Uncertain estimate at 120k / 300k / 800k monthly Tier-1 LF views.",
            },
            "safety_score": 8.6,
            "safety_factors": {
                "copyright_exposure": "Low (original sci-fi/cosmic horror stories)",
                "third_party_footage_reliance": "None",
                "original_narration": "Yes",
                "original_scripting": "Yes",
                "original_animation": "Yes (Blender + AI-assisted keyframes + compositing)",
                "transformative_contribution": "Very High",
                "repetitiveness_risk": "Low",
                "reused_content_risk": "Very Low",
                "inauthentic_content_risk": "Low provided stories have authored visual continuity",
                "ai_disclosure_needed": "Yes if realistic AI video depicts realistic unoccurred disasters/war (e.g. Causality)",
            },
            "safety_remediation": [
                "Note audit finding: after excluding meta-AI tutorials and silent ASMR physics, 0 valid <10k repeatable channels appeared (entry winners ByMosX 11K, Khalan Studio 26.3K).",
                "Budget carefully: AI video generation credits for 6-10 min films (~$24/vid) run dangerously close to the $25/video limit.",
            ],
            "ypp_scenarios": {
                "format_modeled": "Solo Long-Form Short Films (4 uploads/mo @ ~20.5h/vid = ~20.5h/wk, 4.5-min AVD, calibrated 4.0/5.0/6.0 subs per 1k)",
                "pessimistic": {
                    "assumptions": "4 uploads/mo @ 4,500 views/video, 3.8 min AVD, 4.0 subs/1k",
                    **simulate_ypp_curve(4, 4500, 3.8, 4.0, is_shorts=False),
                },
                "realistic": {
                    "assumptions": "4 uploads/mo @ 16,000 views/video, 4.5 min AVD, 5.0 subs/1k (matches observed ByMosX 4.6/1k & Khalan 5.3/1k)",
                    **simulate_ypp_curve(4, 16000, 4.5, 5.0, is_shorts=False),
                },
                "optimistic": {
                    "assumptions": "4 uploads/mo @ 65,000 views/video (below Khalan 82k / ByMosX 103k medians), 5.0 min AVD, 6.0 subs/1k",
                    **simulate_ypp_curve(4, 65000, 5.0, 6.0, is_shorts=False),
                },
            },
        },
        {
            "niche_slug": "3d-engineering-explainers",
            "niche_name": niche_map["3d-engineering-explainers"]["name"],
            "primary_format": "Long-Form (12-25 min) + Modular 3D Cutaway Shorts",
            "rpm_estimates_usd": {
                "long_form_conservative": 7.50,
                "long_form_moderate": 11.50,
                "long_form_optimistic": 16.50,
                "shorts_conservative": 0.10,
                "shorts_moderate": 0.22,
                "shorts_optimistic": 0.35,
                "provenance": "uncertain_industry_estimate",
                "source_basis": "Uncertain industry estimate: Tech/Engineering Education Tier-1 range plus direct software/hardware sponsorship potential.",
            },
            "revenue_scenarios_at_scale": {
                "conservative_monthly_usd": 900,
                "moderate_monthly_usd": 3450,
                "optimistic_monthly_usd": 13200,
                "assumptions": "Uncertain estimate at 120k / 300k / 800k monthly Tier-1 LF views; high adult/professional demographic.",
            },
            "safety_score": 9.4,
            "safety_factors": {
                "copyright_exposure": "Near Zero (100% original Blender/Three.js CAD & diagrams)",
                "third_party_footage_reliance": "None",
                "original_narration": "Yes (~166 WPM crisp instructional voiceover)",
                "original_scripting": "Yes (first-principles engineering breakdowns)",
                "original_animation": "Yes (original 3D cutaways & motion callouts)",
                "transformative_contribution": "Maximum (100% original IP)",
                "repetitiveness_risk": "Very Low",
                "reused_content_risk": "Near Zero",
                "inauthentic_content_risk": "Near Zero",
                "ai_disclosure_needed": "No (3D CGI/CAD education exempt from synthetic realistic-event labels)",
            },
            "safety_remediation": [
                "Use stylized matte Blender shaders (Exploded Works model) rather than photorealistic textures to cut render/modeling load within solo hours.",
            ],
            "ypp_scenarios": {
                "format_modeled": "Solo Technical Explainers (4 uploads/mo @ ~18.0h/vid = ~18h/wk, 7.5-min AVD, calibrated 5.0/7.0/9.0 subs per 1k)",
                "pessimistic": {
                    "assumptions": "4 uploads/mo @ 3,000 views/video, 6.5 min AVD, 5.0 subs/1k (reflects 0 <10k repeatable benchmarks in audit)",
                    **simulate_ypp_curve(4, 3000, 6.5, 5.0, is_shorts=False),
                },
                "realistic": {
                    "assumptions": "4 uploads/mo @ 14,000 views/video (vs Exploded Works 40k median), 7.5 min AVD, 7.0 subs/1k (matches Exploded Works 7.15/1k)",
                    **simulate_ypp_curve(4, 14000, 7.5, 7.0, is_shorts=False),
                },
                "optimistic": {
                    "assumptions": "4 uploads/mo @ 38,000 views/video (matching Exploded Works 40k median), 8.5 min AVD, 9.0 subs/1k",
                    **simulate_ypp_curve(4, 38000, 8.5, 9.0, is_shorts=False),
                },
            },
        },
        {
            "niche_slug": "internet-culture-docs",
            "niche_name": niche_map["internet-culture-docs"]["name"],
            "primary_format": "Long-Form (18-40 min)",
            "rpm_estimates_usd": {
                "long_form_conservative": 3.80,
                "long_form_moderate": 6.00,
                "long_form_optimistic": 9.00,
                "shorts_conservative": 0.05,
                "shorts_moderate": 0.10,
                "shorts_optimistic": 0.18,
                "provenance": "uncertain_industry_estimate",
                "source_basis": "Uncertain industry estimate: Entertainment/Commentary Tier-1 range.",
            },
            "revenue_scenarios_at_scale": {
                "conservative_monthly_usd": 570,
                "moderate_monthly_usd": 2400,
                "optimistic_monthly_usd": 9000,
                "assumptions": "Uncertain estimate at 150k / 400k / 1.0M monthly Tier-1 LF views.",
            },
            "safety_score": 6.4,
            "safety_factors": {
                "copyright_exposure": "Moderate-High (creator clips, music, stream VODs)",
                "third_party_footage_reliance": "High (screenshots, clips, tweets, news articles)",
                "original_narration": "Yes (152-204 WPM commentary)",
                "original_scripting": "Yes (investigative synthesis)",
                "original_animation": "Low-Moderate (motion graphics + Remotion evidence cards)",
                "transformative_contribution": "High IF structured as critique/investigation",
                "repetitiveness_risk": "Low",
                "reused_content_risk": "Moderate (requires frequent original commentary & visual overlays)",
                "inauthentic_content_risk": "Low",
                "ai_disclosure_needed": "No (unless synthesizing voices/likenesses)",
            },
            "safety_remediation": [
                "Keep third-party video clips under 5-8s bursts paired with Remotion data cards and continuous original commentary.",
                "Avoid harassment targets and sensitive allegations that trigger limited-ad restrictions.",
            ],
            "ypp_scenarios": {
                "format_modeled": "Solo Investigative Docs (6 uploads/mo @ ~16.0h/vid = ~24h/wk, 9.0-min AVD, 3.5/5.0/6.5 subs per 1k)",
                "pessimistic": {
                    "assumptions": "6 uploads/mo @ 4,500 views/video, 7.5 min AVD, 3.5 subs/1k",
                    **simulate_ypp_curve(6, 4500, 7.5, 3.5, is_shorts=False),
                },
                "realistic": {
                    "assumptions": "6 uploads/mo @ 16,000 views/video (vs LooniTalkzz 30k / BriBreezy 36.5k medians), 9.0 min AVD, 5.0 subs/1k",
                    **simulate_ypp_curve(6, 16000, 9.0, 5.0, is_shorts=False),
                },
                "optimistic": {
                    "assumptions": "6 uploads/mo @ 40,000 views/video, 10.0 min AVD, 6.5 subs/1k",
                    **simulate_ypp_curve(6, 40000, 10.0, 6.5, is_shorts=False),
                },
            },
        },
    ]

    shorts_vs_long_comparison = {
        "shorts_ypp_benchmark": simulate_ypp_curve(24, 95000, 0.5, 1.5, is_shorts=True),
        "summary": "Verified support.google.com/youtube/answer/72851 rules require 1,000 subscribers PLUS EITHER 4,000 valid public watch hours in the past 365 days (Long-Form) OR 10,000,000 qualified Shorts views inside ANY rolling 90-day window (~111,111 views/day for 90 consecutive days). Shorts watch hours do NOT count toward the 4,000-hour threshold. Note: Even when 4,000 watch hours are cleared at ~50k-55k views on 8-12m Long-Form, observed <10k faceless survival/paleo channels convert at only ~1.1-4.3 subs per 1k views, making 1,000 subscribers the true binding bottleneck in Year 1. No YPP timeline or approval is automatic or guaranteed.",
        "policy_disclaimer": "NON-GUARANTEE NOTICE: Modeled M4-M12 curves are hypothetical scenarios conditional on achieving repeatable median views. Every channel undergoes manual YPP policy review; no format is automatically approved for ad monetization.",
    }

    monetization_payload = {
        "verified_policies": policies,
        "shorts_vs_long_form_comparison": shorts_vs_long_comparison,
        "niches": monetization_entries,
    }
    (PROCESSED_DIR / "monetization_models.json").write_text(json.dumps(monetization_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    # Phase 5B: Full 8-Stage Solo Production Capacity Audit (3-4h/day = 21-28h/week, <=$25/vid)
    production_entries = [
        {
            "niche_slug": "monte-carlo-simulations",
            "niche_name": niche_map["monte-carlo-simulations"]["name"],
            "stages_hours": {
                "research": 1.0,
                "scripting": 1.5,
                "voice_recording": 0.75,
                "visual_production": 2.5,
                "editing": 1.75,
                "thumbnail": 0.75,
                "revisions_qc": 0.75,
                "publishing": 0.5,
            },
            "total_hours_per_video": 9.5,
            "weekly_output_capacity": "2.0-2.5 Long-Form videos/week (19-23.75 hrs) within 21-28h/week",
            "estimated_cost_per_video_usd": 3.0,
            "cost_breakdown": "$0-$3 (local Three.js / Python / Blender + Remotion HUD + own mic)",
            "best_tools": ["Three.js + WebGL headless capture", "Python / Blender Geometry Nodes", "Remotion live telemetry HUDs", "Own English voiceover"],
            "free_alternatives": ["Three.js ($0)", "Python ($0)", "Blender ($0)", "Remotion ($0)"],
            "automation_potential": "Maximum (procedural simulation code + automated Remotion probability counters)",
            "human_creative_core": "Designing intriguing '1,000 Times' experiment premises + mandatory engaging narration",
            "technical_difficulty": "Medium-High",
            "bottlenecks": ["Preventing visual sameness across episodes; mitigated by switching environments & strong narrative stakes"],
            "scalability_rating": "9.5/10",
            "fits_budget_and_time": True,
        },
        {
            "niche_slug": "prehistoric-paleo-3d",
            "niche_name": niche_map["prehistoric-paleo-3d"]["name"],
            "stages_hours": {
                "research": 1.5,
                "scripting": 2.0,
                "voice_recording": 1.0,
                "visual_production": 4.0,
                "editing": 2.0,
                "thumbnail": 1.0,
                "revisions_qc": 1.0,
                "publishing": 0.5,
            },
            "total_hours_per_video": 13.0,
            "weekly_output_capacity": "1.5-2.0 Long-Form videos/week (19.5-26 hrs; 6-8/mo) + 1 linked Short after ~16h Week-1 asset kit setup",
            "estimated_cost_per_video_usd": 10.0,
            "cost_breakdown": "Amortized Sketchfab/paleo packs ($0-$10/vid) + Blender + Remotion ($0)",
            "best_tools": ["Blender (reusable rigged paleo biomes)", "Remotion stat gauges & fossil plates", "AI vector cutouts", "Own English voiceover"],
            "free_alternatives": ["Blender ($0)", "Sketchfab CC0 models ($0)", "DaVinci Resolve ($0)"],
            "automation_potential": "Very High once 3 biomes + 10 creature rigs are assembled",
            "human_creative_core": "Fossil fidelity, pass/fail survival logic (never silent charts!), visceral scale thumbnails",
            "technical_difficulty": "Medium",
            "bottlenecks": ["Week-1 asset library assembly (~16 hrs upfront before full cadence)"],
            "scalability_rating": "8.5/10",
            "fits_budget_and_time": True,
        },
        {
            "niche_slug": "extreme-survival-scenarios",
            "niche_name": niche_map["extreme-survival-scenarios"]["name"],
            "stages_hours": {
                "research": 1.5,
                "scripting": 2.25,
                "voice_recording": 1.0,
                "visual_production": 4.0,
                "editing": 2.25,
                "thumbnail": 1.0,
                "revisions_qc": 1.0,
                "publishing": 0.5,
            },
            "total_hours_per_video": 13.5,
            "weekly_output_capacity": "1.5-2.0 Long-Form videos/week (20.25-27 hrs; 6-8/mo) + 1 linked Short cutdown",
            "estimated_cost_per_video_usd": 8.0,
            "cost_breakdown": "Local Blender/Three.js/Remotion ($0) + optional $5-$8 AI cutout/SFX credits",
            "best_tools": ["Blender low-poly capsule rigs", "Remotion oxygen/calorie/day HUDs", "2D cutout illustrations", "Own English voiceover"],
            "free_alternatives": ["Blender 4.x ($0)", "Remotion ($0)", "DaVinci Resolve ($0)", "Audacity ($0)", "Photopea ($0)"],
            "automation_potential": "High (JSON-driven Remotion meters + modular Blender room/ocean/island sets)",
            "human_creative_core": "Absurd/visceral survival rules, day-by-day escalation twists, 165-171 WPM pacing, clickable thumbnail hooks",
            "technical_difficulty": "Medium",
            "bottlenecks": ["Revisions/polish & custom 3D environments if scope creeps past modular stickman/2D discipline"],
            "scalability_rating": "9/10",
            "fits_budget_and_time": True,
        },
        {
            "niche_slug": "history-visual-docs",
            "niche_name": niche_map["history-visual-docs"]["name"],
            "stages_hours": {
                "research": 2.75,
                "scripting": 2.5,
                "voice_recording": 1.0,
                "visual_production": 4.0,
                "editing": 2.5,
                "thumbnail": 1.0,
                "revisions_qc": 1.25,
                "publishing": 0.5,
            },
            "total_hours_per_video": 15.5,
            "weekly_output_capacity": "1.5 Long-Form documentaries/week (~23.25 hrs; 6/mo)",
            "estimated_cost_per_video_usd": 18.0,
            "cost_breakdown": "AI illustration generation credits (~$10-$18 for 80-120 comic frames) + Remotion/QGIS maps ($0)",
            "best_tools": ["Consistent-style AI illustration", "Remotion / Natural Earth animated maps", "Hand-lettered date callouts", "Own English voiceover"],
            "free_alternatives": ["Local Flux/SDXL GPU ($0)", "QGIS / Natural Earth ($0)", "Wikimedia public domain ($0)"],
            "automation_potential": "High (batch scene plates + Remotion Ken Burns & arrow overlays)",
            "human_creative_core": "Historical fact-checking, narrative compression, climax-first openings",
            "technical_difficulty": "Low-Medium",
            "bottlenecks": ["Historical verification time & keeping consistent illustration style without anachronisms"],
            "scalability_rating": "8/10",
            "fits_budget_and_time": True,
        },
        {
            "niche_slug": "internet-culture-docs",
            "niche_name": niche_map["internet-culture-docs"]["name"],
            "stages_hours": {
                "research": 3.5,
                "scripting": 2.75,
                "voice_recording": 1.25,
                "visual_production": 2.5,
                "editing": 3.0,
                "thumbnail": 1.0,
                "revisions_qc": 1.5,
                "publishing": 0.5,
            },
            "total_hours_per_video": 16.0,
            "weekly_output_capacity": "1.5 Long-Form documentaries/week (~24 hrs; 6/mo)",
            "estimated_cost_per_video_usd": 5.0,
            "cost_breakdown": "$0-$5 (archived articles/tweets, OBS capture, Remotion evidence cards, own voice)",
            "best_tools": ["Remotion animated tweet/headline cards", "DaVinci Resolve", "Own English voiceover"],
            "free_alternatives": ["OBS ($0)", "Remotion ($0)", "DaVinci Resolve ($0)"],
            "automation_potential": "Moderate (Remotion automated evidence-card components)",
            "human_creative_core": "Deep primary-source sleuthing, fair-use pacing, objective investigative tone",
            "technical_difficulty": "Low-Medium",
            "bottlenecks": ["Research/fact-checking hours & editing dense 18-30 min timelines cleanly"],
            "scalability_rating": "7/10",
            "fits_budget_and_time": True,
        },
        {
            "niche_slug": "3d-engineering-explainers",
            "niche_name": niche_map["3d-engineering-explainers"]["name"],
            "stages_hours": {
                "research": 3.0,
                "scripting": 2.75,
                "voice_recording": 1.0,
                "visual_production": 6.5,
                "editing": 2.25,
                "thumbnail": 1.0,
                "revisions_qc": 1.0,
                "publishing": 0.5,
            },
            "total_hours_per_video": 18.0,
            "weekly_output_capacity": "1.0-1.5 Long-Form explainers/week (18-27 hrs; ~4-5/mo)",
            "estimated_cost_per_video_usd": 12.0,
            "cost_breakdown": "Amortized CAD/mechanical assets ($5-$12/vid) + Blender/Three.js ($0)",
            "best_tools": ["Blender matte shaders & cutaways", "Three.js particle/signal flows", "Remotion callout labels", "Own English voiceover"],
            "free_alternatives": ["Blender ($0)", "GrabCAD free mechanical parts ($0)", "Three.js ($0)", "Remotion ($0)"],
            "automation_potential": "Moderate-High (reusable wire/PCB/electron shaders & Remotion pointers)",
            "human_creative_core": "Distilling complex physical systems into crystal-clear analogies & visual cutaways",
            "technical_difficulty": "High",
            "bottlenecks": ["Heavy custom CAD modeling hours (~6.5h/vid visual production) slow YPP upload cadence"],
            "scalability_rating": "8/10",
            "fits_budget_and_time": True,
        },
        {
            "niche_slug": "animated-storytelling",
            "niche_name": niche_map["animated-storytelling"]["name"],
            "stages_hours": {
                "research": 1.25,
                "scripting": 2.5,
                "voice_recording": 1.0,
                "visual_production": 9.5,
                "editing": 3.0,
                "thumbnail": 1.0,
                "revisions_qc": 1.75,
                "publishing": 0.5,
            },
            "total_hours_per_video": 20.5,
            "weekly_output_capacity": "1.0 Long-Form short film/week (20.5 hrs; 4/mo)",
            "estimated_cost_per_video_usd": 24.0,
            "cost_breakdown": "$15-$24 AI video/image generation credits (Kling/Runway/Higgsfield) near $25 cap, or $0 pure low-poly Blender",
            "best_tools": ["Blender + AI-assisted keyframes", "Higgsfield character consistency", "Atmospheric SFX design", "Own voice acting"],
            "free_alternatives": ["Pure stylized low-poly Blender ($0)", "Freesound CC0 ($0)", "DaVinci Resolve ($0)"],
            "automation_potential": "Low-Moderate (requires heavy shot-by-shot continuity fixes & revisions)",
            "human_creative_core": "Original fiction writing, visual continuity, dramatic pacing",
            "technical_difficulty": "High",
            "bottlenecks": ["Tightest budget margin ($24/$25 max) & ~20.5h/vid solo workload leaves zero room for retries"],
            "scalability_rating": "6.5/10",
            "fits_budget_and_time": True,
        },
    ]
    (PROCESSED_DIR / "production_models.json").write_text(json.dumps(production_entries, indent=2, ensure_ascii=False), encoding="utf-8")

    # Phase 6: Audited Strategy Validation & 30-Day Execution Plan
    strategy = {
        "audit_impact_note": (
            "Following the Final Research Quality Audit (excluding 67 off-topic/meta-tutorial/non-English channels, collapsing 19 duplicate video rows from 760 -> 741 unique videos, restricting window metrics to strict 30d/90d dates, removing double-counting, and fixing UA-locale subscriber truncations), Extreme Survival Scenarios (#1, 8.35/10) and Prehistoric & Paleo 3D (#2, 8.27/10) emerged as #1 and #2 across ALL 5 sensitivity weight profiles. Meanwhile, Animated Storytelling dropped from #3 to #9 (0 valid <10k repeatable channels once 6 meta-AI tutorial channels and 3 silent ASMR physics channels were removed), and the observed 1.1-4.3 subs/1k rate on faceless survival/paleo channels revealed that 1,000 subscribers—not 4,000 watch hours—is the realistic Year-1 YPP bottleneck."
        ),
        "five_niche_comparison": [
            {
                "niche_slug": "extreme-survival-scenarios",
                "name": "Extreme Survival Scenarios",
                "audited_rank": "#1 Overall (8.35)",
                "sensitivity_range": "#1–#2 across all 5 profiles",
                "small_10k_rep": 4,
                "small_50k_rep": 7,
                "solo_hours_per_vid": 13.5,
                "cost_per_vid": 8,
                "est_lf_rpm": "$3.50–$9.50 (Uncertain)",
                "policy_risk": "Low-Med (requires VO + non-gore visuals)",
                "verdict": "Primary Launch Core (#1 Overall & Balance)",
            },
            {
                "niche_slug": "prehistoric-paleo-3d",
                "name": "Prehistoric & Paleo 3D",
                "audited_rank": "#2 Overall (8.27)",
                "sensitivity_range": "#1–#2 across all 5 profiles",
                "small_10k_rep": 4,
                "small_50k_rep": 6,
                "solo_hours_per_vid": 13.0,
                "cost_per_vid": 10,
                "est_lf_rpm": "$4.50–$11.00 (Uncertain)",
                "policy_risk": "Low if narrated (avoid silent charts!)",
                "verdict": "Co-Equal Pillar 1 & Fastest YPP Tie (#1 YPP idx)",
            },
            {
                "niche_slug": "monte-carlo-simulations",
                "name": "Monte Carlo & '1,000 Times' Sims",
                "audited_rank": "#4 Overall (7.62)",
                "sensitivity_range": "#3–#5 across all 5 profiles",
                "small_10k_rep": 3,
                "small_50k_rep": 5,
                "solo_hours_per_vid": 9.5,
                "cost_per_vid": 3,
                "est_lf_rpm": "$5.00–$11.50 (Uncertain)",
                "policy_risk": "Elevated if silent; safe when narrated",
                "verdict": "Best Code-Moat Alternative & Pillar 2 Format",
            },
            {
                "niche_slug": "animated-storytelling",
                "name": "Animated Storytelling",
                "audited_rank": "#9 Overall (6.89)",
                "sensitivity_range": "#8–#11 across all 5 profiles",
                "small_10k_rep": 0,
                "small_50k_rep": 4,
                "solo_hours_per_vid": 20.5,
                "cost_per_vid": 24,
                "est_lf_rpm": "$3.20–$8.00 (Uncertain)",
                "policy_risk": "Low (AI disclosure if realistic)",
                "verdict": "Downgraded: 0 <10k repeatable & hits $25/time ceiling",
            },
            {
                "niche_slug": "3d-engineering-explainers",
                "name": "3D Engineering Explainers",
                "audited_rank": "#13 Overall (6.47)",
                "sensitivity_range": "#10–#15 (but #1 LT Revenue 8.40)",
                "small_10k_rep": 0,
                "small_50k_rep": 2,
                "solo_hours_per_vid": 18.0,
                "cost_per_vid": 12,
                "est_lf_rpm": "$7.50–$16.50 (Uncertain)",
                "policy_risk": "Minimal (9.4/10 Safety — highest)",
                "verdict": "Best Long-Term Business Asset & Month 4+ Evolution",
            },
        ],
        "executive_verdict": {
            "A_best_overall": {
                "niche_slug": "extreme-survival-scenarios",
                "title": "3D / Stylized 'What-If & Prehistoric Survival' Crossover (Extreme Survival + Prehistoric Paleo Core)",
                "why_it_won": "Holds #1 Overall (8.35/10), #1 Difficulty/Opportunity Balance (8.37), and #1-#2 across all 5 weight sensitivity profiles after strict data hygiene. Together with co-ranked #2 Prehistoric Paleo 3D (8.27/10, #1 in Revenue/Safety-Heavy weights), the audited sample surfaces 8 independent <10k repeatable channels (7 narrated) including What1fy (4.87K subs, 51.5K med), Possiblo (8.89K, 21K med), Suddenly You (7.43K, 18.5K med), StewyVerse (1.9K, 8.35K med), Era Swap (3.85K, 113K med), Mr. Extinct (1.71K, 32K med), and Extinction Shift (829, 42K med). Storyboard audits confirm winners use low-poly Blender stickmen or 2D vector cutouts + Remotion HUD gauges (~13-13.5h/vid, ~$8-$10/vid) rather than expensive CGI.",
                "supporting_channels": [
                    {"name": "What1fy", "subs": 4870, "median_views": 51500, "url": "https://www.youtube.com/channel/UCGOm49IO4nPkOmBhNPm84IA"},
                    {"name": "Era Swap", "subs": 3850, "median_views": 113000, "url": "https://www.youtube.com/channel/UCn2abhriupGV_xLn-TVwfGA"},
                    {"name": "Mr. Extinct", "subs": 1710, "median_views": 32000, "url": "https://www.youtube.com/channel/UC2MaaIjaRPRzTo1U8YzIqeQ"},
                    {"name": "Extinction Shift", "subs": 829, "median_views": 42000, "url": "https://www.youtube.com/channel/UCYoRZsfVuxC-imA1wBN7b7w"},
                ],
                "supporting_videos": [
                    {"title": "Would A Sperm Whale Survive Every Prehistoric Ocean?", "views": 654504, "url": "https://www.youtube.com/watch?v=4s4P9alhh0E"},
                    {"title": "What If Everything Your Mom Said Came True?", "views": 634984, "url": "https://www.youtube.com/watch?v=pFy4sonPXJ4"},
                    {"title": "How Long Would the Scariest Dinosaurs Survive in Today's World?", "views": 112681, "url": "https://www.youtube.com/watch?v=2xFb_42YZYI"},
                    {"title": "Dinosaur Outbreak: 30 Days Trapped On The 30th Floor", "views": 33165, "url": "https://www.youtube.com/watch?v=XOfYDK2Zefc"},
                ],
                "production_strategy": "Build ONE modular Blender + Remotion survival kit (1 low-poly protagonist rig + 3 reusable biomes: Ocean, Urban High-Rise, Island + Remotion HUD Oxygen/Calorie/Day meters). Narrate in your own English voice (~165-171 WPM). Sustain 1.5 LF/week (6 LF episodes/month @ ~13-13.5h/vid = ~20h/wk inside your 21-28h cap) + 1 linked Short cutdown per LF episode.",
                "new_creator_accessibility": "Strongest proven <10k traction across the entire 23-niche audit (8 valid <10k repeatable channels in Survival + Paleo crossover), accessible from 0 subscribers via curiosity-gap Browse hooks. Still requires beating the ~1.2-4.3 subs/1k subscriber conversion bottleneck with clear mid-video subscribe CTAs.",
                "failure_modes": [
                    "Over-scoping Blender detail past ~4h visual production per episode, breaking the 1.5 LF/week schedule",
                    "Passive silent viewers failing to subscribe (hitting 4,000 watch hours before 1,000 subs)",
                    "Generic premises without an immediate 0-10s survival constraint or stakes escalation",
                ],
                "invalidation_criteria": [
                    "Controlled launch test fails: across 6-8 uploads (with >=2 thumbnail A/B tests each), median 14d views < 800 AND 0:30 retention < 50%.",
                    "Solo production audit fails: end-to-end 8-stage time exceeds 18h/video for two consecutive episodes after Week-1 setup, cutting upload cadence below 1 LF/week.",
                    "Policy/conversion failure: sub conversion drops below 1.0 sub/1k views without recovery after adding explicit narrative CTAs and series callbacks.",
                ],
            },
            "B_fastest_monetization": {
                "niche_slug": "prehistoric-paleo-3d",
                "title": "Narrated Prehistoric & Extreme Survival Long-Form + Linked Shorts Funnel",
                "why_it_won": "Prehistoric Paleo 3D (#1 Fastest YPP Index 8.67, #2 Overall) and Extreme Survival (#2 Fastest YPP Index 8.66, #1 Overall) tie cleanly on YPP speed. Narrated 8-12 min Long-Form beats pure Shorts: hitting 4,000 watch hours needs ~50k views at 4.8-min AVD, whereas Shorts requires 10M rolling 90-day views. IMPORTANT AUDIT CORRECTION: Using calibrated 2.0-4.2 subs/1k conversion from real <10k peers (Mr. Extinct 1.55/1k, Extinction Shift 3.35/1k), reaching 1,000 subscribers takes ~5-7 months realistically (never guaranteed) rather than 3 months—meaning subscriber-capture hooks matter just as much as watch hours.",
                "supporting_channels": [
                    {"name": "Extinction Shift", "subs": 829, "median_views": 42000, "url": "https://www.youtube.com/channel/UCYoRZsfVuxC-imA1wBN7b7w"},
                    {"name": "Era Swap", "subs": 3850, "median_views": 113000, "url": "https://www.youtube.com/channel/UCn2abhriupGV_xLn-TVwfGA"},
                    {"name": "Mr. Extinct", "subs": 1710, "median_views": 32000, "url": "https://www.youtube.com/channel/UC2MaaIjaRPRzTo1U8YzIqeQ"},
                ],
                "supporting_videos": [
                    {"title": "Would A Sperm Whale Survive Every Prehistoric Ocean?", "views": 654504, "url": "https://www.youtube.com/watch?v=4s4P9alhh0E"},
                    {"title": "How Long Would the Scariest Dinosaurs Survive in Today's World?", "views": 112681, "url": "https://www.youtube.com/watch?v=2xFb_42YZYI"},
                ],
                "production_strategy": "Produce 6 narrated 8-12 min 'Pass/Fail Survival Gauntlet' LF videos/month plus 4-6 derivative 35s vertical teaser Shorts linked via Related Video back to the parent LF video to funnel incremental subscribers without cannibalizing watch hours.",
                "new_creator_accessibility": "Four distinct <10k narrated repeatable channels proved 32k-113k medians starting from scratch.",
                "failure_modes": ["Publishing silent size-comparison pans (triggers YPP Inauthentic Content rejection)", "No subscribe loop keeping conversion stuck near ~1 sub/1k views"],
            },
            "C_best_long_term_business": {
                "niche_slug": "3d-engineering-explainers",
                "title": "3D Engineering & 'How It Works' Explainers (Long-Term IP & Sponsorship Asset)",
                "why_it_won": "Ranked #1 in Long-Term Advertising Revenue potential (8.40) across all 23 niches: highest Monetization Safety (9.4/10, 100% original Blender/Three.js CAD IP), highest vidIQ Keyword Score (72 HIGH, Very high volume), evergreen 5+ year search tail, highest observed subscriber conversion among benchmarks (Exploded Works ~7.15 subs/1k), and estimated $7.50-$16.50 uncertain Tier-1 LF RPM plus B2B engineering sponsorship upside. Placed at #13 Overall purely because 0 <10k repeatable benchmarks appeared in our sample and solo CAD modeling averages ~18h/video (~1-1.5 LF/week).",
                "supporting_channels": [
                    {"name": "Exploded Works", "subs": 24300, "median_views": 40000, "url": "https://www.youtube.com/channel/UCbtcMFuRIpCfgLI9rHwRCXw"},
                    {"name": "Pile To Palace", "subs": 26400, "median_views": 666000, "url": "https://www.youtube.com/channel/UCTq1rPqYWBgaOnLJ0EUddeA"},
                    {"name": "Deep Teardown", "subs": 238, "median_views": 645, "url": "https://www.youtube.com/channel/UClS4pMTotvC6eCCD8iiV0tQ"},
                ],
                "supporting_videos": [
                    {"title": "How Electricity Actually Works (3D Animation)", "views": 387906, "url": "https://www.youtube.com/watch?v=dV5WhAYSmkQ"},
                    {"title": "How Computers Actually Work (3D Animation)", "views": 175315, "url": "https://www.youtube.com/watch?v=6WHizJ8CSPY"},
                    {"title": "How a Toilet Becomes a Secret Elevator", "views": 1028382, "url": "https://www.youtube.com/shorts/v08WTP6N0Fk"},
                ],
                "production_strategy": "Use Exploded Works' clean stylized matte Blender shaders + Three.js particle flows + Remotion labels. Best adopted either as a gradual Pillar 3 evolution inside Channel #1 after YPP, or as a Month 5+ flagship channel once your modular Blender library is fast.",
                "new_creator_accessibility": "Harder solo entry (~18h/vid cadence, 0 <10k repeatable benchmarks; Deep Teardown at 238 subs sits at 645 median views despite 15k peak).",
                "failure_modes": ["Burnout from >20h per episode during the pre-monetization grind", "Overly academic titles instead of curiosity-framed 'How X Actually Works' hooks"],
            },
            "D_best_alternative": {
                "niche_slug": "monte-carlo-simulations",
                "title": "Narrated Computational & Physics Simulations ('We Simulated X 1,000 Times' via Three.js/Blender)",
                "why_it_won": "Ranks #4 Overall (7.62/10, #3-#5 across all sensitivity profiles), fastest audited solo production (~9.5h/vid, 2+ LF/week possible at ~$3/vid), and Low vidIQ competition (61 GOOD, highest 7d turnover 3/14). Directly leverages this creator's Three.js + Blender + Remotion coding advantage. Audit caveat: most <10k repeatable simulation channels are silent Shorts loops facing Inauthentic Content YPP risk—you MUST narrate like Toggle Lab ('We Sailed Titanic 1,000 Times') rather than silent PADLOX compilations.",
                "supporting_channels": [
                    {"name": "Visual Mathematics Lab", "subs": 926, "median_views": 29000, "url": "https://www.youtube.com/channel/UCtZchqYOJCjt4BEEm-mT0-Q"},
                    {"name": "PADLOX", "subs": 3000, "median_views": 10500, "url": "https://www.youtube.com/channel/UCd76Dn8uJH8jq9xzhB9QbJA"},
                    {"name": "Toggle Lab", "subs": 355, "median_views": 420, "url": "https://www.youtube.com/channel/UCVppnYxQtoO8YkJrJQJ1vPQ"},
                ],
                "supporting_videos": [
                    {"title": "We Sailed Titanic 1,000 Times. Only 12 Sank.", "views": 84210, "url": "https://www.youtube.com/watch?v=OaKgVOzJ1bY"},
                    {"title": "How Close Can Circles Get to Math Symbols?", "views": 201781, "url": "https://www.youtube.com/watch?v=ruBSEIQm_lM"},
                    {"title": "Verity's Most Satisfying Physics Simulations", "views": 180844, "url": "https://www.youtube.com/watch?v=663TEoNnO-Q"},
                ],
                "production_strategy": "Use Three.js / Python / Blender physics runners outputting deterministic experiments wrapped in Remotion telemetry counters, paired with mandatory 160-170 WPM English voiceover explaining the stakes, physics, and anomalies.",
                "new_creator_accessibility": "Lowest cost ($3/vid) and fastest turnaround (9.5h/vid), though narrated LF sub conversion is slow (Toggle Lab 0.97/1k) and requires distinctive premises.",
                "failure_modes": ["Publishing un-narrated loops (YPP Inauthentic Content rejection risk)", "Low sub conversion without strong narrative hooks & CTAs"],
            },
        },
        "single_vs_multi_channel_verdict": {
            "verdict": "START WITH ONE CHANNEL ONLY (Single-Channel Focus until YPP Tier 2)",
            "reasoning": "With 3-4 hours/day (21-28 hours/week) and ~13-13.5h per audited Long-Form video, solo capacity supports 1.5-2.0 LF uploads/week (6/month comfortably). Splitting attention across 2+ channels breaks 3D asset-library compounding, divides progress toward separate 1,000-sub / 4,000-watch-hour YPP gates, and doubles packaging iteration work. Launch a second channel only after Channel #1 passes Tier 2 YPP and your template workflow drops below 10 hours/video.",
        },
        "controlled_testing_strategy": {
            "test_batch_size": "6 Narrated Long-Form Videos + 4-6 Linked Shorts over Days 1-30 (within 21-28h/week)",
            "primary_kpis": [
                "Impressions CTR >= 5.5% in first 48h (stretch goal >= 7%)",
                "Average Percentage Viewed (APV) >= 42% on 8-12 min episodes (0:30 retention >= 65%)",
                "Browse/Suggested impressions share > 50% by Video #5",
                "Subscriber conversion >= 3.0 subs per 1,000 views (explicit CTA + recurring format hook)",
            ],
            "decision_gates": {
                "continue_and_double_down": "At least 2 of first 6 LF videos exceed 10,000 views OR average CTR >= 6%, 0:30 retention >= 65%, and sub conversion >= 3/1k.",
                "pivot_packaging_only": "0:30 retention >= 65% and APV >= 45%, but CTR < 4.5% -> keep niche, overhaul thumbnail contrast (Mr. Extinct charcoal/red split or Extinction Shift high-rise predator threat).",
                "pivot_subniche": "After 6-8 LF videos (with >= 2 thumbnail A/B tests each), median 14d views < 800 AND 0:30 retention < 50% -> pivot directly into Alternative D (Narrated Three.js/Blender 1,000-Times Simulations) reusing the exact same Blender/Remotion stack.",
            },
        },
        "thirty_day_launch_plan": {
            "channel_positioning": "100% original narrated 3D/stylized simulation & survival science channel answering visceral 'Would It Survive / What If / We Simulated 1,000 Times' scenarios with Remotion HUD telemetry and crisp 165-171 WPM English voiceover.",
            "content_pillars": [
                "Pillar 1 — Prehistoric & Extreme Environment Survival Gauntlets (Mr. Extinct / Extinction Shift / Era Swap model)",
                "Pillar 2 — Quantitative 'We Simulated X 1,000 Times' Scenarios (Toggle Lab / Mapocalypse Three.js crossover)",
                "Pillar 3 — Extreme Engineering & Physics Stress Cutaways (bridge toward high-RPM 3D Engineering once post-YPP)",
            ],
            "first_video_concepts": [
                {"num": 1, "pillar": "Pillar 1", "title": "Could a Great White Survive Every Prehistoric Ocean?", "format": "Long-Form (10 min)", "visual_hook": "2D/low-poly predator scale cutaway + Remotion oxygen/calorie meters + high-contrast charcoal/red 'Still King?' thumbnail"},
                {"num": 2, "pillar": "Pillar 1", "title": "30 Days Trapped on the 50th Floor During a Dinosaur Outbreak", "format": "Long-Form (10 min)", "visual_hook": "Low-poly capsule character at dark high-rise window + Day/Food HUD + looming predator outside"},
                {"num": 3, "pillar": "Pillar 2", "title": "We Simulated the Titanic 1,000 Times With Modern Safety Gear", "format": "Long-Form (9 min)", "visual_hook": "Three.js iceberg impact simulation + live survival counter HUD + Before/After split thumbnail ('12% -> 94%')"},
                {"num": 4, "pillar": "Pillar 1", "title": "How Long Would a Lion Pride Survive the Ice Age?", "format": "Long-Form (10 min)", "visual_hook": "Biome swap survival rubric (Pass/Fail icons) testing prehistoric megafauna demand"},
                {"num": 5, "pillar": "Pillar 2", "title": "We Simulated 100 Years of Earth Without Friction in 3D", "format": "Long-Form (9 min)", "visual_hook": "Blender physics chaos + day-by-day Remotion casualty & velocity HUD"},
                {"num": 6, "pillar": "Pillar 3", "title": "What Actually Fails First When You Drop an Anchor in the Mariana Trench?", "format": "Long-Form (10 min)", "visual_hook": "Blender cutaway depth gauge + live PSI pressure meter testing higher-RPM engineering crossover"},
            ],
            "publishing_schedule": [
                {"week": "Week 1 (Days 1-7)", "focus": "Modular Asset Kit + Production #1", "deliverables": "Build base low-poly rig, 3 biomes, mic chain, & Remotion HUD templates (~16h) + script/produce Video #1 (~8h). Total ~24h."},
                {"week": "Week 2 (Days 8-14)", "focus": "Launch #1 & #2 + Linked Short #1", "deliverables": "Publish Video #1 (Day 8) + Linked Short #1 (Day 9); produce & publish Video #2 (Day 14). ~26h total."},
                {"week": "Week 3 (Days 15-21)", "focus": "Quantitative Crossover (#3 & #4) + 2 Shorts", "deliverables": "Publish Video #3 Three.js Monte Carlo crossover (Day 17) + Linked Short #2; produce & publish Video #4 (Day 21) + Short #3. ~25h total."},
                {"week": "Week 4 (Days 22-30)", "focus": "Engineering Test & Gate Audit (#5 & #6)", "deliverables": "Publish Video #5 (Day 24) + Short #4 & Video #6 Engineering stress test (Day 28) + Short #5; run Day-30 KPI Decision Gate audit. ~26h total."},
            ],
            "thumbnail_rules": [
                "Max 2-4 words in bold sans-serif OR zero text if predator/scale contrast communicates instantly.",
                "Pick 1 of 2 proven archetypes: (A) Dark/Minimalist Diorama with glowing focal hazard, or (B) High-Contrast Predator/Scale Split with 1 bright red/yellow focal cue ('Still King?').",
                "Check legibility at 168x94px (mobile feed scale) and run A/B Test & Compare on all 6 episodes.",
            ],
            "title_rules": [
                "Keep titles <= 58 characters to prevent mobile truncation.",
                "Lead with concrete stake or simulation number: 'Could X Survive...', '30 Days Trapped...', 'We Simulated X 1,000 Times'.",
                "Never duplicate thumbnail words verbatim—pair curiosity image with specific title stakes.",
            ],
        },
        "epistemic_ledger": {
            "verified_facts": [
                f"Official YouTube YPP rules verified HTTP 200 on 2026-12-05 (support.google.com/youtube/answer/72851, 13429240, 1311392, 14328491, 12504220; adsense/answer/14230): Tier 2 requires 1,000 subs + 4,000 LF watch hrs/365d OR 10M Shorts views/90d; under-18 creators require a parent/guardian AdSense account.",
                f"760 raw search rows deduplicated strictly to {audit_summary['videos']['unique_videos']} unique videos (19 duplicate rows collapsed); {audit_summary['videos']['audit_valid_english_unique']} audit-valid English Tier-1 unique videos; 37 stale (>90d) videos separated from 30d (516 valid) and 90d (575 valid) window metrics.",
                f"195 sampled channels audited: {audit_summary['channels']['valid_retained']} valid retained ({audit_summary['channels']['reclassified_to_true_niche']} reclassified to true niche), {audit_summary['channels']['excluded_total']} excluded ({audit_summary['channels']['excluded_off_topic']} off-topic incl. iLumesh Shorts, {audit_summary['channels']['excluded_meta_tutorial']} meta-AI tutorials, {audit_summary['channels']['excluded_non_english']} non-English/regional), {audit_summary['channels']['repeatability_downgrades']} repeatability downgrades.",
                f"122 suspicious/low-sub English channels verified via en-US channel headers: caught and fixed major UA-locale yt-dlp parsing bugs on IBM Technology (186 -> 1.86M), Engineered in Asia (165 -> 16.6K), The BlackVeil Files (172 -> 17.2K), while confirming core <10k proof channels (Mr. Extinct 1.71K, Era Swap 3.85K, Extinction Shift 829, What1fy 4.87K, Toggle Lab 355) are genuinely <10k.",
                f"Deep inspection coverage: 60 thumbnails + 18 YouTube sb0 storyboards visually inspected; 39/60 had real English captions (top narrated explainers measured at 164-173 WPM vs PADLOX 8.3 WPM); 21/60 explicitly labeled Metadata & Visual Only.",
                f"Observed subscriber conversion calculated from public channel totals: Mr. Extinct ~1.5/1k, Era Swap ~1.05/1k, What1fy ~1.2-1.7/1k, Extinction Shift ~3.3/1k, Possiblo ~4.3/1k, The Entire War ~4.9/1k, Exploded Works ~7.1/1k.",
            ],
            "estimates": [
                "Tier-1 Long-Form and Shorts USD RPM bands across all niches (uncertain industry estimates anchored to public secondary benchmarks such as AIR Media-Tech, not observed private Studio data).",
                "Monthly revenue at scale (150k-800k monthly LF views) and Time-to-YPP Month 3-11 trajectories (deterministic ramp curves using calibrated sub conversion and AVD estimates).",
                "Solo 8-stage production hours per video (9.5h-20.5h) and per-video tool/credit cost ($3-$24) estimated for this creator's Blender/Three.js/Remotion + own voice stack.",
                "Analytical weights and 4 qualitative niche scores (Monetization Potential, Production Feasibility, Long-Term Sustainability, Monetization Safety) — checked against equal/empirical-only sensitivity profiles.",
            ],
            "assumptions": [
                "Audience skews toward English Tier-1 markets (US/UK/CA/AU) given Tier-1 English packaging, narration, and topics.",
                "Creator sustains 21-28 hours/week (3-4h/day) within a <=$25/video cash limit, using modular Blender/Three.js/Remotion templates rather than bespoke per-frame VFX.",
                "Creator always adds original spoken English narration (~165 WPM) rather than silent physics loops or un-narrated size comparisons to mitigate Inauthentic Content YPP rejection.",
            ],
            "unresolved_uncertainties": [
                "10 of 23 niches remain un-audited by vidIQ Search Companion (highlighted with 'No vidIQ' badges; Search Companion is free-tier basic only).",
                "vidIQ video-level VPH & Outlier scores cover only 18/741 unique videos (2.4% — the 18 flagship watch audits), not the full 741-video corpus.",
                "True private YouTube Studio CTR, AVD retention curves, Browse vs Search split, and exact niche RPMs cannot be observed externally.",
                "Like counts (198 missing), comment counts (264 missing), and 20 channel subscriber counts were unavailable via public metadata and are kept null.",
                "Zero guarantee of YPP approval speed or algorithmic pickup from 0 subscribers; individual channel execution still dominates variance.",
            ],
        },
        "sensitivity_summary": sensitivity["top_5_by_profile"],
    }

    (PROCESSED_DIR / "strategy.json").write_text(json.dumps(strategy, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Successfully built audited monetization_models.json, production_models.json, and strategy.json!")


if __name__ == "__main__":
    main()
