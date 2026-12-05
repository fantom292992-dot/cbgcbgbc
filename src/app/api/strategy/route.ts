import { NextResponse } from "next/server";
import { getStrategyData } from "@/lib/store";

export const dynamic = "force-dynamic";

export async function GET() {
  return NextResponse.json(getStrategyData());
}
