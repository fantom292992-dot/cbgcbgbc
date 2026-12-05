import { NextResponse } from "next/server";
import { getAllNiches } from "@/lib/store";

export const dynamic = "force-dynamic";

export async function GET() {
  return NextResponse.json({ niches: getAllNiches() });
}
