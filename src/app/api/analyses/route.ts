import { NextRequest, NextResponse } from "next/server";
import { getDeepAnalyses } from "@/lib/store";

export const dynamic = "force-dynamic";

export async function GET(req: NextRequest) {
  const niche = req.nextUrl.searchParams.get("niche") || "all";
  const analyses = getDeepAnalyses(niche);
  return NextResponse.json({ total: analyses.length, analyses });
}
