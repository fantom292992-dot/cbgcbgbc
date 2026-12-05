import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "research" / "processed-data"
VA_DIR = ROOT / "research" / "video-analysis"

# Explicit channel classification audit registry for all misclassified, off-topic,
# meta-tutorial, or non-English/regional channels among the 195 sampled channels.
# Schema: channel_id -> (audit_status, audited_niche_or_None, reason, crossover_niche_or_None)
AUDIT_OVERRIDES = {
    # 3d-engineering-explainers
    "UCRj1ZF-nLuCK5NFFo2Qkzyg": (
        "excluded_meta_tutorial",
        None,
        "Mr omi: publishes 'How to Make Viral 3D Shorts Using Claude' meta-AI tutorials, not engineering explainers.",
        None,
    ),
    "UCuS6GOJnWqeVn5IsQUV2k-Q": (
        "excluded_non_english",
        None,
        "2Hmed Ai: Arabic AI/Reels automation tutorials.",
        None,
    ),
    "UCnxPs0UiuyGH65MF8H6c_1Q": (
        "excluded_meta_tutorial",
        None,
        "DemNikoArt: Blender rigging tutorials for 3D artists rather than consumer engineering explainers.",
        None,
    ),

    # ai-agent-experiments
    "UC0BTXeNhzi6YQVkZHHpFGug": (
        "excluded_off_topic",
        None,
        "Dastaan-e-Fitrat-gh: Quran recitation Shorts misindexed via hashtags.",
        None,
    ),
    "UCfc746-l-3y9XJoJYwQgmRA": (
        "reclassified",
        "gaming-essays-challenges",
        "Sid: DayZ gaming challenge channel (only 1 AI civilization experiment upload).",
        "ai-agent-experiments",
    ),
    "UCuuDxY7MzhRDCoZlDrfrCdg": (
        "excluded_off_topic",
        None,
        "technology: mixed Indian gadget/viral invention Shorts.",
        None,
    ),
    "UCIVG0yOJRKtX2zcaBNyuPIg": (
        "excluded_off_topic",
        None,
        "EL CAMALEKO: viral ranking/comedy Shorts ('drain cleaning', 'drink disasters').",
        None,
    ),
    "UCa3grQRcoSgzOw5ECqgtzHA": (
        "excluded_non_english",
        None,
        "motuworldai143: Telugu horror/movie Shorts.",
        None,
    ),
    "UC9EFZ43hpFY-JrDALMZ3Mzw": (
        "excluded_off_topic",
        None,
        "RobinSainiPhotography: Hinglish camera/photography gear reviews.",
        None,
    ),
    "UCqPjPLVF29ngm4V3F780aTQ": (
        "excluded_off_topic",
        None,
        "EverettEngineers: hobbyist airplane build vlog.",
        None,
    ),
    "UC5GIRibQi5pWN5xUYmwEqyw": (
        "excluded_off_topic",
        None,
        "The Squats: golf simulator hobby vlog.",
        None,
    ),

    # ai-tech-workflows
    "UCom_iJZwfrGpRi2yBCTIyDQ": (
        "excluded_off_topic",
        None,
        "Maren: relationship/storytime entertainment Shorts.",
        None,
    ),
    "UCGzRTC8EKtwMFAeWlJSSJYw": (
        "excluded_non_english",
        None,
        "SNS Studio - Reaksi Bule: Indonesian reaction videos.",
        None,
    ),
    "UCzfBpdMdcuc6vyIvnprz3KQ": (
        "excluded_non_english",
        None,
        "IA Boss: French AI video generator tutorials.",
        None,
    ),

    # animated-storytelling
    "UCBS9DzV27pCPTh43kPRUAPw": (
        "reclassified",
        "science-physics-simulations",
        "Velvet Ji: satisfying 3D ball/tube physics simulations, not narrative storytelling.",
        None,
    ),
    "UCcWBFFGSpN2X_-GG_Xczybw": (
        "reclassified",
        "science-physics-simulations",
        "Codis 3DCG: silent soft-body 3D physics ASMR simulations.",
        None,
    ),
    "UCG6B1-97Tk69n0NakaMxGCQ": (
        "reclassified",
        "science-physics-simulations",
        "SimOrbit 3D: satisfying domino/iPhone 3D physics Shorts.",
        None,
    ),
    "UC8z0-bTL2lC3ZpdgcFOa8VA": (
        "excluded_off_topic",
        None,
        "RedKey24: Batman/Minions superhero parody Shorts (high third-party IP risk).",
        None,
    ),
    "UCFM1cy1pkCbdp1hAZMb-HvA": (
        "excluded_meta_tutorial",
        None,
        "Mark Ai Guy: 'How to Make Viral Stickman/AI Shorts' meta-tutorial channel.",
        None,
    ),
    "UCKOTiVw2u_e5LK40-YBTVlQ": (
        "excluded_meta_tutorial",
        None,
        "Jacksons AI: 'How I Made Viral AI Animation' meta-tutorial channel.",
        None,
    ),
    "UCnGPmAcR-LCVm_TPxQ633Xw": (
        "excluded_meta_tutorial",
        None,
        "Grow With Kaz: 'Hidden YouTube Niches / AI Animation' meta-tutorial channel.",
        None,
    ),
    "UCTBXYgMUEN-EPl9f5TzOwVA": (
        "excluded_meta_tutorial",
        None,
        "The AI Blueprint: 'Stickman AI Animation' meta-tutorial channel.",
        None,
    ),
    "UC2StTATqw1y7XlNpRilwk2A": (
        "excluded_meta_tutorial",
        None,
        "AI Playbook: 'Full AI Movie / Viral Map' meta-tutorial channel.",
        None,
    ),
    "UCUz7aTn50NtuQ2t_W1Sa4cg": (
        "excluded_meta_tutorial",
        None,
        "Flashloop Twins: 'How to Make Viral Roblox/Stickman Shorts' meta-tutorial channel.",
        None,
    ),

    # architecture-megaprojects
    "UCyDB0W-HpzihVVzeL8NW5lw": (
        "excluded_non_english",
        None,
        "Facts Vaynthan: Tamil movie reviews/trolls + unrelated viral Shorts.",
        None,
    ),
    "UCwOTDnq1HDUYT1ojNqd8LKA": (
        "excluded_off_topic",
        None,
        "Engineering Gadgets: miscellaneous industrial/soldering clips.",
        None,
    ),
    "UCpVOEwj-nelpsObnvuxFxUA": (
        "excluded_non_english",
        None,
        "BrainForgeX: mixed Hinglish general facts Shorts.",
        None,
    ),
    "UCo-VmRRBKe4ahZ-yRYq4_og": (
        "excluded_off_topic",
        None,
        "Sanjeev Deshmukh: personal Indian travel vlog + occasional bridge clips.",
        None,
    ),

    # business-finance-breakdowns
    "UCgRTWM9SfFc9PXOIin69opA": (
        "excluded_off_topic",
        None,
        "cap bro: random Shorts (GTA 6, evolution, blind taste).",
        None,
    ),

    # cybersecurity-forensics
    "UCirWm4cDvIAElSMt45twl9w": (
        "excluded_off_topic",
        None,
        "Realidad Extrema: general trivia/animal/chess Shorts.",
        None,
    ),
    "UCZJGBd54gw9rpizM5wrYPtA": (
        "excluded_off_topic",
        None,
        "DIPALI SHORTS: funny kids/comedy Shorts.",
        None,
    ),
    "UCigEC0n2W9JEZtaHiktb_7Q": (
        "excluded_off_topic",
        None,
        "Aditya invents: DIY ESP32/Arduino hardware robotics.",
        None,
    ),
    "UCwP0VxmVBPPWO9GiMJKn3Vg": (
        "reclassified",
        "ai-tech-workflows",
        "Techie Sapien: AI video/ad creation tutorials.",
        None,
    ),
    "UCjdg19ErUbVZt2VBf32D7oQ": (
        "excluded_off_topic",
        None,
        "K ON THE WAY: Hindi/English guitar & music lessons.",
        None,
    ),
    "UCyTSoVl2JePBlC9Xtm8rOww": (
        "excluded_off_topic",
        None,
        "Nightmares Narrative: mixed diving horror & finance clickbait.",
        None,
    ),
    "UCxdV6KzyKQupg3hyZ01zoYg": (
        "reclassified",
        "ai-tech-workflows",
        "Alex Verse: AI/LLM tool news & video generator guides.",
        None,
    ),

    # disasters-mysteries-3d
    "UCW6G5khmAfuC0AcxCuLxOLw": (
        "excluded_off_topic",
        None,
        "iLumesh Shorts: unrelated viral entertainment/prank/puzzle Shorts ('ants puzzle', 'bull ride') misindexed under plane/disaster hashtags.",
        None,
    ),
    "UCnQhF8panCXJ2IvQ6kdzf3A": (
        "excluded_off_topic",
        None,
        "PromptPlay: random baseball/pizza/Spanish POV Shorts.",
        None,
    ),
    "UCzdosPbC3VaIhiHzgqO1_aA": (
        "excluded_off_topic",
        None,
        "RankEzile: screaming chicken & GTA funny ranking Shorts.",
        None,
    ),

    # evergreen-news-explainers
    "UC7R2EodlMSankJiV4gbtvng": (
        "reclassified",
        "pop-culture-media-essays",
        "Reel Wealth: Hollywood/Rockstar/Marvel casting & entertainment business essays.",
        None,
    ),
    "UCFUF4YvXwJ6cg8cwDdM33cA": (
        "excluded_off_topic",
        None,
        "THE PATRIOTS PULSE: partisan US daily political rage-bait news, not evergreen explainers.",
        None,
    ),
    "UCfIa0oc8aJy0mCKDa08Er7Q": (
        "reclassified",
        "visual-facts-scale-shorts",
        "Galaxifact: general fun-fact & curious-phenomena Shorts.",
        None,
    ),
    "UCdWR7mvOT8lIXE2Pn1lnz4w": (
        "excluded_off_topic",
        None,
        "Guitar Assembly: electric guitar & amp gear reviews.",
        None,
    ),
    "UC3_L5fbTB_NglqW0Wnf0d-A": (
        "excluded_off_topic",
        None,
        "Buildtech: random street/aquarium/fruit-packing clips.",
        None,
    ),

    # extreme-survival-scenarios
    "UCjHYc8tbzXrHrfXHms5UaUQ": (
        "excluded_off_topic",
        None,
        "Theory Guy: Marvel Spider-Man vs X-Men fan animations.",
        None,
    ),
    "UCsC-DXYxFaPVcxB96FEMWfA": (
        "excluded_off_topic",
        None,
        "James Nerdus: Naruto anime fight fan animations.",
        None,
    ),
    "UCRTLuEB38epqlEG3iV0_Ypg": (
        "reclassified",
        "gaming-essays-challenges",
        "Beamng gamer: BeamNG.drive video game crash tests.",
        None,
    ),
    "UCDwYp-luksB0OX9XxwwwJGA": (
        "excluded_off_topic",
        None,
        "BKB: mixed Indian history/trivia ('Diwali accidents', 'Most Gold').",
        None,
    ),
    "UCKJxd4PwFOvJVUi49KaoYLw": (
        "reclassified",
        "ai-agent-experiments",
        "backitdev: gamedev & AI evolution coding channel.",
        None,
    ),
    "UCVppnYxQtoO8YkJrJQJ1vPQ": (
        "reclassified",
        "monte-carlo-simulations",
        "Toggle Lab: 'We Simulated/Replayed [Disaster] 1,000 Times' Monte Carlo disaster simulations.",
        "extreme-survival-scenarios",
    ),
    "UCn2abhriupGV_xLn-TVwfGA": (
        "reclassified",
        "prehistoric-paleo-3d",
        "Era Swap: 100% prehistoric animals/dinosaurs survival scenarios (crossover with extreme-survival).",
        "extreme-survival-scenarios",
    ),
    "UC2MaaIjaRPRzTo1U8YzIqeQ": (
        "reclassified",
        "prehistoric-paleo-3d",
        "Mr. Extinct: 100% prehistoric ocean/era animal survival scenarios (crossover with extreme-survival).",
        "extreme-survival-scenarios",
    ),

    # gaming-essays-challenges
    "UCl-yVHlUua7vhteiWb4WNMw": (
        "excluded_non_english",
        None,
        "Veera FT: Telugu viral Shorts.",
        None,
    ),
    "UCDWPYau-dqr-r4am8zf2GnA": (
        "excluded_off_topic",
        None,
        "RITIK EDIT 001: Zootopia 2 / Pixar movie clip edits.",
        None,
    ),
    "UCaDsPmFKt6ZFsS50Blu7P0A": (
        "excluded_off_topic",
        None,
        "Liam Chase: general internet/celebrity news Shorts.",
        None,
    ),
    "UCmPZCL41uTY9EK5YV86kmsg": (
        "reclassified",
        "pop-culture-media-essays",
        "Shocking Costs TV: primarily anime & media industry essays.",
        None,
    ),

    # geography-geopolitics-maps
    "UCNSnwB8IPAq_KTJlaXQNcgg": (
        "excluded_off_topic",
        None,
        "Real Fact: general how-it's-made/gadget Shorts ('tennis rackets', 'pen tip').",
        None,
    ),
    "UCG0qG86ujxu0DwMu0q_5vVQ": (
        "excluded_off_topic",
        None,
        "CamelClips: random meme/reaction Shorts.",
        None,
    ),
    "UCacdujoq1h8aoxhTvIu35Gw": (
        "excluded_non_english",
        None,
        "GLOBE MAPPER: Arabic gaming/mapping videos.",
        None,
    ),
    "UCQFT0pu0jM5NiHj8PptXeEg": (
        "excluded_meta_tutorial",
        None,
        "MonetizeMind by Sam: 'Viral YouTube Niches / Map Animations with Claude' meta-tutorials.",
        None,
    ),
    "UCI9zelWKHkCO3ylYa6GXX5Q": (
        "excluded_non_english",
        None,
        "MapFactXplore: India-regional geopolitics Shorts focused heavily on domestic Indian bills & defense.",
        None,
    ),

    # history-visual-docs
    "UCxa91OuQur7g5ifSahd9y8Q": (
        "reclassified",
        "pop-culture-media-essays",
        "Cat Toon: cartoon/kids-TV lore essays (Henry Danger, Zak Storm, Skylanders).",
        None,
    ),
    "UCPlXZBTHNVnJBb0kZXkazjw": (
        "excluded_off_topic",
        None,
        "mysterious sathish: Indian temple sculpture & religious Shorts.",
        None,
    ),
    "UCpYg-pmPgYl3TnW72UhsUTw": (
        "excluded_off_topic",
        None,
        "Mr.Rushank Nedar: Indian comedy skits & optical illusion Shorts.",
        None,
    ),
    "UCPQQ03iYl1gEXPt3AKYlSWA": (
        "reclassified",
        "visual-facts-scale-shorts",
        "post_explain: mixed curiosity/police/WW2 trivia Shorts.",
        None,
    ),
    "UCAJurFpws8jtYVV3aX21Tgg": (
        "reclassified",
        "disasters-mysteries-3d",
        "Blackout Docs: industrial crane/corporate disaster documentaries.",
        None,
    ),
    "UCF4_lP9bLTis35riqZ0_kiw": (
        "excluded_meta_tutorial",
        None,
        "Money Mastery Hub: 'Claude YouTube Automation Full Course' meta-tutorials.",
        None,
    ),

    # internet-culture-docs
    "UChknqVAtuKQ7h66b47zj--w": (
        "excluded_off_topic",
        None,
        "Prime Vision: K-pop & Hollywood celebrity gossip Shorts.",
        None,
    ),
    "UCd5pUVobvQqtVv6Jch5MuGA": (
        "excluded_off_topic",
        None,
        "Compounders Logic: mixed music/rock/business trivia Shorts.",
        None,
    ),
    "UCGcVuScYBs4oP0MTU6oLWSQ": (
        "excluded_off_topic",
        None,
        "Ballen Of File: 2-hour true crime & paranormal horror compilations.",
        None,
    ),

    # medical-3d-anatomy
    "UCuyTqd701wPfaLRJY2C_4_A": (
        "excluded_meta_tutorial",
        None,
        "RandomAI: Claude AI repos & AI ad tutorials.",
        None,
    ),
    "UCZurq3QNSMfvhymVNTumhRA": (
        "reclassified",
        "disasters-mysteries-3d",
        "CauseFrame: aviation crash/black-box documentaries.",
        None,
    ),
    "UCjRJ656s4Nw3DH4I4xYR0ug": (
        "excluded_off_topic",
        None,
        "Pradeep Kumar: random farm tractor/carnival Shorts (only 1 digestion Short).",
        None,
    ),
    "UCBZbvTW6c9EMpyH38THH4zw": (
        "reclassified",
        "military-aerospace-3d",
        "Verafold: warship torpedoes, WWII tanks, nuclear submarines, plane crashes.",
        None,
    ),

    # military-aerospace-3d
    "UCuyPcZnXesHYXCzbCzWfsJA": (
        "excluded_off_topic",
        None,
        "Rigel Xplore: general building/oil/recycling Shorts.",
        None,
    ),
    "UC89CwbBQti9KLtEUYZvnV1w": (
        "excluded_off_topic",
        None,
        "Tudii's: viral baby laughing & prank Shorts.",
        None,
    ),
    "UCzjx31SDNrEKA1UZt1A76eg": (
        "excluded_off_topic",
        None,
        "CompareZone: War Thunder / combat simulator gameplay showcase, not 3D engineering/military explainers.",
        None,
    ),
    "UCGnHUdVgajKrLoJdo9wS3Ew": (
        "excluded_off_topic",
        None,
        "War Born: military sigma/aura comparison meme Shorts.",
        None,
    ),

    # monte-carlo-simulations
    "UCXiV8iTVdHHFaE-yt0izEAw": (
        "excluded_off_topic",
        None,
        "Satisfy Codes: mixed Guess-The-Sound/meme & ball physics Shorts.",
        None,
    ),

    # pop-culture-media-essays
    "UC9154E-hfzPnEUw2dUCglww": (
        "excluded_off_topic",
        None,
        "Just Scoopz: movie stunt & behind-the-scenes clip-repost Shorts (not original commentary essays).",
        None,
    ),

    # prehistoric-paleo-3d
    "UCjFTPUCLQucNHkHSTuGxraw": (
        "reclassified",
        "visual-facts-scale-shorts",
        "The Why Side: general science/engineering trivia Shorts (moth, Magic Kingdom, live wire).",
        None,
    ),

    # psychology-behavior-essays
    "UCY7m09jhAadtqXJoaCaQ48w": (
        "excluded_off_topic",
        None,
        "Nyxie: viral human-interest storytime Shorts ('married herself', 'saved 8 dogs').",
        None,
    ),
    "UCYOj9Efw8CgRWnvw1HBNNwg": (
        "reclassified",
        "pop-culture-media-essays",
        "Filmalysis: film philosophy & movie analysis essays.",
        None,
    ),
    "UC7R-Sb56swBcy9QqG0tFiLA": (
        "excluded_off_topic",
        None,
        "DK Biosolutions: biology lab microscopy & kids craft Shorts.",
        None,
    ),

    # science-physics-simulations
    "UC3DlFWp8W9_ayLy02cwGNtg": (
        "excluded_off_topic",
        None,
        "Can inside: funny kids/prank Shorts ('tricked the police').",
        None,
    ),
    "UCP0_uNq8aBcHVcd0PYDCOWA": (
        "excluded_off_topic",
        None,
        "lpowuyaeswaewaapo sl: spam #youtubeshorts #funny Shorts ('8624 5').",
        None,
    ),

    # visual-facts-scale-shorts
    "UCU-6wSRr0ggKXKlJrccGWbw": (
        "excluded_non_english",
        None,
        "Chica con Gafas: bilingual Spanish/English Roblox/Digital Circus Shorts.",
        None,
    ),

    # visual-math-cs-education
    "UCttOM-F6u45rRMM8WkAExFQ": (
        "reclassified",
        "science-physics-simulations",
        "Blue Saturn: space/astronomy & NASA science Shorts.",
        None,
    ),
    "UClS4pMTotvC6eCCD8iiV0tQ": (
        "reclassified",
        "3d-engineering-explainers",
        "Deep Teardown: 3D hardware teardowns (NVIDIA GPU, Microchip, Bank Computer).",
        None,
    ),
    "UC6KQNMfZWRJz8yeugpjrDKw": (
        "excluded_non_english",
        None,
        "Desire Academy: Tamil/Indian CBSE board exam prep.",
        None,
    ),
}

