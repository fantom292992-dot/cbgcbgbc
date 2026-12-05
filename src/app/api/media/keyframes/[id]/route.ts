import { NextRequest, NextResponse } from "next/server";
import fs from "fs";
import path from "path";

export async function GET(
  _req: NextRequest,
  context: { params: Promise<{ id: string }> }
) {
  const { id } = await context.params;
  const safeId = id.replace(/[^a-zA-Z0-9_-]/g, "");
  const filePath = path.join(process.cwd(), "research", "video-analysis", "keyframes", `${safeId}_sheet.jpg`);
  if (fs.existsSync(filePath)) {
    const buf = fs.readFileSync(filePath);
    return new NextResponse(buf, {
      status: 200,
      headers: {
        "Content-Type": "image/jpeg",
        "Cache-Control": "public, max-age=86400",
      },
    });
  }
  return NextResponse.json({ error: "Keyframe sheet unavailable" }, { status: 404 });
}
