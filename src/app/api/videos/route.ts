import { NextRequest, NextResponse } from "next/server";
import { getFilteredVideos } from "@/lib/store";

export const dynamic = "force-dynamic";

export async function GET(req: NextRequest) {
  const sp = req.nextUrl.searchParams;
  const result = getFilteredVideos({
    q: sp.get("q") || "",
    niche: sp.get("niche") || "all",
    format: sp.get("format") || "all",
    smallOnly: sp.get("smallOnly") === "1",
    englishOnly: sp.get("englishOnly") !== "0",
    validOnly: sp.get("validOnly") !== "0",
    windowDays: sp.get("window") || "all",
    vidiqOnly: sp.get("vidiqOnly") === "1",
    sort: sp.get("sort") || "view_count",
    dir: sp.get("dir") || "desc",
    page: parseInt(sp.get("page") || "1", 10),
    pageSize: parseInt(sp.get("pageSize") || "50", 10),
  });
  return NextResponse.json(result);
}
