import { NextResponse } from "next/server";
import { getMonetizationData } from "@/lib/store";

export const dynamic = "force-dynamic";

export async function GET() {
  return NextResponse.json(getMonetizationData());
}
