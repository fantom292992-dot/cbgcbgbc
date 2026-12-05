import React from "react";
import { getNicheOptions } from "@/lib/store";
import { VideosClient } from "@/components/VideosClient";

export const dynamic = "force-dynamic";

export default function VideosPage() {
  const niches = getNicheOptions();
  return <VideosClient niches={niches} />;
}
