import { NextResponse } from "next/server";
import { queryAll, queryOne } from "@/lib/db";

export const dynamic = "force-dynamic";

export async function GET() {
  const rows = queryAll<{ data_json: string }>("SELECT data_json FROM monetization_models");
  const globalsRow = queryOne<{ data_json: string }>("SELECT data_json FROM strategy_recommendations WHERE id = 'monetization_globals'");
  const models = rows.map((r) => JSON.parse(r.data_json));
  const globals = globalsRow ? JSON.parse(globalsRow.data_json) : {};
  return NextResponse.json({ ...globals, niches: models });
}
