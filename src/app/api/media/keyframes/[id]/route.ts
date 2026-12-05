import { NextRequest, NextResponse } from "next/server";
import fs from "fs";
import path from "path";

export async function GET(
  req: NextRequest,
  context: { params: Promise<{ id: string }> }
) {
  const { id } = await context.params;
  const safeId = id.replace(/[^a-zA-Z0-9_-]/g, "");
  const publicPath = path.join(process.cwd(), "public", "media", "keyframes", `${safeId}_sheet.jpg`);
  if (fs.existsSync(publicPath)) {
    return NextResponse.redirect(new URL(`/media/keyframes/${safeId}_sheet.jpg`, req.url));
  }
  const researchPath = path.join(process.cwd(), "research", "video-analysis", "keyframes", `${safeId}_sheet.jpg`);
  if (fs.existsSync(researchPath)) {
    const buf = fs.readFileSync(researchPath);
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
