import React from "react";
import { queryAll } from "@/lib/db";
import { AnalysisClient, DeepAnalysisItem } from "@/components/AnalysisClient";

export const dynamic = "force-dynamic";

export default function AnalysisPage() {
  const rows = queryAll<{ data_json: string }>(
    "SELECT data_json FROM deep_analyses ORDER BY is_flagship DESC, view_count DESC"
  );
  const analyses: DeepAnalysisItem[] = rows.map((r) => JSON.parse(r.data_json));
  return <AnalysisClient analyses={analyses} />;
}
