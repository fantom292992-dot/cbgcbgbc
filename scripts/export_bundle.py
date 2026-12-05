import html
import json
import sqlite3
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "database" / "youtube_intel.db"
REPORTS_DIR = ROOT / "research" / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def esc(val):
    if val is None:
        return "Unavailable"
    return html.escape(str(val))


def fmt_num(val):
    if val is None:
        return "Unavailable"
    try:
        return f"{int(round(float(val))):,}"
    except Exception:
        return esc(val)


def main():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    meta = {r["key"]: r["value"] for r in cur.execute("SELECT key, value FROM meta_info").fetchall()}
    niches = [json.loads(r["data_json"]) for r in cur.execute("SELECT data_json FROM niches ORDER BY rank_overall ASC").fetchall()]
    channels = [json.loads(r["data_json"]) for r in cur.execute("SELECT data_json FROM channels ORDER BY (median_views IS NULL) ASC, median_views DESC").fetchall()]
    videos = [dict(r) for r in cur.execute("SELECT * FROM videos ORDER BY is_english_tier1 DESC, view_count DESC").fetchall()]
    analyses = [json.loads(r["data_json"]) for r in cur.execute("SELECT data_json FROM deep_analyses ORDER BY is_flagship DESC, view_count DESC").fetchall()]
    monetization = [json.loads(r["data_json"]) for r in cur.execute("SELECT data_json FROM monetization_models").fetchall()]
    mon_globals = json.loads(cur.execute("SELECT data_json FROM strategy_recommendations WHERE id = 'monetization_globals'").fetchone()["data_json"])
    production = [json.loads(r["data_json"]) for r in cur.execute("SELECT data_json FROM production_models ORDER BY total_hours_per_video ASC").fetchall()]
    strategy = json.loads(cur.execute("SELECT data_json FROM strategy_recommendations WHERE id = 'main_strategy'").fetchone()["data_json"])
    sources = [dict(r) for r in cur.execute("SELECT * FROM sources ORDER BY id ASC").fetchall()]
    conn.close()

    # Save single complete JSON export
    full_json = {
        "meta": meta,
        "niches": niches,
        "channels": channels,
        "videos": videos,
        "deep_analyses": analyses,
        "monetization": {"globals": mon_globals, "niches": monetization},
        "production": production,
        "strategy": strategy,
        "sources": sources,
    }
    json_path = REPORTS_DIR / "youtube_intel_all_2026-12-05.json"
    json_path.write_text(json.dumps(full_json, indent=2, ensure_ascii=False), encoding="utf-8")

    # Build comprehensive single-file HTML (prints cleanly to PDF via Edge headless)
    ev = strategy["executive_verdict"]
    plan = strategy["thirty_day_launch_plan"]
    testing = strategy["controlled_testing_strategy"]
    verdict = strategy["single_vs_multi_channel_verdict"]

    niche_rows_html = "".join(
        f"""<tr>
            <td>#{n['ranks']['overall']} {'<b>★</b>' if n['shortlisted'] else ''}</td>
            <td><b>{esc(n['name'])}</b><br><span class="muted">{esc(n['category'])} · {esc(n['format_focus'])}</span></td>
            <td class="num"><b>{n['weighted_total']:.2f}</b></td>
            <td class="num">#{n['ranks']['fastest_ypp']}</td>
            <td class="num">#{n['ranks']['long_term_revenue']}</td>
            <td class="num">#{n['ranks']['difficulty_balance']}</td>
            <td class="num">{n['scores']['current_demand']:.1f}</td>
            <td class="num">{n['scores']['new_channel_opportunity']:.1f}</td>
            <td class="num">{n['scores']['competition_ease']:.1f}</td>
            <td class="num">{n['scores']['monetization_potential']:.1f}</td>
            <td class="num">{n['scores']['production_feasibility']:.1f}</td>
            <td class="num">{n['scores']['monetization_safety']:.1f}</td>
            <td class="num">{n['metrics']['small_repeatable_channels']}/{n['metrics']['sampled_channels']}</td>
        </tr>"""
        for n in niches
    )

    rec_blocks = [
        ("A. Best Overall Opportunity", ev["A_best_overall"]),
        ("B. Fastest Potential Monetization", ev["B_fastest_monetization"]),
        ("C. Best Long-Term Business", ev["C_best_long_term_business"]),
        ("D. Best Alternative", ev["D_best_alternative"]),
    ]
    rec_html = "".join(
        f"""<div class="card">
            <div class="badge">{esc(label)}</div>
            <h3>{esc(b['title'])}</h3>
            <p>{esc(b['why_it_won'])}</p>
            <p><b>Workflow:</b> {esc(b['production_strategy'])}</p>
            <p><b>Supporting Channels:</b> {", ".join(f"<a href='{esc(c['url'])}'>{esc(c['name'])}</a> ({fmt_num(c['subs'])} subs, {fmt_num(c['median_views'])} med)" for c in b['supporting_channels'])}</p>
            <p><b>Failure Modes:</b> {esc("; ".join(b['failure_modes']))}</p>
        </div>"""
        for label, b in rec_blocks
    )

    concepts_html = "".join(
        f"<tr><td class='num'>{c['num']}</td><td>{esc(c['pillar'].split('—')[0])}</td><td><b>{esc(c['title'])}</b></td><td>{esc(c['format'])}</td><td>{esc(c['visual_hook'])}</td></tr>"
        for c in plan["first_video_concepts"]
    )

    schedule_html = "".join(
        f"<li><b>{esc(w['week'])} ({esc(w['focus'])}):</b> {esc(w['deliverables'])}</li>"
        for w in plan["publishing_schedule"]
    )

    mon_rows_html = "".join(
        f"""<tr>
            <td><b>{esc(m['niche_name'])}</b><br><span class="muted">{esc(m['primary_format'])}</span></td>
            <td class="num">${m['rpm_estimates_usd']['long_form_conservative']:.2f} / ${m['rpm_estimates_usd']['long_form_moderate']:.2f} / ${m['rpm_estimates_usd']['long_form_optimistic']:.2f}</td>
            <td class="num">${m['rpm_estimates_usd']['shorts_moderate']:.2f}</td>
            <td class="num">${fmt_num(m['revenue_scenarios_at_scale']['moderate_monthly_usd'])}</td>
            <td class="num">{m['safety_score']:.1f}/10</td>
            <td class="num">M{m['ypp_scenarios']['optimistic']['tier2_month'] or '>12'} / M{m['ypp_scenarios']['realistic']['tier2_month'] or '>12'} / M{m['ypp_scenarios']['pessimistic']['tier2_month'] or '>12'}</td>
        </tr>"""
        for m in monetization
    )

    prod_rows_html = "".join(
        f"""<tr>
            <td><b>{esc(p['niche_name'])}</b></td>
            <td class="num">{p['stages_hours']['research']}h</td>
            <td class="num">{p['stages_hours']['scripting']}h</td>
            <td class="num">{p['stages_hours']['voice_recording']}h</td>
            <td class="num">{p['stages_hours']['visual_production']}h</td>
            <td class="num">{p['stages_hours']['editing']}h</td>
            <td class="num">{p['stages_hours']['thumbnail'] + p['stages_hours']['qc']}h</td>
            <td class="num"><b>{p['total_hours_per_video']}h</b></td>
            <td class="num">${p['estimated_cost_per_video_usd']:.0f}</td>
            <td>{esc(p['weekly_output_capacity'])}</td>
        </tr>"""
        for p in production
    )

    channel_rows_html = "".join(
        f"""<tr>
            <td><a href="{esc(c['channel_url'])}">{esc(c['channel_name'])}</a></td>
            <td>{esc(c['primary_niche'])}</td>
            <td>{esc(c['channel_tier'])}</td>
            <td class="num">{fmt_num(c.get('subscriber_count'))}</td>
            <td class="num">{fmt_num(c.get('median_views'))}</td>
            <td class="num">{fmt_num(c.get('max_views'))}</td>
            <td class="num">{c.get('strong_hits_20k', 0)}</td>
            <td>{esc(c.get('repeatability_status', '').replace('_', ' '))}</td>
        </tr>"""
        for c in channels
    )

    analyses_html = "".join(
        f"""<div class="analysis-item">
            <div class="analysis-head">
                <b>{esc(a['title'])}</b> — <a href="{esc(a['url'])}">{esc(a['channel_name'])}</a>
                <span class="muted">({esc(a['niche_slug'])} | {esc(a['format'])} | {fmt_num(a.get('view_count'))} views | {fmt_num(a.get('subscriber_count'))} subs | WPM: {esc(a.get('words_per_minute'))} | Inspection: {esc(a.get('inspection_method'))})</span>
            </div>
            <p><b>Thumbnail:</b> {esc(a['thumbnail_analysis']['visual_description'])}</p>
            <p><b>Hook 0–10s:</b> {esc(a['hook_analysis'].get('0_3s', ''))} {esc(a['hook_analysis'].get('3_5s', ''))} {esc(a['hook_analysis'].get('5_10s', ''))}</p>
            <p><b>Visual Production:</b> {esc(a['visual_production']['primary_medium'])} (Cuts: {esc(a['visual_production']['cut_frequency'])})</p>
        </div>"""
        for a in analyses
    )

    video_rows_html = "".join(
        f"""<tr>
            <td><a href="{esc(v['url'])}">{esc(v['title'])}</a></td>
            <td>{esc(v['channel_name'])}</td>
            <td>{esc(v['niche_slug'])}</td>
            <td>{esc(v['format'])}</td>
            <td class="num">{fmt_num(v.get('view_count'))}</td>
            <td class="num">{fmt_num(v.get('views_per_day'))}</td>
            <td class="num">{fmt_num(v.get('subscriber_count'))}</td>
            <td class="num">{esc(v.get('views_to_subs_ratio'))}x</td>
            <td class="num">{esc(v.get('vph_display'))} / {esc(v.get('vidiq_outlier_score'))}</td>
            <td>{esc(v.get('publication_date'))}</td>
        </tr>"""
        for v in videos
    )

    sources_html = "".join(
        f"<li><a href='{esc(s['url'])}'>{esc(s['title'])}</a> — {esc(s['category'])} ({esc(s['verified_date'])}): {esc(s['notes'])}</li>"
        for s in sources
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>YouTube Market Intelligence — Full Research Report (2026-12-05)</title>
<style>
  @page {{ size: A4 landscape; margin: 12mm; }}
  * {{ box-sizing: border-box; }}
  body {{ font-family: 'Segoe UI', Inter, Arial, sans-serif; color: #111827; background: #ffffff; margin: 0; padding: 20px; font-size: 11px; line-height: 1.45; }}
  h1 {{ font-size: 20px; margin: 0 0 4px 0; }}
  h2 {{ font-size: 15px; margin: 22px 0 8px 0; padding-bottom: 4px; border-bottom: 2px solid #1d4ed8; page-break-after: avoid; }}
  h3 {{ font-size: 12.5px; margin: 4px 0 6px 0; }}
  p {{ margin: 4px 0; }}
  a {{ color: #1d4ed8; text-decoration: none; }}
  .muted {{ color: #6b7280; font-size: 10px; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 8px; margin: 12px 0; }}
  .kpi {{ border: 1px solid #d1d5db; border-radius: 4px; padding: 8px; background: #f9fafb; }}
  .kpi-label {{ font-size: 9px; text-transform: uppercase; color: #6b7280; font-weight: 600; }}
  .kpi-val {{ font-size: 15px; font-weight: 700; margin-top: 2px; font-variant-numeric: tabular-nums; }}
  .cards {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }}
  .card {{ border: 1px solid #d1d5db; border-radius: 4px; padding: 10px; page-break-inside: avoid; background: #fafafa; }}
  .badge {{ display: inline-block; font-size: 9px; font-weight: 700; text-transform: uppercase; background: #1d4ed8; color: #fff; padding: 2px 6px; border-radius: 3px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 8px 0 14px 0; font-size: 10px; }}
  th, td {{ border: 1px solid #e5e7eb; padding: 4px 6px; text-align: left; vertical-align: top; }}
  th {{ background: #f3f4f6; font-weight: 600; text-transform: uppercase; font-size: 9px; color: #374151; }}
  tr {{ page-break-inside: avoid; }}
  .num {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
  .analysis-item {{ border: 1px solid #e5e7eb; border-radius: 4px; padding: 8px; margin-bottom: 8px; page-break-inside: avoid; }}
  .analysis-head {{ margin-bottom: 4px; }}
  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>
  <h1>YouTube Market Intelligence — Complete Evidence Report</h1>
  <div class="muted">
    Anchor Date: {esc(meta.get('research_anchor_date'))} | Primary 30d Window: {esc(meta.get('window_30d'))} | 90d Trend Window: {esc(meta.get('window_90d'))} | Anti-Bias Control: Zero Personalized Homepage Data
  </div>

  <div class="kpi-grid">
    <div class="kpi"><div class="kpi-label">Niches Audited</div><div class="kpi-val">{esc(meta.get('total_niches'))}</div></div>
    <div class="kpi"><div class="kpi-label">Channels Sampled</div><div class="kpi-val">{esc(meta.get('total_channels_sampled'))}</div><div class="muted">{esc(meta.get('small_repeatable_channels'))} small repeatable (&lt;=50k)</div></div>
    <div class="kpi"><div class="kpi-label">Videos Collected</div><div class="kpi-val">{esc(meta.get('total_video_rows'))}</div><div class="muted">{esc(meta.get('english_tier1_rows'))} English Tier-1</div></div>
    <div class="kpi"><div class="kpi-label">Shorts Sampled</div><div class="kpi-val">{esc(meta.get('shorts_rows'))}</div></div>
    <div class="kpi"><div class="kpi-label">Deep Video Audits</div><div class="kpi-val">{esc(meta.get('deep_analyses_count'))}</div><div class="muted">{esc(meta.get('flagship_storyboards_count'))} storyboards</div></div>
    <div class="kpi"><div class="kpi-label">vidIQ Audits</div><div class="kpi-val">{esc(meta.get('vidiq_search_queries_count'))} / {esc(meta.get('vidiq_watch_audits_count'))}</div><div class="muted">Search / Watch</div></div>
  </div>

  <h2>1. Final Strategic Recommendations (A / B / C / D)</h2>
  <div class="cards">{rec_html}</div>

  <div class="card" style="margin-top:10px;">
    <h3>Single-Channel vs Multi-Channel Verdict: {esc(verdict['verdict'])}</h3>
    <p>{esc(verdict['reasoning'])}</p>
    <p><b>Controlled Testing Gates ({esc(testing['test_batch_size'])}):</b> Double Down: {esc(testing['decision_gates']['continue_and_double_down'])} | Packaging Fix: {esc(testing['decision_gates']['pivot_packaging_only'])} | Pivot: {esc(testing['decision_gates']['pivot_subniche'])}</p>
  </div>

  <h2>2. 30-Day Launch Plan & First 8 Video Concepts</h2>
  <p><b>Channel Positioning:</b> {esc(plan['channel_positioning'])}</p>
  <ul>{schedule_html}</ul>
  <table>
    <thead><tr><th>#</th><th>Pillar</th><th>Concept Title</th><th>Format</th><th>Visual & Packaging Hook</th></tr></thead>
    <tbody>{concepts_html}</tbody>
  </table>

  <div class="page-break"></div>
  <h2>3. All 23 Niches Evaluated & Ranked (Analytical Scores 1–10)</h2>
  <table>
    <thead>
      <tr>
        <th>Rank</th><th>Niche</th><th class="num">Total</th><th class="num">Fast YPP</th><th class="num">LT Rev</th><th class="num">Balance</th>
        <th class="num">Dem</th><th class="num">NewCh</th><th class="num">CmpEase</th><th class="num">Mon</th><th class="num">Prod</th><th class="num">Safe</th><th class="num">&lt;=50k Rep</th>
      </tr>
    </thead>
    <tbody>{niche_rows_html}</tbody>
  </table>

  <h2>4. Monetization Intelligence, RPM Estimates & YPP Timelines</h2>
  <p><b>Shorts vs Long-Form Math:</b> {esc(mon_globals['shorts_vs_long_form_comparison']['summary'])}</p>
  <p><b>Under-18 AdSense Rule:</b> {esc(mon_globals['verified_policies']['key_policies']['under_18_adsense_requirement']['summary'])}</p>
  <table>
    <thead>
      <tr><th>Niche</th><th class="num">LF RPM (Cons / Mod / Opt)</th><th class="num">Shorts RPM (Mod)</th><th class="num">Est. Mod Monthly @ Scale</th><th class="num">Safety Score</th><th class="num">Tier-2 YPP (Opt / Real / Pess)</th></tr>
    </thead>
    <tbody>{mon_rows_html}</tbody>
  </table>

  <h2>5. Production Feasibility Matrix (Target: 3–4h/day, &lt;=$25/video)</h2>
  <table>
    <thead>
      <tr><th>Niche</th><th class="num">Res</th><th class="num">Script</th><th class="num">Voice</th><th class="num">Visuals</th><th class="num">Edit</th><th class="num">Thm+QC</th><th class="num">Total</th><th class="num">Cost</th><th>Weekly Capacity</th></tr>
    </thead>
    <tbody>{prod_rows_html}</tbody>
  </table>

  <div class="page-break"></div>
  <h2>6. Deep Video Analyses ({len(analyses)} Representative Videos)</h2>
  {analyses_html}

  <div class="page-break"></div>
  <h2>7. Audited Channels Directory ({len(channels)} Channels)</h2>
  <table>
    <thead><tr><th>Channel</th><th>Primary Niche</th><th>Tier</th><th class="num">Subs</th><th class="num">Median Views</th><th class="num">Max Views</th><th class="num">Hits &gt;=20K</th><th>Repeatability</th></tr></thead>
    <tbody>{channel_rows_html}</tbody>
  </table>

  <div class="page-break"></div>
  <h2>8. Complete Video Database ({len(videos)} Records)</h2>
  <table>
    <thead><tr><th>Title</th><th>Channel</th><th>Niche</th><th>Format</th><th class="num">Views</th><th class="num">VPD</th><th class="num">Subs</th><th class="num">V/S</th><th class="num">vidIQ VPH / Outlier</th><th>Published</th></tr></thead>
    <tbody>{video_rows_html}</tbody>
  </table>

  <h2>9. Verified Sources & Documentation</h2>
  <ul>{sources_html}</ul>
</body>
</html>"""

    html_path = REPORTS_DIR / "youtube_market_intelligence_full_report.html"
    html_path.write_text(html_doc, encoding="utf-8")

    pdf_path = REPORTS_DIR / "youtube_market_intelligence_full_report.pdf"
    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    cmd = [
        edge,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.resolve().as_uri(),
    ]
    subprocess.run(cmd, check=True, timeout=60)
    print(f"Created:\n  JSON: {json_path} ({json_path.stat().st_size:,} bytes)\n  HTML: {html_path} ({html_path.stat().st_size:,} bytes)\n  PDF:  {pdf_path} ({pdf_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
