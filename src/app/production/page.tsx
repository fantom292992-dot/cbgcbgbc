import React from "react";
import { getProductionData } from "@/lib/store";
import { ProductionClient } from "@/components/ProductionClient";

export const dynamic = "force-dynamic";

export default function ProductionPage() {
  const models = getProductionData() as Parameters<typeof ProductionClient>[0]["models"];
  return <ProductionClient models={models} />;
}
