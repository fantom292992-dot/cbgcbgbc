import { NextRequest, NextResponse } from "next/server";
import { getCsvRows } from "@/lib/store";

export const dynamic = "force-dynamic";

function esc(val: unknown): string {
  if (val === null || val === undefined) return "";
  const s = String(val);
  if (s.includes(",") || s.includes('"') || s.includes("\n")) {
    return `"${s.replace(/"/g, '""')}"`;
  }
  return s;
}

function toCsv(rows: Record<string, unknown>[]): string {
  if (!rows.length) return "";
  const headers = Object.keys(rows[0]);
  const lines = [headers.join(",")];
  for (const r of rows) {
    lines.push(headers.map((h) => esc(r[h])).join(","));
  }
  return lines.join("\n");
}

export async function GET(req: NextRequest) {
  const table = req.nextUrl.searchParams.get("table") || "videos";
  const filename = `youtube_intel_${table === "niches" || table === "channels" ? table : "videos"}_2026-12-05.csv`;
  const csv = toCsv(getCsvRows(table));
  return new NextResponse(csv, {
    status: 200,
    headers: {
      "Content-Type": "text/csv; charset=utf-8",
      "Content-Disposition": `attachment; filename="${filename}"`,
    },
  });
}
