import React from "react";
import { getAllNiches } from "@/lib/store";
import { NichesClient, NicheItem } from "@/components/NichesClient";

export const dynamic = "force-dynamic";

export default function NichesPage() {
  const niches = getAllNiches<NicheItem>();
  return <NichesClient niches={niches} />;
}
