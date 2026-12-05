import { NextRequest, NextResponse } from "next/server";
import { getFilteredChannels } from "@/lib/store";

export const dynamic = "force-dynamic";

export async function GET(req: NextRequest) {
  const sp = req.nextUrl.searchParams;
  const channels = getFilteredChannels({
    niche: sp.get("niche") || "all",
    tier: sp.get("tier") || "all",
    repeatability: sp.get("repeatability") || "all",
    auditStatus: sp.get("auditStatus") || "all",
    q: sp.get("q") || "",
  });
  return NextResponse.json({ total: channels.length, channels });
}
