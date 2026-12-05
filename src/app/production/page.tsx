import React from "react";
import { queryAll } from "@/lib/db";
import { ProductionClient } from "@/components/ProductionClient";

export const dynamic = "force-dynamic";

export default function ProductionPage() {
  const rows = queryAll<{ data_json: string }>("SELECT data_json FROM production_models ORDER BY total_hours_per_video ASC");
  const models = rows.map((r) => JSON.parse(r.data_json));
  return <ProductionClient models={models} />;
}
