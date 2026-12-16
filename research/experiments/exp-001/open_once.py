"""Open one database once, read it, close it, and print the outcome as JSON.

Usage: open_once.py DATABASE MODE     (MODE: ro, immutable or rw)

Reads in the order fixed by the protocol: schema, rows, quick_check. A failed step
is recorded and the next one is still attempted. Rows read before an error are kept.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

from common import MODES


def decode(raw: bytes) -> str:
    """Keep damaged text visible instead of failing on it."""
    return raw.decode("utf-8", "backslashreplace")


def read_schema(con: sqlite3.Connection, out: list[Any]) -> None:
    for row in con.execute("SELECT type, name, tbl_name, sql FROM sqlite_schema ORDER BY name"):
        out.append(list(row))


def read_rows(con: sqlite3.Connection, out: list[Any]) -> None:
    for row_id, marker, pad in con.execute("SELECT id, marker, pad FROM sample ORDER BY id"):
        digest = hashlib.sha256(str(pad).encode("utf-8")).hexdigest()
        out.append([row_id, marker, digest])


def read_check(con: sqlite3.Connection, out: list[Any]) -> None:
    for row in con.execute("PRAGMA quick_check"):
        out.append(row[0])


def describe(step: str, error: Exception) -> dict[str, str]:
    name = getattr(error, "sqlite_errorname", None) or type(error).__name__
    return {"step": step, "name": name, "text": str(error)}


def main() -> None:
    path, mode = Path(sys.argv[1]), sys.argv[2]
    # as_uri() escapes characters such as '#' and '%' that have a meaning in URIs.
    uri = f"{path.absolute().as_uri()}?{MODES[mode]}"
    outcome: dict[str, Any] = {"schema": None, "rows": None, "quick_check": None, "errors": []}
    steps: list[tuple[str, Callable[[sqlite3.Connection, list[Any]], None]]] = [
        ("schema", read_schema),
        ("rows", read_rows),
        ("quick_check", read_check),
    ]
    try:
        con = sqlite3.connect(uri, uri=True, isolation_level=None)
    except sqlite3.Error as error:
        outcome["errors"].append(describe("open", error))
    else:
        con.text_factory = decode
        for name, step in steps:
            values: list[Any] = []
            try:
                step(con, values)
            except sqlite3.Error as error:
                outcome["errors"].append(describe(name, error))
                outcome[name] = values or None
            else:
                outcome[name] = values
        try:
            con.close()
        except sqlite3.Error as error:
            outcome["errors"].append(describe("close", error))
    print(json.dumps(outcome))


if __name__ == "__main__":
    main()
