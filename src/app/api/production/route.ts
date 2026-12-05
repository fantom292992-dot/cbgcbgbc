import { NextResponse } from "next/server";
import { queryAll } from "@/lib/db";

export const dynamic = "force-dynamic";

export async function GET() {
  const rows = queryAll<{ data_json: string }>("SELECT data_json FROM production_models ORDER BY total_hours_per_video ASC");
  const models = rows.map((r) => JSON.parse(r.data_json));
  return NextResponse.json({ models });
}
