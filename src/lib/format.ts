export function fmtNum(n: number | null | undefined): string {
  if (n === null || n === undefined || Number.isNaN(n)) return "Unavailable";
  if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(2)}M`;
  if (n >= 1_000) return `${(n / 1_000).toFixed(1)}K`;
  return Math.round(n).toLocaleString("en-US");
}

export function fmtExact(n: number | null | undefined): string {
  if (n === null || n === undefined || Number.isNaN(n)) return "Unavailable";
  return Math.round(n).toLocaleString("en-US");
}

export function fmtDuration(sec: number | null | undefined): string {
  if (sec === null || sec === undefined) return "Unavailable";
  const m = Math.floor(sec / 60);
  const s = Math.floor(sec % 60);
  return `${m}:${String(s).padStart(2, "0")}`;
}

export function fmtRatio(r: number | null | undefined): string {
  if (r === null || r === undefined || Number.isNaN(r)) return "Unavailable";
  return `${r.toFixed(1)}x`;
}
