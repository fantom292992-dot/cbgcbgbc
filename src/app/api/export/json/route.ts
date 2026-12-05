import { NextRequest, NextResponse } from "next/server";
import { getExportJson } from "@/lib/store";

export const dynamic = "force-dynamic";

export async function GET(req: NextRequest) {
  const table = req.nextUrl.searchParams.get("table") || "all";
  const payload = getExportJson(table);
  return new NextResponse(JSON.stringify(payload, null, 2), {
    status: 200,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Content-Disposition": `attachment; filename="youtube_intel_${table}_2026-12-05.json"`,
    },
  });
}
