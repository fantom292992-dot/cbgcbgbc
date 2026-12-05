import { NextResponse } from "next/server";
import { getProductionData } from "@/lib/store";

export const dynamic = "force-dynamic";

export async function GET() {
  return NextResponse.json({ models: getProductionData() });
}