SILENT_OR_MINIMAL_VO_CHANNELS = {
    "PADLOX",
    "Codis 3DCG",
    "SimOrbit 3D",
    "Velvet Ji",
    "BlendRealm 3D",
    "Foxsplash 3D",
    "SimRush3D",
    "Mesh & Motion",
    "Red Simula",
    "City Clash Sims",
    "Satisfy Dynamics",
    "MORPHIK 3D",
    "Quantum Slice",
    "SizeRush",
    "PRTK.",
}


def classify_tier(subs):
    if subs is None:
        return "unknown_subs"
    if subs < 1000:
        return "nano_<1k"
    if subs <= 10000:
        return "emerging_1k_10k"
    if subs <= 50000:
        return "small_10k_50k"
    if subs <= 250000:
        return "mid_50k_250k"
    return "established_250k_plus"


def recompute_repeatability(c):
    rvs = c.get("recent_videos") or []
    views_list = [r.get("view_count") for r in rvs if r.get("view_count") is not None]
    subs = c.get("subscriber_count")
    med = round(statistics.median(views_list), 1) if views_list else c.get("median_views")
    mean = round(statistics.mean(views_list), 1) if views_list else c.get("mean_views")
    mx = max(views_list) if views_list else c.get("max_views")
    mn = min(views_list) if views_list else c.get("min_views")

    outlier_2x_med = sum(1 for vw in views_list if med and med > 0 and vw >= 2.0 * med and vw >= 10000)
    outlier_2x_subs = sum(1 for vw in views_list if subs and subs > 0 and vw >= 2.0 * subs)
    strong_20k = sum(1 for vw in views_list if vw >= 20000)
    strong_100k = sum(1 for vw in views_list if vw >= 100000)

    if len(views_list) < 3:
        rep = "insufficient_data"
    elif strong_20k >= 3 and ((med and med >= 15000) or (med and med >= 5000 and outlier_2x_subs >= 3)):
        rep = "repeatable_model"
    elif strong_20k >= 2 or (med and med >= 5000 and outlier_2x_med >= 1):
        rep = "moderate_consistency"
    elif mx and mx >= 30000 and (med is not None and med < 5000) and strong_20k <= 1:
        rep = "isolated_viral"
    else:
        rep = "low_traction"

    c["median_views"] = med
    c["mean_views"] = mean
    c["max_views"] = mx
    c["min_views"] = mn
    c["outlier_hits_2x_median"] = outlier_2x_med
    c["outlier_hits_2x_subs"] = outlier_2x_subs
    c["strong_hits_20k"] = strong_20k
    c["strong_hits_100k"] = strong_100k
    c["repeatability_status"] = rep


