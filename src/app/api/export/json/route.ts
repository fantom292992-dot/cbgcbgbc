import { NextRequest, NextResponse } from "next/server";
import { getMetaMap, queryAll, queryOne } from "@/lib/db";

export const dynamic = "force-dynamic";

export async function GET(req: NextRequest) {
  const table = req.nextUrl.searchParams.get("table") || "all";
  let payload: unknown;

  if (table === "niches") {
    payload = queryAll<{ data_json: string }>("SELECT data_json FROM niches ORDER BY rank_overall ASC").map((r) => JSON.parse(r.data_json));
  } else if (table === "channels") {
    payload = queryAll<{ data_json: string }>("SELECT data_json FROM channels ORDER BY (median_views IS NULL) ASC, median_views DESC").map((r) => JSON.parse(r.data_json));
  } else if (table === "videos") {
    payload = queryAll<{ data_json: string }>("SELECT data_json FROM videos ORDER BY view_count DESC").map((r) => JSON.parse(r.data_json));
  } else if (table === "analyses") {
    payload = queryAll<{ data_json: string }>("SELECT data_json FROM deep_analyses ORDER BY is_flagship DESC, view_count DESC").map((r) => JSON.parse(r.data_json));
  } else {
    const strat = queryOne<{ data_json: string }>("SELECT data_json FROM strategy_recommendations WHERE id = 'main_strategy'");
    payload = {
      meta: getMetaMap(),
      niches: queryAll<{ data_json: string }>("SELECT data_json FROM niches ORDER BY rank_overall ASC").map((r) => JSON.parse(r.data_json)),
      channels: queryAll<{ data_json: string }>("SELECT data_json FROM channels").map((r) => JSON.parse(r.data_json)),
      videos: queryAll<{ data_json: string }>("SELECT data_json FROM videos").map((r) => JSON.parse(r.data_json)),
      deep_analyses: queryAll<{ data_json: string }>("SELECT data_json FROM deep_analyses").map((r) => JSON.parse(r.data_json)),
      monetization: queryAll<{ data_json: string }>("SELECT data_json FROM monetization_models").map((r) => JSON.parse(r.data_json)),
      production: queryAll<{ data_json: string }>("SELECT data_json FROM production_models").map((r) => JSON.parse(r.data_json)),
      strategy: strat ? JSON.parse(strat.data_json) : null,
      sources: queryAll("SELECT * FROM sources ORDER BY id ASC"),
    };
  }

  return new NextResponse(JSON.stringify(payload, null, 2), {
    status: 200,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Content-Disposition": `attachment; filename="youtube_intel_${table}_2026-12-05.json"`,
    },
  });
}
