import path from "path";

export interface SqliteStatement {
  all: (...params: unknown[]) => Record<string, unknown>[];
  get: (...params: unknown[]) => Record<string, unknown> | undefined;
}

export interface SqliteDatabase {
  prepare: (sql: string) => SqliteStatement;
  close: () => void;
}

const DB_PATH = path.join(process.cwd(), "data", "database", "youtube_intel.db");

function getDb(): SqliteDatabase {
  const sqliteMod = (process as unknown as { getBuiltinModule: (id: string) => { DatabaseSync: new (p: string, opts?: { readOnly?: boolean }) => SqliteDatabase } }).getBuiltinModule("node:sqlite");
  return new sqliteMod.DatabaseSync(DB_PATH, { readOnly: true });
}

export function toPlain<T extends Record<string, unknown>>(row: T | undefined): T | null {
  if (!row) return null;
  return Object.assign({}, row) as T;
}

export function queryAll<T = Record<string, unknown>>(sql: string, params: unknown[] = []): T[] {
  const db = getDb();
  try {
    const rows = db.prepare(sql).all(...params);
    return rows.map((r) => Object.assign({}, r)) as T[];
  } finally {
    db.close();
  }
}

export function queryOne<T = Record<string, unknown>>(sql: string, params: unknown[] = []): T | null {
  const db = getDb();
  try {
    const row = db.prepare(sql).get(...params);
    return row ? (Object.assign({}, row) as T) : null;
  } finally {
    db.close();
  }
}

export function getMetaMap(): Record<string, string> {
  const rows = queryAll<{ key: string; value: string }>("SELECT key, value FROM meta_info");
  const out: Record<string, string> = {};
  for (const r of rows) out[r.key] = r.value;
  return out;
}