def infer_format_and_narration(c, analyses_by_cid):
    v_cnt = c.get("videos_tab_count") or 0
    s_cnt = c.get("shorts_tab_count") or 0
    if v_cnt > 0 and s_cnt == 0:
        dom = "long_form"
    elif s_cnt > 0 and v_cnt == 0:
        dom = "shorts"
    elif s_cnt >= 10 and v_cnt <= 5:
        dom = "shorts"
    elif v_cnt >= 5 and s_cnt >= 5:
        dom = "hybrid"
    else:
        dom = "hybrid" if s_cnt > 0 else "long_form"
    c["dominant_format"] = dom

    name = (c.get("channel_name") or "").strip()
    cid = c["channel_id"]
    if name in SILENT_OR_MINIMAL_VO_CHANNELS:
        c["narration_profile"] = "silent_or_minimal_vo"
        return

    a_list = analyses_by_cid.get(cid, [])
    wpm_vals = [a.get("words_per_minute") for a in a_list if a.get("words_per_minute") is not None]
    if wpm_vals:
        if max(wpm_vals) < 25:
            c["narration_profile"] = "silent_or_minimal_vo"
        else:
            c["narration_profile"] = "narrated_original"
        return

    if dom == "shorts":
        c["narration_profile"] = "shorts_fast_format"
    elif any("no commentary" in (r.get("title") or "").lower() or "satisfying" in (r.get("title") or "").lower() for r in (c.get("recent_videos") or [])[:5]):
        c["narration_profile"] = "silent_or_minimal_vo"
    else:
        c["narration_profile"] = "narrated_inferred"


