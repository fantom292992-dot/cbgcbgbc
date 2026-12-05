import React from "react";
import { queryAll, queryOne } from "@/lib/db";
import { MonetizationClient } from "@/components/MonetizationClient";

export const dynamic = "force-dynamic";

export default function MonetizationPage() {
  const rows = queryAll<{ data_json: string }>("SELECT data_json FROM monetization_models");
  const globalsRow = queryOne<{ data_json: string }>("SELECT data_json FROM strategy_recommendations WHERE id = 'monetization_globals'");
  const niches = rows.map((r) => JSON.parse(r.data_json));
  const globals = globalsRow ? JSON.parse(globalsRow.data_json) : { verified_policies: {}, shorts_vs_long_form_comparison: { summary: "" } };

  return (
    <MonetizationClient
      policies={globals.verified_policies || {}}
      shortsComparison={globals.shorts_vs_long_form_comparison || { summary: "" }}
      niches={niches}
    />
  );
}
