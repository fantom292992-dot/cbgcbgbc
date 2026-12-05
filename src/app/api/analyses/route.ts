import { NextRequest, NextResponse } from "next/server";
import { queryAll } from "@/lib/db";

export const dynamic = "force-dynamic";

export async function GET(req: NextRequest) {
  const niche = req.nextUrl.searchParams.get("niche") || "all";
  const rows = niche !== "all"
    ? queryAll<{ data_json: string }>("SELECT data_json FROM deep_analyses WHERE niche_slug = ? ORDER BY is_flagship DESC, view_count DESC", [niche])
    : queryAll<{ data_json: string }>("SELECT data_json FROM deep_analyses ORDER BY is_flagship DESC, view_count DESC");
  const analyses = rows.map((r) => JSON.parse(r.data_json));
  return NextResponse.json({ total: analyses.length, analyses });
}
