import React from "react";
import { queryAll } from "@/lib/db";
import { ChannelItem, ChannelsClient } from "@/components/ChannelsClient";

export const dynamic = "force-dynamic";

export default function ChannelsPage() {
  const rows = queryAll<{ data_json: string }>(
    "SELECT data_json FROM channels ORDER BY (median_views IS NULL) ASC, median_views DESC"
  );
  const channels: ChannelItem[] = rows.map((r) => JSON.parse(r.data_json));
  const niches = queryAll<{ slug: string; name: string }>("SELECT slug, name FROM niches ORDER BY rank_overall ASC");
  return <ChannelsClient channels={channels} niches={niches} />;
}
