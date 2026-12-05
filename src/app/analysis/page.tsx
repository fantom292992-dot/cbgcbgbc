import React from "react";
import { getDeepAnalyses } from "@/lib/store";
import { AnalysisClient, DeepAnalysisItem } from "@/components/AnalysisClient";

export const dynamic = "force-dynamic";

export default function AnalysisPage() {
  const analyses = getDeepAnalyses<DeepAnalysisItem>();
  return <AnalysisClient analyses={analyses} />;
}
