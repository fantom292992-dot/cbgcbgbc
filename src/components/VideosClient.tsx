"use client";

import React, { useCallback, useEffect, useState } from "react";
import { ArrowUpDown, Download, ExternalLink, Info, Search } from "lucide-react";
import { fmtDuration, fmtNum, fmtRatio } from "@/lib/format";
import { ProvenanceBadge } from "./ProvenanceBadge";

interface VideoRow {
  id: number;
  video_id: string;
  niche_slug: string;
  audit_status?: string;
  audit_valid?: number;
  window_bucket?: string;
  matched_niches?: string;
  title: string;
  url: string;
  channel_name: string;
  channel_url: string | null;
  publication_date: string | null;
  age_days: number | null;
  view_count: number | null;
  subscriber_count: number | null;
  duration_sec: number | null;
  format: string;
  views_per_day: number | null;
  views_to_subs_ratio: number | null;
  vph: number | null;
  vph_display: string | null;
  vidiq_outlier_score: string | null;
  channel_outlier_multiplier: number | null;
  channel_repeatability: string | null;
  is_english_tier1: number;
  collected_at: string;
  data_source: string;
}

export function VideosClient({ niches }: { niches: Array<{ slug: string; name: string }> }) {
  const [videos, setVideos] = useState<VideoRow[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);

  const [q, setQ] = useState("");
  const [niche, setNiche] = useState("all");
  const [format, setFormat] = useState("all");
  const [windowDays, setWindowDays] = useState("90");
  const [smallOnly, setSmallOnly] = useState(false);
  const [vidiqOnly, setVidiqOnly] = useState(false);
  const [englishOnly, setEnglishOnly] = useState(true);
  const [validOnly, setValidOnly] = useState(true);
  const [sort, setSort] = useState("view_count");
  const [dir, setDir] = useState<"asc" | "desc">("desc");
  const [page, setPage] = useState(1);

  const load = useCallback(async () => {
    setLoading(true);
    const params = new URLSearchParams({
      q,
      niche,
      format,
      window: windowDays,
      smallOnly: smallOnly ? "1" : "0",
      vidiqOnly: vidiqOnly ? "1" : "0",
      englishOnly: englishOnly ? "1" : "0",
      validOnly: validOnly ? "1" : "0",
      sort,
      dir,
      page: String(page),
      pageSize: "40",
    });
    const res = await fetch(`/api/videos?${params.toString()}`);
    const data = await res.json();
    setVideos(data.videos || []);
    setTotal(data.total || 0);
    setLoading(false);
  }, [q, niche, format, windowDays, smallOnly, vidiqOnly, englishOnly, validOnly, sort, dir, page]);

  useEffect(() => {
    const t = setTimeout(load, 150);
    return () => clearTimeout(t);
  }, [load]);

  const toggleSort = (col: string) => {
    if (sort === col) setDir((d) => (d === "desc" ? "asc" : "desc"));
    else {
      setSort(col);
      setDir("desc");
    }
    setPage(1);
  };

  const totalPages = Math.max(1, Math.ceil(total / 40));

  return (
    <div className="space-y-4">
      {/* VPH Coverage Disclosure Banner */}
      <div className="bg-[#111113] border border-[#27272A] rounded px-4 py-2.5 flex flex-wrap items-center justify-between gap-2 text-xs text-[#A1A1AA]">
        <div className="flex items-center gap-2">
          <Info className="w-3.5 h-3.5 text-blue-400 shrink-0" />
          <span>
            <strong className="text-[#FAFAFA]">Deduplicated Unique Video Index (741 unique videos from 760 raw rows):</strong> vidIQ Watch Companion VPH &amp; Outlier scores cover only <strong className="text-[#FAFAFA]">18/741 flagship videos (2.4%)</strong>; remaining 723 rows display <ProvenanceBadge type="unavailable" /> instead of estimates.
          </span>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-3">
        <div className="flex flex-wrap items-center gap-3">
          <div className="relative flex-1 min-w-[220px]">
            <Search className="w-3.5 h-3.5 text-[#71717A] absolute left-2.5 top-2.5" />
            <input
              type="text"
              value={q}
              onChange={(e) => { setQ(e.target.value); setPage(1); }}
              placeholder="Search title, channel, or niche..."
              className="w-full pl-8 pr-3 py-1.5 text-xs border border-[#27272A] rounded bg-[#18181B] text-[#FAFAFA] placeholder:text-[#71717A] focus:outline-none focus:border-blue-500"
            />
          </div>

          <select
            value={niche}
            onChange={(e) => { setNiche(e.target.value); setPage(1); }}
            className="text-xs border border-[#27272A] rounded px-2.5 py-1.5 bg-[#18181B] text-[#FAFAFA]"
          >
            <option value="all">All 23 Niches</option>
            {niches.map((n) => (
              <option key={n.slug} value={n.slug}>{n.name}</option>
            ))}
          </select>

          <select
            value={format}
            onChange={(e) => { setFormat(e.target.value); setPage(1); }}
            className="text-xs border border-[#27272A] rounded px-2.5 py-1.5 bg-[#18181B] text-[#FAFAFA]"
          >
            <option value="all">All Formats</option>
            <option value="long_form">Long-Form</option>
            <option value="shorts">Shorts</option>
          </select>

          <select
            value={windowDays}
            onChange={(e) => { setWindowDays(e.target.value); setPage(1); }}
            className="text-xs border border-[#27272A] rounded px-2.5 py-1.5 bg-[#18181B] text-[#FAFAFA]"
          >
            <option value="90">Strict Last 90 Days (Default)</option>
            <option value="30">Strict Last 30 Days</option>
            <option value="all">All Dates (Incl. Stale &gt;90d)</option>
            <option value="stale">Only Stale (&gt;90d)</option>
          </select>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-[#27272A] text-xs">
          <div className="flex flex-wrap items-center gap-4 text-[#A1A1AA]">
            <label className="inline-flex items-center gap-1.5 cursor-pointer">
              <input type="checkbox" checked={validOnly} onChange={(e) => { setValidOnly(e.target.checked); setPage(1); }} />
              <span>Audited Valid Niche Only</span>
            </label>
            <label className="inline-flex items-center gap-1.5 cursor-pointer">
              <input type="checkbox" checked={smallOnly} onChange={(e) => { setSmallOnly(e.target.checked); setPage(1); }} />
              <span>Small Channels (&lt;=50K subs)</span>
            </label>
            <label className="inline-flex items-center gap-1.5 cursor-pointer">
              <input type="checkbox" checked={vidiqOnly} onChange={(e) => { setVidiqOnly(e.target.checked); setPage(1); }} />
              <span>vidIQ Watch Audit Only (18)</span>
            </label>
            <label className="inline-flex items-center gap-1.5 cursor-pointer">
              <input type="checkbox" checked={englishOnly} onChange={(e) => { setEnglishOnly(e.target.checked); setPage(1); }} />
              <span>English Tier-1 Only</span>
            </label>
          </div>
          <div className="flex items-center gap-3">
            <span className="font-mono text-[11px] text-[#71717A] tabular-nums">
              {total} unique videos
            </span>
            <a
              href="/api/export/csv?table=videos"
              className="inline-flex items-center gap-1 px-2.5 py-1 border border-[#27272A] bg-[#18181B] text-[#FAFAFA] rounded hover:bg-[#27272A]"
            >
              <Download className="w-3 h-3" /> CSV
            </a>
          </div>
        </div>
      </div>

      {/* Table */}
      <div className="bg-[#111113] border border-[#27272A] rounded overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-[#18181B] border-b border-[#27272A] text-[10px] uppercase tracking-wider text-[#A1A1AA]">
                <th className="py-2.5 px-3">Video</th>
                <th className="py-2.5 px-2.5">Format / Audited Niche</th>
                <th className="py-2.5 px-2.5 text-right cursor-pointer hover:text-[#FAFAFA]" onClick={() => toggleSort("view_count")}>
                  <span className="inline-flex items-center gap-1">Views <ArrowUpDown className="w-3 h-3" /></span>
                </th>
                <th className="py-2.5 px-2.5 text-right cursor-pointer hover:text-[#FAFAFA]" onClick={() => toggleSort("views_per_day")}>
                  <span className="inline-flex items-center gap-1">Views/Day <ArrowUpDown className="w-3 h-3" /></span>
                </th>
                <th className="py-2.5 px-2.5 text-right cursor-pointer hover:text-[#FAFAFA]" onClick={() => toggleSort("subscriber_count")}>
                  <span className="inline-flex items-center gap-1">Subs <ArrowUpDown className="w-3 h-3" /></span>
                </th>
                <th className="py-2.5 px-2.5 text-right cursor-pointer hover:text-[#FAFAFA]" onClick={() => toggleSort("views_to_subs_ratio")}>
                  <span className="inline-flex items-center gap-1">V/S Ratio <ArrowUpDown className="w-3 h-3" /></span>
                </th>
                <th className="py-2.5 px-2.5 text-right cursor-pointer hover:text-[#FAFAFA]" onClick={() => toggleSort("vph")}>
                  <span className="inline-flex items-center gap-1">VPH / Outlier <ArrowUpDown className="w-3 h-3" /></span>
                </th>
                <th className="py-2.5 px-2.5 text-right cursor-pointer hover:text-[#FAFAFA]" onClick={() => toggleSort("publication_date")}>
                  <span className="inline-flex items-center gap-1">Published <ArrowUpDown className="w-3 h-3" /></span>
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#27272A]">
              {loading ? (
                <tr><td colSpan={8} className="p-8 text-center text-[#71717A]">Loading database records...</td></tr>
              ) : videos.length === 0 ? (
                <tr><td colSpan={8} className="p-8 text-center text-[#71717A]">No videos match current filters.</td></tr>
              ) : (
                videos.map((v) => (
                  <tr key={v.video_id} className="hover:bg-[#18181B]">
                    <td className="py-2.5 px-3 max-w-[360px]">
                      <div className="flex items-start gap-2.5">
                        <img
                          src={`/api/media/thumbnail/${v.video_id}`}
                          alt=""
                          className="w-20 h-11 object-cover rounded border border-[#27272A] shrink-0 bg-[#18181B]"
                          loading="lazy"
                        />
                        <div className="min-w-0">
                          <a
                            href={v.url}
                            target="_blank"
                            rel="noreferrer"
                            className="font-medium text-[#FAFAFA] hover:text-blue-400 line-clamp-2 inline-flex items-start gap-1"
                          >
                            <span>{v.title}</span>
                            <ExternalLink className="w-3 h-3 shrink-0 mt-0.5 text-[#71717A]" />
                          </a>
                          <div className="text-[11px] text-[#A1A1AA] mt-0.5 flex items-center gap-1.5 flex-wrap">
                            <span>{v.channel_name || "Unavailable"}</span>
                            <span className="text-[#52525B]">·</span>
                            <span className="font-mono">{fmtDuration(v.duration_sec)}</span>
                            {v.audit_valid === 0 && (
                              <span className="px-1 py-0.2 bg-rose-500/10 text-rose-400 border border-rose-500/30 rounded text-[9px]">
                                {v.audit_status}
                              </span>
                            )}
                          </div>
                        </div>
                      </div>
                    </td>
                    <td className="py-2.5 px-2.5">
                      <span className={`inline-block px-1.5 py-0.5 text-[10px] rounded border ${v.format === "shorts" ? "bg-purple-500/10 text-purple-400 border-purple-500/30" : "bg-zinc-800 text-zinc-300 border-zinc-700"}`}>
                        {v.format === "shorts" ? "Shorts" : "Long-Form"}
                      </span>
                      <div className="text-[11px] text-[#71717A] mt-1 font-mono">{v.niche_slug}</div>
                      {v.matched_niches && v.matched_niches.includes(",") && (
                        <div className="text-[9px] text-[#52525B] truncate max-w-[160px]" title={`Also matched: ${v.matched_niches}`}>
                          dup collapsed
                        </div>
                      )}
                    </td>
                    <td className="py-2.5 px-2.5 text-right font-mono font-semibold tabular-nums text-[#FAFAFA]">{fmtNum(v.view_count)}</td>
                    <td className="py-2.5 px-2.5 text-right font-mono tabular-nums text-[#A1A1AA]">{fmtNum(v.views_per_day)}</td>
                    <td className="py-2.5 px-2.5 text-right font-mono tabular-nums text-[#A1A1AA]">{fmtNum(v.subscriber_count)}</td>
                    <td className="py-2.5 px-2.5 text-right font-mono tabular-nums text-[#FAFAFA]">
                      <div>{fmtRatio(v.views_to_subs_ratio)}</div>
                      {v.channel_outlier_multiplier ? (
                        <div className="text-[10px] text-[#71717A]">{v.channel_outlier_multiplier.toFixed(1)}x med</div>
                      ) : null}
                    </td>
                    <td className="py-2.5 px-2.5 text-right font-mono tabular-nums">
                      {v.vph_display || v.vidiq_outlier_score ? (
                        <div className="space-y-0.5">
                          <div className="text-blue-400 font-medium">{v.vph_display ? `${v.vph_display} VPH` : "VPH N/A"}</div>
                          <div className="text-[10px] text-[#A1A1AA]">{v.vidiq_outlier_score || "Outlier N/A"}</div>
                        </div>
                      ) : (
                        <ProvenanceBadge type="unavailable" />
                      )}
                    </td>
                    <td className="py-2.5 px-2.5 text-right font-mono text-[11px] text-[#A1A1AA] tabular-nums">
                      <div>{v.publication_date || "Unavailable"}</div>
                      <div className="text-[10px] text-[#71717A]">
                        {v.window_bucket === "outside_90d_stale" ? (
                          <span className="text-amber-400">Stale &gt;90d</span>
                        ) : (
                          `Age: ${v.age_days?.toFixed(0) ?? "?"}d`
                        )}
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        <div className="px-4 py-2.5 border-t border-[#27272A] bg-[#18181B] flex items-center justify-between text-xs">
          <span className="text-[#A1A1AA] font-mono">Page {page} of {totalPages}</span>
          <div className="flex gap-2">
            <button
              disabled={page <= 1}
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              className="px-2.5 py-1 border border-[#27272A] rounded bg-[#111113] text-[#FAFAFA] disabled:opacity-40 hover:bg-[#27272A]"
            >
              Previous
            </button>
            <button
              disabled={page >= totalPages}
              onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
              className="px-2.5 py-1 border border-[#27272A] rounded bg-[#111113] text-[#FAFAFA] disabled:opacity-40 hover:bg-[#27272A]"
            >
              Next
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
