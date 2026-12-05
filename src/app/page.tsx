import React from "react";
import { getOverviewData } from "@/lib/store";
import { OverviewClient } from "@/components/OverviewClient";

export const dynamic = "force-dynamic";

export default function HomePage() {
  const { meta, topNiches, formatStats, strategy } = getOverviewData();
  return (
    <OverviewClient
      meta={meta}
      topNiches={topNiches}
      formatStats={formatStats}
      strategy={strategy as Parameters<typeof OverviewClient>[0]["strategy"]}
    />
  );
}
