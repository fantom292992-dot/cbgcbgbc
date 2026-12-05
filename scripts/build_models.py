import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "research" / "processed-data"
SOURCES_DIR = ROOT / "research" / "sources"


def simulate_ypp_curve(uploads_per_month, views_per_upload, avd_min, subs_per_1k, is_shorts=False):
    """Deterministic month-by-month 12-month growth simulation from repeatable median assumptions."""
    months = []
    cum_views = 0
    cum_hours = 0.0
    cum_subs = 0
    # Typical channel ramp factor: months 1-2 = 0.45x, months 3-4 = 0.8x, months 5+ = 1.0x-1.25x
    ramps = [0.35, 0.55, 0.75, 0.90, 1.0, 1.05, 1.1, 1.15, 1.2, 1.25, 1.3, 1.35]
    tier1_month = None
    tier2_month = None

    # Track rolling 90d shorts views if shorts-based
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
    return {
        "tier1_month": tier1_month,
        "tier2_month": tier2_month,
        "trajectory": months,
    }


def main():
    policies = json.loads((SOURCES_DIR / "ypp_policies.json").read_text(encoding="utf-8"))
    niches = json.loads((PROCESSED_DIR / "niches_scored.json").read_text(encoding="utf-8"))
    niche_map = {n["slug"]: n for n in niches}

    # 7 deeply analyzed niches: Top 5 Overall + #1 Long-Term Revenue (3d-engineering-explainers) + Code Moat (monte-carlo-simulations)
    monetization_entries = [
        {
            "niche_slug": "extreme-survival-scenarios",
            "niche_name": niche_map["extreme-survival-scenarios"]["name"],
            "primary_format": "Long-Form (8-15 min) + Modular Shorts Funnel",
            "rpm_estimates_usd": {
                "long_form_conservative": 4.20,
                "long_form_moderate": 6.80,
                "long_form_optimistic": 10.50,
                "shorts_conservative": 0.06,
                "shorts_moderate": 0.12,
                "shorts_optimistic": 0.22,
                "provenance": "estimate (Tier-1 US/UK/CA/AU edutainment RPM range anchored to public industry benchmarks)",
            },
            "revenue_scenarios_at_scale": {
                "conservative_monthly_usd": 630,   # 150k LF views * $4.20
                "moderate_monthly_usd": 2720,     # 400k LF views * $6.80
                "optimistic_monthly_usd": 10500,  # 1.0M LF views * $10.50
                "assumptions": "Assumes 150k / 400k / 1.0M monthly Tier-1 long-form views after establishing repeatability; excludes Shorts bonus.",
            },
            "safety_score": 8.5,
            "safety_factors": {
                "copyright_exposure": "Low (100% original 3D/2D scenes & charts)",
                "third_party_footage_reliance": "None to Minimal (optional fossil/news photo citations)",
                "original_narration": "Yes (creator's own English voice at ~165-171 WPM)",
                "original_scripting": "Yes (custom survival rules, day-by-day escalation)",
                "original_animation": "Yes (Blender low-poly / stylized 2D + Remotion HUD)",
                "transformative_contribution": "Very High (original scenario simulation & educational physics/biology)",
                "repetitiveness_risk": "Low (each survival constraint creates distinct mechanics)",
                "reused_content_risk": "Very Low",
                "inauthentic_content_risk": "Very Low when narrated",
                "ai_disclosure_needed": "No for stylized 3D/2D; Yes ONLY if realistic synthetic video/Higgsfield face-swap of real events/people is used",
            },
            "safety_remediation": [
                "Keep violence cartoonish/clinical (oxygen bars, 'skull/pass' icons like Mr. Extinct) rather than graphic gore to avoid limited-ad yellow icons.",
                "Pair Shorts strictly as vertical cutdowns/teasers linked via 'Related Video' to 8+ min long-form episodes so Shorts do not cannibalize AdSense RPM.",
            ],
            "ypp_scenarios": {
                "format_modeled": "Long-Form Primary (8 uploads/month, 10-min avg, 4.8-min AVD, 6.5 subs per 1k views)",
                "pessimistic": {
                    "assumptions": "8 uploads/mo @ 4,500 median views/video, 4.2 min AVD, 5.0 subs/1k views",
                    **simulate_ypp_curve(8, 4500, 4.2, 5.0, is_shorts=False),
                },
                "realistic": {
                    "assumptions": "8 uploads/mo @ 14,000 median views/video (below Mr. Extinct 32k & What1fy 51.5k medians), 4.8 min AVD, 6.5 subs/1k views",
                    **simulate_ypp_curve(8, 14000, 4.8, 6.5, is_shorts=False),
                },
                "optimistic": {
                    "assumptions": "8 uploads/mo @ 32,000 median views/video (matching Mr. Extinct observed median), 5.2 min AVD, 8.0 subs/1k views",
                    **simulate_ypp_curve(8, 32000, 5.2, 8.0, is_shorts=False),
                },
            },
        },
        {
            "niche_slug": "prehistoric-paleo-3d",
            "niche_name": niche_map["prehistoric-paleo-3d"]["name"],
            "primary_format": "Long-Form (8-16 min) + Scale Shorts",
            "rpm_estimates_usd": {
                "long_form_conservative": 5.00,
                "long_form_moderate": 7.80,
                "long_form_optimistic": 11.50,
                "shorts_conservative": 0.05,
                "shorts_moderate": 0.10,
                "shorts_optimistic": 0.19,
                "provenance": "estimate (Science/Nature Documentary Tier-1 US/UK/CA/AU range)",
            },
            "revenue_scenarios_at_scale": {
                "conservative_monthly_usd": 600,
                "moderate_monthly_usd": 2340,
                "optimistic_monthly_usd": 9200,
                "assumptions": "Assumes 120k / 300k / 800k monthly Tier-1 long-form views.",
            },
            "safety_score": 9.0,
            "safety_factors": {
                "copyright_exposure": "Very Low (original Blender/2D creatures & biomes)",
                "third_party_footage_reliance": "None",
                "original_narration": "Yes (CRITICAL: narrated survival/science, NOT silent size charts!)",
                "original_scripting": "Yes (fossil evidence + survival mechanics)",
                "original_animation": "Yes (reusable rigged 3D/2D animal pack)",
                "transformative_contribution": "High",
                "repetitiveness_risk": "Moderate IF doing silent linear size comparisons (PRTK/SizeRush style); Low when framed as survival narratives",
                "reused_content_risk": "Very Low",
                "inauthentic_content_risk": "Low (as long as voiceover + unique ecology facts are included)",
                "ai_disclosure_needed": "No for stylized 3D/2D paleo animation",
            },
            "safety_remediation": [
                "NEVER publish silent linear size-comparison pans without voiceover—YouTube Inauthentic Content reviewers routinely flag silent sliding charts as repetitious.",
                "Narrate paleontological biology, bite force, and oxygen/climate constraints (like Mr. Extinct / Extinction Shift).",
            ],
            "ypp_scenarios": {
                "format_modeled": "Long-Form Primary (8 uploads/month, 10-min avg, 5.0-min AVD)",
                "pessimistic": {
                    "assumptions": "8 uploads/mo @ 3,800 views/video, 4.4 min AVD, 5.0 subs/1k",
                    **simulate_ypp_curve(8, 3800, 4.4, 5.0, is_shorts=False),
                },
                "realistic": {
                    "assumptions": "8 uploads/mo @ 12,000 views/video (conservative vs Era Swap 113k / Extinction Shift 42k medians), 5.0 min AVD, 6.5 subs/1k",
                    **simulate_ypp_curve(8, 12000, 5.0, 6.5, is_shorts=False),
                },
                "optimistic": {
                    "assumptions": "8 uploads/mo @ 35,000 views/video (matching Extinction Shift / Primal Rexonic medians), 5.5 min AVD, 7.5 subs/1k",
                    **simulate_ypp_curve(8, 35000, 5.5, 7.5, is_shorts=False),
                },
            },
        },
        {
            "niche_slug": "animated-storytelling",
            "niche_name": niche_map["animated-storytelling"]["name"],
            "primary_format": "Long-Form Short Films (5-12 min) or 3D Physics Shorts",
            "rpm_estimates_usd": {
                "long_form_conservative": 3.20,
                "long_form_moderate": 5.20,
                "long_form_optimistic": 8.00,
                "shorts_conservative": 0.04,
                "shorts_moderate": 0.09,
                "shorts_optimistic": 0.16,
                "provenance": "estimate (Entertainment/Animation Tier-1 RPM range)",
            },
            "revenue_scenarios_at_scale": {
                "conservative_monthly_usd": 384,
                "moderate_monthly_usd": 1560,
                "optimistic_monthly_usd": 6400,
                "assumptions": "Assumes 120k / 300k / 800k monthly Tier-1 long-form views.",
            },
            "safety_score": 8.6,
            "safety_factors": {
                "copyright_exposure": "Low (original stories & characters)",
                "third_party_footage_reliance": "None",
                "original_narration": "Yes",
                "original_scripting": "Yes (original sci-fi/cosmic horror/fiction)",
                "original_animation": "Yes (Blender + AI-assisted keyframes + compositing)",
                "transformative_contribution": "Very High",
                "repetitiveness_risk": "Low",
                "reused_content_risk": "Very Low",
                "inauthentic_content_risk": "Low (provided stories are cohesive, not random AI clip montages)",
                "ai_disclosure_needed": "Yes if realistic AI video (e.g. Causality realistic war scenes) depicts realistic unoccurred events",
            },
            "safety_remediation": [
                "Maintain character & world consistency across shots so AI-assisted scenes feel authored, avoiding 'AI slop' audience drop-off.",
                "Apply YouTube Studio 'Altered or synthetic content' label whenever photorealistic AI scenes depict realistic settings.",
            ],
            "ypp_scenarios": {
                "format_modeled": "Long-Form Short Films (4 uploads/month due to higher animation hours, 7-min avg)",
                "pessimistic": {
                    "assumptions": "4 uploads/mo @ 5,000 views/video, 3.8 min AVD, 6.0 subs/1k",
                    **simulate_ypp_curve(4, 5000, 3.8, 6.0, is_shorts=False),
                },
                "realistic": {
                    "assumptions": "4 uploads/mo @ 18,000 views/video, 4.5 min AVD, 7.5 subs/1k",
                    **simulate_ypp_curve(4, 18000, 4.5, 7.5, is_shorts=False),
                },
                "optimistic": {
                    "assumptions": "4 uploads/mo @ 65,000 views/video (below Khalan Studio 82k / ByMosX 103k medians), 5.0 min AVD, 9.0 subs/1k",
                    **simulate_ypp_curve(4, 65000, 5.0, 9.0, is_shorts=False),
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
                "provenance": "estimate (History/Education Tier-1 US/UK/CA/AU range)",
            },
            "revenue_scenarios_at_scale": {
                "conservative_monthly_usd": 660,
                "moderate_monthly_usd": 2550,
                "optimistic_monthly_usd": 10000,
                "assumptions": "Assumes 120k / 300k / 800k monthly Tier-1 long-form views.",
            },
            "safety_score": 8.6,
            "safety_factors": {
                "copyright_exposure": "Low when using original comic/3D illustrations + maps (HIGH if ripping History Channel footage like never Told You!)",
                "third_party_footage_reliance": "None if using illustrated/Blender scenes + public domain archives",
                "original_narration": "Yes (~173 WPM documentary voiceover)",
                "original_scripting": "Yes",
                "original_animation": "Yes (consistent comic/map motion graphics)",
                "transformative_contribution": "Very High",
                "repetitiveness_risk": "Low",
                "reused_content_risk": "Low (when avoiding TV documentary clips)",
                "inauthentic_content_risk": "Low",
                "ai_disclosure_needed": "No for stylized comic/2D illustration; Yes if photorealistic synthetic historical video",
            },
            "safety_remediation": [
                "Follow The Entire War's clean illustrated + map model rather than pulling watermarked TV clips (spotted in never Told You storyboard).",
                "Frame military/conflict history objectively and educationally without graphic gore to prevent yellow-icon limited ads.",
            ],
            "ypp_scenarios": {
                "format_modeled": "Long-Form Documentaries (6 uploads/month, 16-min avg, 7.5-min AVD)",
                "pessimistic": {
                    "assumptions": "6 uploads/mo @ 4,000 views/video, 6.5 min AVD, 5.5 subs/1k",
                    **simulate_ypp_curve(6, 4000, 6.5, 5.5, is_shorts=False),
                },
                "realistic": {
                    "assumptions": "6 uploads/mo @ 14,000 views/video (vs The Entire War 24k median), 7.5 min AVD, 7.0 subs/1k",
                    **simulate_ypp_curve(6, 14000, 7.5, 7.0, is_shorts=False),
                },
                "optimistic": {
                    "assumptions": "6 uploads/mo @ 28,000 views/video, 8.2 min AVD, 8.5 subs/1k",
                    **simulate_ypp_curve(6, 28000, 8.2, 8.5, is_shorts=False),
                },
            },
        },
        {
            "niche_slug": "internet-culture-docs",
            "niche_name": niche_map["internet-culture-docs"]["name"],
            "primary_format": "Long-Form (18-40 min)",
            "rpm_estimates_usd": {
                "long_form_conservative": 4.00,
                "long_form_moderate": 6.20,
                "long_form_optimistic": 9.50,
                "shorts_conservative": 0.05,
                "shorts_moderate": 0.10,
                "shorts_optimistic": 0.18,
                "provenance": "estimate (Entertainment/Commentary Tier-1 RPM range)",
            },
            "revenue_scenarios_at_scale": {
                "conservative_monthly_usd": 600,
                "moderate_monthly_usd": 2480,
                "optimistic_monthly_usd": 9500,
                "assumptions": "Assumes 150k / 400k / 1.0M monthly Tier-1 long-form views.",
            },
            "safety_score": 6.4,
            "safety_factors": {
                "copyright_exposure": "Moderate-High (creator clips, music, stream VODs)",
                "third_party_footage_reliance": "High (screenshots, clips, tweets, news articles)",
                "original_narration": "Yes (152-204 WPM deep commentary)",
                "original_scripting": "Yes (investigative synthesis)",
                "original_animation": "Low-Moderate (motion graphics + Remotion evidence cards)",
                "transformative_contribution": "High IF structured as critique/investigation",
                "repetitiveness_risk": "Low",
                "reused_content_risk": "Moderate (requires frequent original commentary & visual overlays)",
                "inauthentic_content_risk": "Low",
                "ai_disclosure_needed": "No (unless synthesizing voices/likenesses)",
            },
            "safety_remediation": [
                "Keep third-party video clips under 5-8s bursts paired with Remotion data cards, highlighted text overlays, and continuous original narration.",
                "Avoid defamation/harassment targets and sensitive crime allegations that trigger advertiser suitability restrictions.",
            ],
            "ypp_scenarios": {
                "format_modeled": "Long-Form Investigative Docs (6 uploads/month, 22-min avg, 9.0-min AVD)",
                "pessimistic": {
                    "assumptions": "6 uploads/mo @ 4,500 views/video, 7.5 min AVD, 5.0 subs/1k",
                    **simulate_ypp_curve(6, 4500, 7.5, 5.0, is_shorts=False),
                },
                "realistic": {
                    "assumptions": "6 uploads/mo @ 16,000 views/video (vs LooniTalkzz 30k / BriBreezy 36.5k medians), 9.0 min AVD, 6.5 subs/1k",
                    **simulate_ypp_curve(6, 16000, 9.0, 6.5, is_shorts=False),
                },
                "optimistic": {
                    "assumptions": "6 uploads/mo @ 40,000 views/video, 10.0 min AVD, 8.0 subs/1k",
                    **simulate_ypp_curve(6, 40000, 10.0, 8.0, is_shorts=False),
                },
            },
        },
        {
            "niche_slug": "3d-engineering-explainers",
            "niche_name": niche_map["3d-engineering-explainers"]["name"],
            "primary_format": "Long-Form (12-28 min) + Modular 3D Cutaway Shorts",
            "rpm_estimates_usd": {
                "long_form_conservative": 7.50,
                "long_form_moderate": 11.50,
                "long_form_optimistic": 16.50,
                "shorts_conservative": 0.10,
                "shorts_moderate": 0.22,
                "shorts_optimistic": 0.35,
                "provenance": "estimate (Tech/Engineering Education Tier-1 US/UK/CA/AU range)",
            },
            "revenue_scenarios_at_scale": {
                "conservative_monthly_usd": 900,
                "moderate_monthly_usd": 3450,
                "optimistic_monthly_usd": 13200,
                "assumptions": "Assumes 120k / 300k / 800k monthly Tier-1 long-form views; unlocks B2B/engineering sponsorship upside.",
            },
            "safety_score": 9.4,
            "safety_factors": {
                "copyright_exposure": "Near Zero (100% original Blender/Three.js CAD & diagrams)",
                "third_party_footage_reliance": "None",
                "original_narration": "Yes (~166 WPM crisp instructional voiceover)",
                "original_scripting": "Yes (deep first-principles engineering breakdowns)",
                "original_animation": "Yes (original 3D cutaways & motion callouts)",
                "transformative_contribution": "Maximum (100% original IP)",
                "repetitiveness_risk": "Very Low",
                "reused_content_risk": "Near Zero",
                "inauthentic_content_risk": "Near Zero",
                "ai_disclosure_needed": "No (3D CGI/CAD education is explicitly exempt from synthetic realistic-event labels)",
            },
            "safety_remediation": [
                "Use stylized clean matte Blender shaders (like Exploded Works) rather than photorealistic textures to cut render time by 80% while preserving visual clarity.",
            ],
            "ypp_scenarios": {
                "format_modeled": "Long-Form Technical Explainers (5 uploads/month, 16-min avg, 7.5-min AVD)",
                "pessimistic": {
                    "assumptions": "5 uploads/mo @ 3,500 views/video, 6.5 min AVD, 6.0 subs/1k",
                    **simulate_ypp_curve(5, 3500, 6.5, 6.0, is_shorts=False),
                },
                "realistic": {
                    "assumptions": "5 uploads/mo @ 14,000 views/video (vs Exploded Works 40k median), 7.5 min AVD, 8.0 subs/1k",
                    **simulate_ypp_curve(5, 14000, 7.5, 8.0, is_shorts=False),
                },
                "optimistic": {
                    "assumptions": "5 uploads/mo @ 38,000 views/video (matching Exploded Works 40k median), 8.5 min AVD, 9.5 subs/1k",
                    **simulate_ypp_curve(5, 38000, 8.5, 9.5, is_shorts=False),
                },
            },
        },
        {
            "niche_slug": "monte-carlo-simulations",
            "niche_name": niche_map["monte-carlo-simulations"]["name"],
            "primary_format": "Hybrid (Three.js/Blender 8-12m LF + Viral Physics Shorts)",
            "rpm_estimates_usd": {
                "long_form_conservative": 5.50,
                "long_form_moderate": 8.20,
                "long_form_optimistic": 12.00,
                "shorts_conservative": 0.06,
                "shorts_moderate": 0.13,
                "shorts_optimistic": 0.24,
                "provenance": "estimate (Tech/Science Simulation Tier-1 range; assumes narrated long-form)",
            },
            "revenue_scenarios_at_scale": {
                "conservative_monthly_usd": 660,
                "moderate_monthly_usd": 2460,
                "optimistic_monthly_usd": 9600,
                "assumptions": "Assumes 120k / 300k / 800k monthly Tier-1 long-form views.",
            },
            "safety_score": 7.8,
            "safety_factors": {
                "copyright_exposure": "Near Zero (100% original Three.js / Python / Blender code renders)",
                "third_party_footage_reliance": "None",
                "original_narration": "REQUIRED (silent loops like PADLOX 8.3 WPM risk Inauthentic Content rejection!)",
                "original_scripting": "Yes (explain probability/physics rules & counterintuitive results)",
                "original_animation": "Yes (procedural Three.js/Blender)",
                "transformative_contribution": "High when narrated; Low if un-narrated compilation",
                "repetitiveness_risk": "Moderate-High if reusing identical ball-bounce templates without narrative variation",
                "reused_content_risk": "Very Low",
                "inauthentic_content_risk": "Moderate (HIGH if silent; LOW if narrated & framed like Toggle Lab / Visual Mathematics Lab)",
                "ai_disclosure_needed": "No (procedural 3D/code simulation)",
            },
            "safety_remediation": [
                "MANDATORY: Always include original English voiceover explaining the experiment setup, edge cases, and math/physics takeaways—never publish silent compilation loops.",
                "Vary simulation premises (maritime/disaster/ecology/probability) rather than repeating identical bouncing ball tracks.",
            ],
            "ypp_scenarios": {
                "format_modeled": "Narrated Long-Form Simulations (8 uploads/month, 9-min avg, 4.5-min AVD)",
                "pessimistic": {
                    "assumptions": "8 uploads/mo @ 3,500 views/video, 4.0 min AVD, 5.0 subs/1k",
                    **simulate_ypp_curve(8, 3500, 4.0, 5.0, is_shorts=False),
                },
                "realistic": {
                    "assumptions": "8 uploads/mo @ 12,000 views/video (vs PADLOX 11k / Visual Math Lab 26k medians), 4.5 min AVD, 6.5 subs/1k",
                    **simulate_ypp_curve(8, 12000, 4.5, 6.5, is_shorts=False),
                },
                "optimistic": {
                    "assumptions": "8 uploads/mo @ 26,000 views/video (matching Visual Mathematics Lab median), 5.0 min AVD, 8.0 subs/1k",
                    **simulate_ypp_curve(8, 26000, 5.0, 8.0, is_shorts=False),
                },
            },
        },
    ]

    # Also add a pure Shorts-only YPP benchmark model so Shorts vs Long-Form math is crystal clear
    shorts_vs_long_comparison = {
        "shorts_ypp_benchmark": simulate_ypp_curve(24, 95000, 0.5, 2.2, is_shorts=True),
        "summary": "To hit Tier 2 Full Ad Monetization via Shorts requires 10,000,000 qualified Shorts views within ANY rolling 90-day window (~111,111 views/day every day for 90 days) PLUS 1,000 subscribers, and still earns ~$0.06-$0.22 RPM (45% creator pool share). By contrast, 10-16 min narrated Long-Form requires only ~50,000-65,000 total watch-page views at a 4.5-7.5 min AVD over 12 months to hit 4,000 watch hours, and earns $5.50-$16.50 RPM (55% direct ad share).",
    }

    monetization_payload = {
        "verified_policies": policies,
        "shorts_vs_long_form_comparison": shorts_vs_long_comparison,
        "niches": monetization_entries,
    }
    (PROCESSED_DIR / "monetization_models.json").write_text(json.dumps(monetization_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    # Phase 5B: Production Feasibility Matrix (3-4h/day = 21-28h/week, <=$25/video)
    production_entries = [
        {
            "niche_slug": "extreme-survival-scenarios",
            "niche_name": niche_map["extreme-survival-scenarios"]["name"],
            "stages_hours": {"research": 1.5, "scripting": 2.0, "voice_recording": 0.75, "visual_production": 3.5, "editing": 2.0, "thumbnail": 0.75, "qc": 0.5},
            "total_hours_per_video": 11.0,
            "weekly_output_capacity": "2 Long-Form videos/week (22 hrs) OR 1 LF + 3 Shorts/week (20 hrs)",
            "estimated_cost_per_video_usd": 8.0,
            "cost_breakdown": "Free Blender/Remotion/Three.js + own mic ($0) + optional $5-$8 AI image/SFX credits",
            "best_tools": ["Blender (low-poly capsule/environment rigs)", "Remotion (timeline counters, day cards, oxygen bars)", "AI image gen for 2D cutout props (Mr. Extinct style)", "DaVinci Resolve / Premiere", "Own English voiceover"],
            "free_alternatives": ["Blender 4.x ($0)", "Remotion open-source ($0)", "DaVinci Resolve Free ($0)", "Audacity ($0)", "Photopea / Figma Free ($0)"],
            "automation_potential": "High (Remotion JSON-driven HUD/stat templates, reusable Blender island/room/ocean rigs)",
            "human_creative_core": "Absurd/compelling survival logic, escalation twists, tight 165-171 WPM comedic/dramatic delivery, high-contrast thumbnail hook",
            "technical_difficulty": "Medium",
            "bottlenecks": ["Custom per-episode 3D poses/environments if not kept modular (use Extinction Shift capsule-stickman or Mr. Extinct 2D cutout discipline)"],
            "scalability_rating": "9/10",
            "fits_budget_and_time": True,
        },
        {
            "niche_slug": "prehistoric-paleo-3d",
            "niche_name": niche_map["prehistoric-paleo-3d"]["name"],
            "stages_hours": {"research": 1.5, "scripting": 1.75, "voice_recording": 0.75, "visual_production": 3.5, "editing": 1.75, "thumbnail": 0.75, "qc": 0.5},
            "total_hours_per_video": 10.5,
            "weekly_output_capacity": "2 Long-Form videos/week + 2 Shorts cutdowns (24 hrs)",
            "estimated_cost_per_video_usd": 10.0,
            "cost_breakdown": "Amortized 3D creature packs / Sketchfab CC assets ($0-$10/vid) + Blender + Remotion ($0)",
            "best_tools": ["Blender (reusable rigged dino/marine biomes)", "Three.js (automated scale comparison lineups)", "Remotion (stat cards, oxygen/bite-force gauges)", "Own English voiceover"],
            "free_alternatives": ["Blender ($0)", "Sketchfab CC0/CC-BY paleo models ($0)", "Three.js ($0)", "DaVinci Resolve ($0)"],
            "automation_potential": "Very High (build 3 base biomes: Ocean, Snowy Valley, City Street; swap rigged creature assets + Remotion stat plates)",
            "human_creative_core": "Fossil accuracy, pass/fail survival narrative framing (never silent charts!), charismatic predator-scale thumbnails",
            "technical_difficulty": "Medium",
            "bottlenecks": ["Week 1 upfront setup of 10-15 reusable creature rigs; fast once library exists"],
            "scalability_rating": "8.5/10",
            "fits_budget_and_time": True,
        },
        {
            "niche_slug": "monte-carlo-simulations",
            "niche_name": niche_map["monte-carlo-simulations"]["name"],
            "stages_hours": {"research": 0.75, "scripting": 1.25, "voice_recording": 0.5, "visual_production": 2.5, "editing": 1.25, "thumbnail": 0.5, "qc": 0.5},
            "total_hours_per_video": 7.25,
            "weekly_output_capacity": "3 Long-Form videos/week (21.75 hrs) OR 2 LF + 4 Shorts (23 hrs)",
            "estimated_cost_per_video_usd": 3.0,
            "cost_breakdown": "$0-$3 (Three.js/Python/Blender runs locally for free)",
            "best_tools": ["Three.js + headless Chromium/WebGL capture", "Python simulation scripts", "Blender Geometry Nodes / Rigid Body", "Remotion live probability graphs", "Own English voiceover"],
            "free_alternatives": ["Three.js ($0)", "Python NumPy/Matplotlib ($0)", "Blender ($0)", "Remotion ($0)"],
            "automation_potential": "Maximum (90% of visual footage is procedurally simulated from code parameters!)",
            "human_creative_core": "Designing intriguing real-world/counterintuitive experiments ('We Sailed Titanic 1,000 Times') + mandatory engaging storytelling voiceover",
            "technical_difficulty": "Medium-High (requires JavaScript/Three.js or Blender physics coding — direct match for this creator!)",
            "bottlenecks": ["Preventing visual monotony across episodes; requires changing 3D environments & framing the stakes verbally"],
            "scalability_rating": "9.5/10",
            "fits_budget_and_time": True,
        },
        {
            "niche_slug": "3d-engineering-explainers",
            "niche_name": niche_map["3d-engineering-explainers"]["name"],
            "stages_hours": {"research": 2.5, "scripting": 2.5, "voice_recording": 1.0, "visual_production": 5.5, "editing": 2.25, "thumbnail": 0.75, "qc": 0.5},
            "total_hours_per_video": 15.0,
            "weekly_output_capacity": "1.5 Long-Form videos/week (1 video every 4-5 days at 22-25 hrs/week)",
            "estimated_cost_per_video_usd": 12.0,
            "cost_breakdown": "Optional CAD/KitBash/BlenderMarket props amortized ($5-$12/vid) + local Blender render ($0)",
            "best_tools": ["Blender (clean stylized matte shaders & exploded cutaways)", "Three.js (interactive particle/electron/signal flows)", "Remotion (HUD gauges, pointer labels, equations)", "Own English voiceover"],
            "free_alternatives": ["Blender ($0)", "GrabCAD / Free3D mechanical parts ($0)", "Three.js ($0)", "Remotion ($0)"],
            "automation_potential": "Moderate-High (reusable wire/electron/gear/PCB procedural shader nodes & Remotion label components)",
            "human_creative_core": "Simplifying complex physics/engineering into crystal-clear visual metaphors and tight 165 WPM scripts",
            "technical_difficulty": "High",
            "bottlenecks": ["3D modeling custom mechanisms takes longest; solved by keeping 8-12 min tighter episodes initially and reusing modular mechanical parts"],
            "scalability_rating": "8/10",
            "fits_budget_and_time": True,
        },
        {
            "niche_slug": "history-visual-docs",
            "niche_name": niche_map["history-visual-docs"]["name"],
            "stages_hours": {"research": 2.5, "scripting": 2.25, "voice_recording": 1.0, "visual_production": 3.5, "editing": 2.25, "thumbnail": 0.75, "qc": 0.5},
            "total_hours_per_video": 12.75,
            "weekly_output_capacity": "1.5-2 Long-Form documentaries/week (25.5 hrs for 2)",
            "estimated_cost_per_video_usd": 18.0,
            "cost_breakdown": "AI illustration generation credits (~$10-$18 for 80-120 consistent comic-style frames) + Remotion/maps ($0)",
            "best_tools": ["Consistent-style AI illustration (Flux/Midjourney style-ref)", "Remotion / Mapbox / Three.js animated troop & border maps", "Hand-lettered comic overlay templates", "Own English voiceover"],
            "free_alternatives": ["Local Flux/SDXL image generation ($0 GPU)", "QGIS / Natural Earth vector maps ($0)", "Wikimedia Commons public domain maps ($0)"],
            "automation_potential": "High (batch-prompted scene plates + Remotion Ken Burns & map-arrow animation components)",
            "human_creative_core": "Historical verification, narrative compression ('ENTIRE History in 17 Min'), gripping climax-first openings",
            "technical_difficulty": "Low-Medium",
            "bottlenecks": ["Maintaining consistent historical illustration style & avoiding hallucinations in uniforms/maps"],
            "scalability_rating": "8/10",
            "fits_budget_and_time": True,
        },
        {
            "niche_slug": "internet-culture-docs",
            "niche_name": niche_map["internet-culture-docs"]["name"],
            "stages_hours": {"research": 3.0, "scripting": 2.5, "voice_recording": 1.25, "visual_production": 2.25, "editing": 2.5, "thumbnail": 0.75, "qc": 0.5},
            "total_hours_per_video": 12.75,
            "weekly_output_capacity": "1.5-2 Long-Form documentaries/week (25.5 hrs for 2)",
            "estimated_cost_per_video_usd": 5.0,
            "cost_breakdown": "$0-$5 (screenshots, public tweets/archived articles, Remotion motion cards, own voice)",
            "best_tools": ["Remotion (animated tweet/Reddit/headline evidence cards)", "DaVinci Resolve", "Optional Higgsfield persona/talking-head or faceless desk", "Own English voiceover"],
            "free_alternatives": ["OBS / browser capture ($0)", "Remotion ($0)", "DaVinci Resolve ($0)"],
            "automation_potential": "Moderate (Remotion automated tweet/article highlight generators)",
            "human_creative_core": "Deep internet sleuthing, verifying primary sources, compelling investigative voice & ethical framing",
            "technical_difficulty": "Low-Medium",
            "bottlenecks": ["Time spent verifying timelines & clearing third-party clip fair-use commentary ratios"],
            "scalability_rating": "7/10",
            "fits_budget_and_time": True,
        },
        {
            "niche_slug": "animated-storytelling",
            "niche_name": niche_map["animated-storytelling"]["name"],
            "stages_hours": {"research": 1.0, "scripting": 2.5, "voice_recording": 1.0, "visual_production": 8.0, "editing": 2.5, "thumbnail": 0.75, "qc": 0.75},
            "total_hours_per_video": 16.5,
            "weekly_output_capacity": "1 Long-Form short film every 5-6 days (at 21-25 hrs/week); faster for <60s Shorts",
            "estimated_cost_per_video_usd": 24.0,
            "cost_breakdown": "$15-$24 in AI video/image generation credits (Kling/Runway/Luma/Higgsfield) if doing cinematic AI sci-fi, or $0 in pure stylized Blender",
            "best_tools": ["Blender + AI-assisted keyframe/video generation", "Higgsfield (optional character/face consistency)", "Sound design / atmospheric SFX layering", "Own voice acting"],
            "free_alternatives": ["Pure stylized Blender low-poly ($0)", "Free SFX libraries (Freesound CC0)", "DaVinci Resolve ($0)"],
            "automation_potential": "Low-Moderate (requires tight per-shot artistic direction to avoid incoherent AI artifacts)",
            "human_creative_core": "Original fiction writing, atmospheric pacing, audio-visual horror/sci-fi tension",
            "technical_difficulty": "High",
            "bottlenecks": ["AI video generation credit burn easily approaches/exceeds $25/video cap on 8-10 min films; high shot-consistency effort"],
            "scalability_rating": "6.5/10",
            "fits_budget_and_time": True,
        },
    ]
    (PROCESSED_DIR / "production_models.json").write_text(json.dumps(production_entries, indent=2, ensure_ascii=False), encoding="utf-8")

    # Phase 6: Decisive Final Strategy & 30-Day Launch Plan
    strategy = {
        "executive_verdict": {
            "A_best_overall": {
                "niche_slug": "extreme-survival-scenarios",
                "title": "3D / Stylized 'What-If & Extreme Survival' Simulations (Hybrid Long-Form Core + Linked Shorts)",
                "why_it_won": "Ranks #1 Overall (8.96/10), #1 Fastest Potential YPP, #1 Difficulty/Opportunity Balance, and #1 in verified small-channel (<50k) repeatability (14 independent repeatable small channels and 16 unique small-channel 30d breakouts), paired with vidIQ Keyword Score 70 (HIGH) and Low competition. Crucially, visual storyboard inspection proved winners do NOT use expensive Hollywood CGI—Mr. Extinct (1,670 subs, 32k median) uses clean 2D vector cutouts + data bars, Extinction Shift (815 subs, 42k median) uses a single low-poly Blender stickman, and Elsewhere chronicles (3,300 subs, 655k views) uses one rigged humanoid on one island.",
                "supporting_channels": [
                    {"name": "Mr. Extinct", "subs": 1670, "median_views": 32000, "url": "https://www.youtube.com/channel/UC2MaaIjaRPRzTo1U8YzIqeQ"},
                    {"name": "What1fy", "subs": 4660, "median_views": 51500, "url": "https://www.youtube.com/channel/UCGOm49IO4nPkOmBhNPm84IA"},
                    {"name": "Extinction Shift", "subs": 815, "median_views": 42000, "url": "https://www.youtube.com/channel/UCYoRZsfVuxC-imA1wBN7b7w"},
                    {"name": "Elsewhere chronicles", "subs": 3300, "median_views": 2600, "url": "https://www.youtube.com/channel/UCTbHIVABoFbZGGvBm7I3gxg"},
                ],
                "supporting_videos": [
                    {"title": "Would A Sperm Whale Survive Every Prehistoric Ocean?", "views": 654504, "url": "https://www.youtube.com/watch?v=4s4P9alhh0E"},
                    {"title": "Scientists Left Claude Alone on a Simulated Island for 30 Hours", "views": 655099, "url": "https://www.youtube.com/watch?v=Jql5lhC3Z1Q"},
                    {"title": "What If Everything Your Mom Said Came True?", "views": 634984, "url": "https://www.youtube.com/watch?v=pFy4sonPXJ4"},
                    {"title": "Dinosaur Outbreak: 30 Days Trapped On The 30th Floor", "views": 33165, "url": "https://www.youtube.com/watch?v=XOfYDK2Zefc"},
                ],
                "production_strategy": "Build one reusable modular Blender + Remotion survival kit (1 rigged low-poly protagonist + 3 environments: Deep Ocean, Urban High-Rise, Isolated Island + Remotion HUD survival meters: Oxygen/Calories/Day Counter). Narrate in your own English voice at 165-171 WPM. Publish 2 Long-Form videos/week (8-12 min) plus 2 derivative Shorts linked directly to the parent long-form episode.",
                "new_creator_accessibility": "Zero existing audience required; curiosity-gap survival premises earn Browse/Home feed testing regardless of 0 subscribers, and stylized low-poly/2D cutaways fit cleanly inside 11 hrs/video (~2 videos/week within 21-28 hrs) at ~$8/video.",
                "failure_modes": ["Over-scoping Blender CGI beyond 3-4h/day causing burnout", "Publishing weak/generic premises without an immediate 0-10s visual crisis hook", "Over-relying on Shorts without driving viewers to 8+ min long-form episodes"],
            },
            "B_fastest_monetization": {
                "niche_slug": "extreme-survival-scenarios",
                "title": "Narrative 3D Survival & Prehistoric 'What-If' Long-Form (Accelerated by 1-2 Linked Shorts/Week)",
                "why_it_won": "Beats pure Shorts on real monetization speed: hitting 4,000 long-form watch hours requires ~50,000 total watch-page views at a 4.8-min AVD (achievable in ~3-5 months at realistic 14k median views/video), whereas Shorts requires 10,000,000 views in 90 days for Tier 2 ad sharing. Combining narrative Long-Form with prehistoric survival crossovers (Mr. Extinct / Extinction Shift) maximizes both watch hours per view and small-channel breakout odds.",
                "supporting_channels": [
                    {"name": "Extinction Shift", "subs": 815, "median_views": 42000, "url": "https://www.youtube.com/channel/UCYoRZsfVuxC-imA1wBN7b7w"},
                    {"name": "Era Swap", "subs": 3800, "median_views": 113000, "url": "https://www.youtube.com/channel/UCn2abhriupGV_xLn-TVwfGA"},
                    {"name": "Mr. Extinct", "subs": 1670, "median_views": 32000, "url": "https://www.youtube.com/channel/UC2MaaIjaRPRzTo1U8YzIqeQ"},
                ],
                "supporting_videos": [
                    {"title": "How Long Would the Scariest Dinosaurs Survive in Today's World?", "views": 112681, "url": "https://www.youtube.com/watch?v=2xFb_42YZYI"},
                    {"title": "Would A Sperm Whale Survive Every Prehistoric Ocean?", "views": 654504, "url": "https://www.youtube.com/watch?v=4s4P9alhh0E"},
                ],
                "production_strategy": "Target 8-12 minute narrated 'Pass/Fail Survival' gauntlets (6-8 escalating eras/stages per video) where a single Blender/2D asset set powers rapid 10-hour turnarounds, plus 1-2 vertical 35s teaser Shorts pointing via Related Video to the full episode.",
                "new_creator_accessibility": "High watch-hour density per view + proven sub-5k channel medians (32k-113k views).",
                "failure_modes": ["Dropping narration and turning into silent comparison videos (triggers Inauthentic Content rejection at YPP review)", "Poor thumbnail contrast at mobile sizes"],
            },
            "C_best_long_term_business": {
                "niche_slug": "3d-engineering-explainers",
                "title": "3D Engineering & 'How It Works' Explainers (Long-Term IP & Sponsorship Asset)",
                "why_it_won": "Ranked #1 in Long-Term Advertising Revenue potential across all 23 niches: 9.4/10 Monetization Safety (100% original Blender/Three.js IP), highest vidIQ Keyword Score (72 HIGH, Very high search volume), evergreen 5+ year search tail, and estimated $7.50-$16.50 Tier-1 Long-Form RPM plus high-ticket engineering/software sponsorship potential. Exploded Works (22,500 subs, 40k median, 13 hits >=20k) hit 8.1K VPH / 18.1x outlier on 'How WiFi Actually Works'.",
                "supporting_channels": [
                    {"name": "Exploded Works", "subs": 22500, "median_views": 40000, "url": "https://www.youtube.com/channel/UCbtcMFuRIpCfgLI9rHwRCXw"},
                    {"name": "Pile To Palace", "subs": 26400, "median_views": 666000, "url": "https://www.youtube.com/channel/UCTq1rPqYWBgaOnLJ0EUddeA"},
                    {"name": "Guitar Assembly", "subs": 2450, "median_views": 30000, "url": "https://www.youtube.com/channel/UCxP_example_check"},
                ],
                "supporting_videos": [
                    {"title": "How Electricity Actually Works (3D Animation)", "views": 387906, "url": "https://www.youtube.com/watch?v=dV5WhAYSmkQ"},
                    {"title": "How Computers Actually Work (3D Animation)", "views": 175315, "url": "https://www.youtube.com/watch?v=6WHizJ8CSPY"},
                    {"title": "How a Toilet Becomes a Secret Elevator", "views": 1028382, "url": "https://www.youtube.com/shorts/v08WTP6N0Fk"},
                ],
                "production_strategy": "Use Exploded Works' stylized matte Blender shader aesthetic (not photorealistic raytracing) paired with Three.js particle/electron flows and Remotion callout pills. Start with tighter 8-10 min single-mechanism explainers before expanding to 25-30 min deep dives once templates are built, OR pivot your validated Survival channel toward engineering cutaways in Month 4-6.",
                "new_creator_accessibility": "Higher modeling ramp (~15 hrs/video initially), so slower upload cadence (1 video every 5 days), making it ideal as a Month 4+ flagship evolution or dedicated long-term moat once workflow speed improves.",
                "failure_modes": ["Slow initial upload velocity during YPP climb if episodes take >20 hrs each", "Overly academic titles instead of curiosity-driven 'How X Actually Works' hooks"],
            },
            "D_best_alternative": {
                "niche_slug": "monte-carlo-simulations",
                "title": "Narrated Computational & Physics Simulations ('We Simulated X 1,000 Times' via Three.js/Blender)",
                "why_it_won": "Ranked #4 in Difficulty/Opportunity Balance, #1 in Competition Ease (9.8/10, Low vidIQ competition, highest 7-day search turnover 3/14), and #1 in Production Feasibility (8.8/10 — only ~7.25 hrs/video, 3 videos/week possible!). Uniquely leverages this creator's Three.js + Blender + Remotion coding edge.",
                "supporting_channels": [
                    {"name": "Visual Mathematics Lab", "subs": 896, "median_views": 26000, "url": "https://www.youtube.com/channel/UCtZchqYOJCjt4BEEm-mT0-Q"},
                    {"name": "PADLOX", "subs": 2840, "median_views": 11000, "url": "https://www.youtube.com/channel/UCd76Dn8uJH8jq9xzhB9QbJA"},
                    {"name": "Toggle Lab", "subs": 335, "median_views": 420, "url": "https://www.youtube.com/channel/UCVppnYxQtoO8YkJrJQJ1vPQ"},
                ],
                "supporting_videos": [
                    {"title": "We Sailed Titanic 1,000 Times. Only 12 Sank.", "views": 84210, "url": "https://www.youtube.com/watch?v=OaKgVOzJ1bY"},
                    {"title": "How Close Can Circles Get to Math Symbols?", "views": 201781, "url": "https://www.youtube.com/watch?v=ruBSEIQm_lM"},
                    {"title": "Verity's Most Satisfying Physics Simulations", "views": 180844, "url": "https://www.youtube.com/watch?v=663TEoNnO-Q"},
                ],
                "production_strategy": "Write Three.js / Python / Blender physics runners outputting deterministic scenarios, wrap in Remotion live probability/counter HUDs, and ALWAYS narrate at 160-170 WPM (Toggle Lab style, NOT silent PADLOX loops) to guarantee 100% YPP Inauthentic-Content safety.",
                "new_creator_accessibility": "Fastest per-video turnaround (7.25 hrs) and $0-$3 cost; high Before->After split thumbnail CTR potential.",
                "failure_modes": ["Silent/un-narrated loops getting rejected for Inauthentic Content", "Repeating identical ball-bounce templates instead of varied real-world simulations"],
            },
        },
        "single_vs_multi_channel_verdict": {
            "verdict": "START WITH ONE CHANNEL ONLY (Single-Channel Focus for Months 1-3)",
            "reasoning": "With 3-4 hours/day (21-28 hours/week), running 2+ channels from zero divides asset-library compounding, delays YPP watch-hour accumulation across two separate 4,000-hour counters, and doubles thumbnail/title iteration overhead before product-market fit is proven. Only consider spinning up a second channel (e.g., an automated Three.js Simulation Shorts/LF spin-off or 3D Engineering channel) AFTER Channel #1 clears YPP Tier 2 (1,000 subs + 4,000 watch hrs) and achieves a repeatable <10-hour production pipeline.",
        },
        "controlled_testing_strategy": {
            "test_batch_size": "8 Long-Form Videos + 6 Linked Shorts over Days 1-30",
            "primary_kpis": [
                "Impressions Click-Through Rate (CTR) >= 5.5% in first 48h (target >= 7%)",
                "Average Percentage Viewed (APV) >= 42% on 8-12 min episodes (retention >= 65% at 0:30 mark)",
                "Browse/Suggested impressions share growing past 50% by Video #6",
                "Median views reaching >= 3,000-5,000+ within 14 days on at least 2 of first 8 uploads",
            ],
            "decision_gates": {
                "continue_and_double_down": "At least 2 of first 8 videos exceed 10,000 views OR overall channel CTR >= 6% and 0:30 retention >= 65%.",
                "pivot_packaging_only": "0:30 retention >= 65% and APV >= 45%, but CTR < 4.5% -> keep niche, overhaul thumbnail/title curiosity contrast (shift closer to Mr. Extinct charcoal/red or Elsewhere chronicles minimalist diorama).",
                "pivot_subniche": "After 8 videos (with >= 2 thumbnail tests each), median views < 800 AND 0:30 retention < 50% -> pivot directly into Alternative D (Narrated Three.js/Blender 1,000-Times Simulations) or Prehistoric-focused survival using the exact same Blender/Remotion stack.",
            },
        },
        "thirty_day_launch_plan": {
            "channel_positioning": "High-curiosity, 100% original 3D/stylized simulation & survival science channel answering visceral 'What If / Would It Survive / We Simulated 1,000 Times' questions with crisp telemetry HUDs and fast 165-170 WPM English narration.",
            "content_pillars": [
                "Pillar 1 — Extreme Environment & Prehistoric Survival Gauntlets (Mr. Extinct / Extinction Shift model)",
                "Pillar 2 — Quantitative 'We Simulated X 1,000 Times' 3D Scenarios (Toggle Lab / Mapocalypse model)",
                "Pillar 3 — Everyday-to-Extreme Physics & Engineering Stress Tests (bridge to high-RPM Engineering audience)",
            ],
            "first_video_concepts": [
                {"num": 1, "pillar": "Pillar 1", "title": "Could a Great White Survive Every Prehistoric Ocean?", "format": "Long-Form (10 min)", "visual_hook": "2D/3D scale cutaway + glowing oxygen/food meters + high-contrast monochrome/red thumbnail ('Still King?')"},
                {"num": 2, "pillar": "Pillar 2", "title": "We Simulated the Titanic 1,000 Times With Modern Safety Gear", "format": "Long-Form (9 min)", "visual_hook": "Three.js iceberg impact simulation + live survival counter HUD + Before/After split thumbnail ('12% -> 94%')"},
                {"num": 3, "pillar": "Pillar 1", "title": "30 Days Trapped on the 50th Floor During a Megafauna Outbreak", "format": "Long-Form (10 min)", "visual_hook": "Low-poly capsule protagonist looking out high-rise window + Day/Calorie HUD"},
                {"num": 4, "pillar": "Pillar 3", "title": "What Actually Happens If You Drop an Anchor in the Mariana Trench?", "format": "Long-Form (9 min)", "visual_hook": "Blender 3D ocean depth scale descent + real pressure gauge (PSI) + Remotion telemetry"},
                {"num": 5, "pillar": "Pillar 2", "title": "We Left 10 AI Agents in a 3D Survival City With Zero Rules", "format": "Long-Form (11 min)", "visual_hook": "Elsewhere chronicles-inspired minimalist dark island/city + behavior log cards ('NO ORDERS')"},
                {"num": 6, "pillar": "Pillar 1", "title": "How Long Would You Last in Every Planet's Storm?", "format": "Long-Form (9 min)", "visual_hook": "Low-poly astronaut + wind-speed/temperature HUD gauges"},
                {"num": 7, "pillar": "Pillar 3", "title": "How a Nuclear Submarine Survives 90 Days Underwater (3D Cutaway)", "format": "Long-Form (11 min)", "visual_hook": "Exploded Works-style stylized cutaway testing high-RPM engineering crossover"},
                {"num": 8, "pillar": "Pillar 2", "title": "We Simulated 100 Years of Earth Without Friction in 3D", "format": "Long-Form (9 min)", "visual_hook": "Blender physics chaos + day-by-day Remotion timeline"},
            ],
            "publishing_schedule": [
                {"week": "Week 1 (Days 1-7)", "focus": "Setup & Asset Kit + Launch #1-#2", "deliverables": "Assemble Blender low-poly protagonist/biomes + Remotion HUD components + audio mic chain (Days 1-3); publish Long-Form #1 (Day 5) + Linked Short #1 (Day 6); begin #2."},
                {"week": "Week 2 (Days 8-14)", "focus": "Cadence Lock (#2-#4)", "deliverables": "Publish Long-Form #2 (Day 8) + Linked Short #2 (Day 9); Long-Form #3 (Day 12) + Linked Short #3 (Day 13). Review first 48h CTR & 0:30 retention."},
                {"week": "Week 3 (Days 15-21)", "focus": "Format Crossover Testing (#4-#6)", "deliverables": "Publish Long-Form #4 (Day 15), #5 AI-Agent crossover (Day 18), #6 (Day 21) + 2 Linked Shorts. A/B test 2 thumbnail styles per video via YouTube Test & Compare."},
                {"week": "Week 4 (Days 22-30)", "focus": "Engineering Crossover & Gate Audit (#7-#8)", "deliverables": "Publish Long-Form #7 high-RPM Engineering crossover (Day 25) & #8 (Day 29) + Linked Short. Run Day-30 KPI audit against Decision Gates."},
            ],
            "thumbnail_rules": [
                "Max 2-4 words in bold sans-serif OR zero text if visual scale contrast speaks instantly.",
                "Pick 1 of 2 proven archetypes: (A) Dark/Minimalist Diorama with glowing focal subject ('NO ORDERS'), or (B) High-Contrast Predator/Scale Split with 1 bright red/yellow focal cue ('Still King?').",
                "Test legibility at 168x94px (mobile feed size) before exporting.",
            ],
            "title_rules": [
                "Stay under 58 characters where possible to prevent mobile truncation.",
                "Lead with concrete stake or simulation number: 'Would X Survive...', 'We Simulated X 1,000 Times', '30 Days Trapped...'.",
                "Never repeat the exact words printed inside the thumbnail.",
            ],
        },
    }
    # Fix Guitar Assembly placeholder URL if needed by checking channels_enriched
    chans = json.loads((PROCESSED_DIR / "channels_enriched.json").read_text(encoding="utf-8"))
    ga = next((c for c in chans if c["channel_name"] == "Guitar Assembly"), None)
    if ga:
        strategy["executive_verdict"]["C_best_long_term_business"]["supporting_channels"][2]["url"] = ga["channel_url"]

    (PROCESSED_DIR / "strategy.json").write_text(json.dumps(strategy, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Successfully built monetization_models.json, production_models.json, and strategy.json!")


if __name__ == "__main__":
    main()
