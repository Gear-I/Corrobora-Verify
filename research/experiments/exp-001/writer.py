"""Write one stage of a fabricated database, then close it or exit without closing.

Usage: writer.py SPEC.json

Exiting without closing leaves the WAL or journal behind, as a killed app would.
Run only by build_cases.py.
"""

from __future__ import annotations

import json
import os
import sqlite3
import sys
from pathlib import Path
from typing import Any

from common import padding


def run_op(con: sqlite3.Connection, op: list[Any]) -> None:
    kind, row_id = op[0], op[1]
    if kind == "insert":
        con.execute("INSERT INTO sample(id, marker, pad) VALUES (?, ?, ?)", (row_id, op[2], padding(op[2])))
    elif kind == "update":
        con.execute("UPDATE sample SET marker = ?, pad = ? WHERE id = ?", (op[2], padding(op[2]), row_id))
    elif kind == "delete":
        con.execute("DELETE FROM sample WHERE id = ?", (row_id,))
    else:
        raise ValueError(f"unknown operation {kind}")


def main() -> None:
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    con = sqlite3.connect(spec["db"], isolation_level=None)
    if spec["create"]:
        con.execute("PRAGMA page_size = 4096")
        mode = con.execute(f"PRAGMA journal_mode = {spec['journal_mode']}").fetchone()[0]
        if mode != spec["journal_mode"]:
            raise RuntimeError(f"journal mode is {mode}, wanted {spec['journal_mode']}")
        con.execute("CREATE TABLE sample(id INTEGER PRIMARY KEY, marker TEXT NOT NULL, pad TEXT NOT NULL)")
    con.execute("PRAGMA wal_autocheckpoint = 0")
    if spec["small_cache"]:
        # Forces changed pages out to disk before the transaction commits.
        con.execute("PRAGMA cache_size = 10")

    for transaction in spec["transactions"]:
        con.execute("BEGIN IMMEDIATE")
        for op in transaction:
            run_op(con, op)
        con.execute("COMMIT")

    if spec["checkpoint"]:
        busy = con.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()[0]
        if busy:
            raise RuntimeError("checkpoint did not complete")

    if spec["uncommitted"]:
        con.execute("BEGIN IMMEDIATE")
        for op in spec["uncommitted"]:
            run_op(con, op)

    if spec["close"]:
        con.close()
    print("WRITER-DONE", flush=True)
    os._exit(0)


if __name__ == "__main__":
    main()