def main():
    chans = json.loads((PROCESSED_DIR / "channels_enriched.json").read_text(encoding="utf-8"))
    vids = json.loads((PROCESSED_DIR / "videos_enriched.json").read_text(encoding="utf-8"))
    patch = json.loads((PROCESSED_DIR / "verified_subs_patch.json").read_text(encoding="utf-8"))
    analyses = json.loads((VA_DIR / "analyses.json").read_text(encoding="utf-8"))

    analyses_by_cid = defaultdict(list)
    for a in analyses:
        if a.get("channel_id"):
            analyses_by_cid[a["channel_id"]].append(a)

    # 1. Audit all 195 channels (preserving every single channel)
    audited_channels = []
    chan_map = {}
    registry = []

    for orig_c in chans:
        c = dict(orig_c)
        cid = c["channel_id"]
        c["original_niche"] = orig_c.get("primary_niche")
        c["old_repeatability_status"] = orig_c.get("repeatability_status")

        # Apply verified English subscriber patch if available
        p = patch.get(cid)
        if p and p.get("verified_subscriber_count") is not None:
            new_subs = p["verified_subscriber_count"]
            if c.get("subscriber_count") != new_subs:
                c["subscriber_count_pre_audit"] = c.get("subscriber_count")
                c["subscriber_count"] = new_subs
                c["channel_tier"] = classify_tier(new_subs)
                if c.get("best_discovered_views") is not None and new_subs > 0:
                    c["best_views_to_subs"] = round(c["best_discovered_views"] / new_subs, 3)

        recompute_repeatability(c)
        infer_format_and_narration(c, analyses_by_cid)

        if cid in AUDIT_OVERRIDES:
            st, new_niche, reason, crossover = AUDIT_OVERRIDES[cid]
            c["audit_status"] = st
            c["audited_niche"] = new_niche
            c["audit_reason"] = reason
            c["crossover_niche"] = crossover
            c["audit_valid"] = st in ("verified_valid", "reclassified")
            if new_niche:
                c["primary_niche"] = new_niche
        else:
            c["audit_status"] = "verified_valid"
            c["audited_niche"] = c["original_niche"]
            c["audit_reason"] = "Recent uploads verified consistent with assigned niche."
            c["crossover_niche"] = None
            c["audit_valid"] = True

        audited_channels.append(c)
        chan_map[cid] = c
        registry.append({
            "channel_id": cid,
            "channel_name": c["channel_name"],
            "original_niche": c["original_niche"],
            "audited_niche": c["audited_niche"],
            "audit_status": c["audit_status"],
            "audit_valid": c["audit_valid"],
            "subscriber_count": c.get("subscriber_count"),
            "old_repeatability": c["old_repeatability_status"],
            "new_repeatability": c["repeatability_status"],
            "dominant_format": c["dominant_format"],
            "narration_profile": c["narration_profile"],
            "audit_reason": c["audit_reason"],
        })

    # Verify iLumesh Shorts explicitly
    ilumesh = next(c for c in audited_channels if c["channel_name"] == "iLumesh Shorts")
    assert ilumesh["audit_status"] == "excluded_off_topic" and not ilumesh["audit_valid"]

    # 2. Deduplicate 760 -> 741 unique videos strictly by video_id
    by_vid = defaultdict(list)
    for orig_v in vids:
        by_vid[orig_v["video_id"]].append(orig_v)

    unique_videos = []
    for vid, rows in by_vid.items():
        matched_niches = sorted({r["niche_slug"] for r in rows})
        cid = rows[0].get("channel_id")
        ch = chan_map.get(cid)

        if ch and ch["audit_valid"] and ch["audited_niche"]:
            preferred = next((r for r in rows if r["niche_slug"] == ch["audited_niche"]), rows[0])
            v = dict(preferred)
            v["niche_slug"] = ch["audited_niche"]
            v["audit_status"] = ch["audit_status"]
            v["audit_valid"] = True
        elif ch and not ch["audit_valid"]:
            best_row = max(rows, key=lambda r: (r.get("view_count") or 0))
            v = dict(best_row)
            v["audit_status"] = ch["audit_status"]
            v["audit_valid"] = False
        else:
            best_row = max(rows, key=lambda r: (r.get("view_count") or 0))
            v = dict(best_row)
            is_en = bool(v.get("is_english_tier1", 1))
            v["audit_status"] = "verified_valid_unsampled_ch" if is_en else "excluded_non_english"
            v["audit_valid"] = is_en

        # Apply verified English subscriber patch to every video row
        p = patch.get(cid)
        if p and p.get("verified_subscriber_count") is not None:
            new_subs = p["verified_subscriber_count"]
            if v.get("subscriber_count") != new_subs:
                v["subscriber_count_pre_audit"] = v.get("subscriber_count")
                v["subscriber_count"] = new_subs
                if v.get("view_count") is not None and new_subs > 0:
                    v["views_to_subs_ratio"] = round(v["view_count"] / new_subs, 3)

        # Back-propagate updated channel median / outlier / repeatability
        if ch and ch.get("median_views") and ch["median_views"] > 0 and v.get("view_count") is not None:
            v["channel_median_views"] = ch["median_views"]
            v["channel_outlier_multiplier"] = round(v["view_count"] / ch["median_views"], 2)
            v["channel_repeatability"] = ch["repeatability_status"]
        else:
            v["channel_repeatability"] = ch["repeatability_status"] if ch else None

        v["matched_niches"] = matched_niches
        v["duplicate_rows_collapsed"] = len(rows)

        age = v.get("age_days")
        if age is not None and age <= 30.0:
            v["window_bucket"] = "within_30d"
        elif age is not None and age <= 90.0:
            v["window_bucket"] = "within_31_90d"
        else:
            v["window_bucket"] = "outside_90d_stale"

        unique_videos.append(v)

    unique_videos.sort(key=lambda x: -(x.get("view_count") or 0))

    # Build transparent audit summary stats
    ch_status_counts = Counter(c["audit_status"] for c in audited_channels)
    vid_status_counts = Counter(v["audit_status"] for v in unique_videos)
    win_counts = Counter(v["window_bucket"] for v in unique_videos)
    valid_win_counts = Counter(v["window_bucket"] for v in unique_videos if v["audit_valid"] and v.get("is_english_tier1", 1))

    audit_summary = {
        "audit_date": "2026-12-05",
        "channels": {
            "total_sampled": len(audited_channels),
            "valid_retained": sum(1 for c in audited_channels if c["audit_valid"]),
            "verified_in_original_niche": ch_status_counts["verified_valid"],
            "reclassified_to_true_niche": ch_status_counts["reclassified"],
            "excluded_total": sum(1 for c in audited_channels if not c["audit_valid"]),
            "excluded_off_topic": ch_status_counts["excluded_off_topic"],
            "excluded_meta_tutorial": ch_status_counts["excluded_meta_tutorial"],
            "excluded_non_english": ch_status_counts["excluded_non_english"],
            "repeatable_valid_total": sum(1 for c in audited_channels if c["audit_valid"] and c["repeatability_status"] == "repeatable_model"),
            "repeatable_valid_le_50k": sum(
                1 for c in audited_channels
                if c["audit_valid"] and c["repeatability_status"] == "repeatable_model"
                and c["channel_tier"] in ("nano_<1k", "emerging_1k_10k", "small_10k_50k")
            ),
            "repeatable_valid_lt_10k": sum(
                1 for c in audited_channels
                if c["audit_valid"] and c["repeatability_status"] == "repeatable_model"
                and c["channel_tier"] in ("nano_<1k", "emerging_1k_10k")
            ),
            "repeatability_downgrades": sum(
                1 for c in audited_channels
                if c["old_repeatability_status"] != c["repeatability_status"]
            ),
        },
        "videos": {
            "raw_rows": len(vids),
            "unique_videos": len(unique_videos),
            "duplicate_rows_collapsed": len(vids) - len(unique_videos),
            "english_tier1_unique": sum(1 for v in unique_videos if v.get("is_english_tier1", 1)),
            "audit_valid_english_unique": sum(1 for v in unique_videos if v["audit_valid"] and v.get("is_english_tier1", 1)),
            "excluded_unique": sum(1 for v in unique_videos if not v["audit_valid"]),
            "status_breakdown": dict(vid_status_counts),
            "window_breakdown_all_unique": dict(win_counts),
            "window_breakdown_valid_en": dict(valid_win_counts),
            "stale_over_90d_excluded_from_window_stats": valid_win_counts.get("outside_90d_stale", 0) + sum(1 for v in unique_videos if not v["audit_valid"] and v["window_bucket"] == "outside_90d_stale"),
            "zero_view_videos": sum(1 for v in unique_videos if v.get("view_count") == 0),
            "missing_likes": sum(1 for v in unique_videos if v.get("like_count") is None),
            "missing_comments": sum(1 for v in unique_videos if v.get("comment_count") is None),
            "missing_subscribers": sum(1 for v in unique_videos if v.get("subscriber_count") is None),
            "vidiq_vph_populated": sum(1 for v in unique_videos if v.get("vph") is not None),
            "vidiq_outlier_populated": sum(1 for v in unique_videos if v.get("vidiq_outlier_score") is not None),
        },
        "vidiq_coverage": {
            "audited_niches": 13,
            "unaudited_niches": 10,
            "total_niches": 23,
            "watch_page_audits": 18,
            "vph_coverage_pct_unique": round(sum(1 for v in unique_videos if v.get("vph") is not None) / len(unique_videos) * 100, 1),
        },
        "deep_analyses": {
            "total": len(analyses),
            "with_transcript": sum(1 for a in analyses if a.get("transcript_status") == "available"),
            "metadata_visual_only": sum(1 for a in analyses if a.get("transcript_status") != "available"),
            "flagship_storyboards": sum(1 for a in analyses if a.get("is_flagship")),
        },
        "subscriber_verification": {
            "channels_checked_en_us": len(patch),
            "channels_verified_en_us": sum(1 for p in patch.values() if p.get("verified_subscriber_count") is not None),
            "major_ua_locale_fixes": [
                {
                    "channel_name": p["channel_name"],
                    "channel_id": p["channel_id"],
                    "old_subs": p["old_subscriber_count"],
                    "verified_subs": p["verified_subscriber_count"],
                }
                for p in patch.values()
                if p.get("major_ua_locale_bug") or (p.get("old_subscriber_count") is None and p.get("verified_subscriber_count") is not None)
            ],
        },
    }

    (PROCESSED_DIR / "channels_audited.json").write_text(json.dumps(audited_channels, indent=2, ensure_ascii=False), encoding="utf-8")
    (PROCESSED_DIR / "videos_audited.json").write_text(json.dumps(unique_videos, indent=2, ensure_ascii=False), encoding="utf-8")
    (PROCESSED_DIR / "channel_audit_registry.json").write_text(json.dumps(registry, indent=2, ensure_ascii=False), encoding="utf-8")
    (PROCESSED_DIR / "audit_summary.json").write_text(json.dumps(audit_summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print("=== AUDIT DATASET COMPLETE ===")
    print(json.dumps(audit_summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
