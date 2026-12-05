import React from "react";
import { queryAll } from "@/lib/db";
import { NichesClient, NicheItem } from "@/components/NichesClient";

export const dynamic = "force-dynamic";

export default function NichesPage() {
  const rows = queryAll<{ data_json: string }>("SELECT data_json FROM niches ORDER BY rank_overall ASC");
  const niches: NicheItem[] = rows.map((r) => JSON.parse(r.data_json));
  return <NichesClient niches={niches} />;
}
