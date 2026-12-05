import React from "react";
import { getMonetizationData } from "@/lib/store";
import { MonetizationClient } from "@/components/MonetizationClient";

export const dynamic = "force-dynamic";

export default function MonetizationPage() {
  const data = getMonetizationData();
  return (
    <MonetizationClient
      policies={(data.verified_policies || {}) as Record<string, unknown>}
      shortsComparison={(data.shorts_vs_long_form_comparison || { summary: "" }) as { summary: string }}
      niches={data.niches as Parameters<typeof MonetizationClient>[0]["niches"]}
    />
  );
}
