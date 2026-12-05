import React from "react";
import { queryAll } from "@/lib/db";
import { VideosClient } from "@/components/VideosClient";

export const dynamic = "force-dynamic";

export default function VideosPage() {
  const niches = queryAll<{ slug: string; name: string }>("SELECT slug, name FROM niches ORDER BY rank_overall ASC");
  return <VideosClient niches={niches} />;
}
