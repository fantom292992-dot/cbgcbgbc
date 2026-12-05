import React from "react";
import { getFilteredChannels, getNicheOptions } from "@/lib/store";
import { ChannelItem, ChannelsClient } from "@/components/ChannelsClient";

export const dynamic = "force-dynamic";

export default function ChannelsPage() {
  const channels = getFilteredChannels() as ChannelItem[];
  const niches = getNicheOptions();
  return <ChannelsClient channels={channels} niches={niches} />;
}
