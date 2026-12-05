import { NextRequest, NextResponse } from "next/server";
import { queryAll } from "@/lib/db";

export const dynamic = "force-dynamic";

export async function GET(req: NextRequest) {
  const sp = req.nextUrl.searchParams;
  const niche = sp.get("niche") || "all";
  const tier = sp.get("tier") || "all";
  const rep = sp.get("repeatability") || "all";
  const q = (sp.get("q") || "").trim().toLowerCase();

  const where: string[] = [];
  const params: unknown[] = [];

  if (niche !== "all") {
    where.push("primary_niche = ?");
    params.push(niche);
  }
  if (tier !== "all") {
    where.push("channel_tier = ?");
    params.push(tier);
  }
  if (rep !== "all") {
    where.push("repeatability_status = ?");
    params.push(rep);
  }
  if (q) {
    where.push("(LOWER(channel_name) LIKE ? OR LOWER(primary_niche) LIKE ?)");
    params.push(`%${q}%`, `%${q}%`);
  }

  const whereSql = where.length ? `WHERE ${where.join(" AND ")}` : "";
  const rows = queryAll<{ data_json: string }>(
    `SELECT data_json FROM channels ${whereSql} ORDER BY (median_views IS NULL) ASC, median_views DESC`,
    params
  );
  const channels = rows.map((r) => JSON.parse(r.data_json));
  return NextResponse.json({ total: channels.length, channels });
}
