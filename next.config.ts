import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  images: {
    unoptimized: true,
  },
  outputFileTracingIncludes: {
    "/**": ["./data/database/youtube_intel.db"],
    "/api/media/**": [
      "./research/video-analysis/thumbnails/**",
      "./research/video-analysis/keyframes/**",
    ],
  },
};

export default nextConfig;
