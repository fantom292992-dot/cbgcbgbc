import { NextResponse } from "next/server";
import { queryAll, queryOne } from "@/lib/db";

export const dynamic = "force-dynamic";

export async function GET() {
  const row = queryOne<{ data_json: string }>("SELECT data_json FROM strategy_recommendations WHERE id = 'main_strategy'");
  const sources = queryAll("SELECT * FROM sources ORDER BY id ASC");
  return NextResponse.json({
    strategy: row ? JSON.parse(row.data_json) : null,
    sources,
  });
}
