"""Repair double-UTF8 mojibake in showcase.sqlite text columns."""
from __future__ import annotations

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "showcase.sqlite"


def fix(s: str | None) -> str | None:
    if not s or not isinstance(s, str):
        return s
    try:
        # classic: UTF-8 bytes interpreted as latin-1/cp1252 then stored as unicode
        repaired = s.encode("latin-1").decode("utf-8")
        if repaired != s:
            return repaired
    except (UnicodeEncodeError, UnicodeDecodeError):
        pass
    try:
        repaired = s.encode("cp1252").decode("utf-8")
        if repaired != s:
            return repaired
    except (UnicodeEncodeError, UnicodeDecodeError):
        pass
    return s


def main():
    if not DB.exists():
        raise SystemExit(f"missing {DB}")
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    tables = cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    changed = 0
    for (table,) in tables:
        cols = cur.execute(f"PRAGMA table_info({table})").fetchall()
        text_cols = [c["name"] for c in cols if (c["type"] or "").upper() in ("", "TEXT", "VARCHAR", "CHAR")]
        if not text_cols:
            continue
        pk = [c["name"] for c in cols if c["pk"]]
        rows = cur.execute(f"SELECT rowid as __rid, * FROM {table}").fetchall()
        for row in rows:
            updates = {}
            for col in text_cols:
                if col not in row.keys():
                    continue
                val = row[col]
                if isinstance(val, str):
                    new = fix(val)
                    # also try recursive once more for triple encoding
                    if new != val:
                        new2 = fix(new)
                        updates[col] = new2 if new2 != new else new
            if updates:
                sets = ", ".join(f"{k}=?" for k in updates)
                cur.execute(
                    f"UPDATE {table} SET {sets} WHERE rowid=?",
                    [*updates.values(), row["__rid"]],
                )
                changed += 1
    con.commit()
    # verify
    sample = cur.execute("SELECT title FROM events LIMIT 1").fetchone()
    print("changed rows", changed)
    print("sample title", sample[0] if sample else None, [hex(ord(c)) for c in (sample[0][:8] if sample else "")])
    con.close()


if __name__ == "__main__":
    main()
