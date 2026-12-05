import React from "react";
import { getAllNiches, getSensitivityAnalysis } from "@/lib/store";
import { NichesClient, NicheItem, SensitivityData } from "@/components/NichesClient";

export const dynamic = "force-dynamic";

export default function NichesPage() {
  const niches = getAllNiches<NicheItem>();
  const sensitivity = getSensitivityAnalysis() as unknown as SensitivityData;
  return <NichesClient niches={niches} sensitivity={sensitivity} />;
}
