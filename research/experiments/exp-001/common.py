"""Shared helpers for EXP-001. Standard library only. Research code, not application code."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import stat
import struct
import subprocess
import sys
from pathlib import Path
from typing import Any

DB_NAME = "sample.db"
SIDECARS = ("-wal", "-shm", "-journal")
SCRIPT_DIR = Path(__file__).resolve().parent
OPEN_TIMEOUT_SECONDS = 120

# Query strings for each way of opening a database.
MODES = {
    "ro": "mode=ro",
    "immutable": "mode=ro&immutable=1",
    "rw": "mode=rw",
}

REPEATS = 3
CONDITION_CASES = ("S02", "S03", "S09")
# Folder names for the path conditions. "%25" would turn into "%" if decoded twice.
CONDITIONS = {
    "special_text": "späce Ünicode 測試",
    "uri_characters": "a#b 100%25 c",
    "reference_read_only": "ref-ro",
    "analysis_read_only": "ana-ro",
}

Row = list[Any]  # [id, marker, sha256 of the padding text]
FileStates = dict[str, dict[str, Any]]


class ExperimentError(Exception):
    """The experiment cannot continue safely."""


# --------------------------------------------------------------------- files


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def folder_state(folder: Path) -> FileStates:
    """Name, size, SHA-256 and modification time of every file in a folder."""
    states: FileStates = {}
    for path in sorted(folder.iterdir()):
        if not path.is_file():
            raise ExperimentError(f"Unexpected item in {folder}: {path.name}")
        info = path.stat()
        states[path.name] = {
            "size": info.st_size,
            "sha256": sha256_file(path),
            "mtime_ns": info.st_mtime_ns,
        }
    return states


def content_only(states: FileStates) -> dict[str, tuple[int, str]]:
    """File states without times, for comparing a copy with its source."""
    return {name: (s["size"], s["sha256"]) for name, s in states.items()}


def describe_changes(before: FileStates, after: FileStates) -> list[str]:
    changes = []
    for name in sorted(set(before) | set(after)):
        if name not in before:
            changes.append(f"created {name}")
        elif name not in after:
            changes.append(f"deleted {name}")
        elif before[name]["sha256"] != after[name]["sha256"]:
            changes.append(f"content changed {name}")
        elif before[name] != after[name]:
            changes.append(f"metadata changed {name}")
    return changes


def copy_set(source: Path, target: Path) -> FileStates:
    """Copy every file to a new folder and verify each copy by SHA-256."""
    target.mkdir(parents=True, exist_ok=False)
    expected = folder_state(source)
    for name in expected:
        shutil.copyfile(source / name, target / name)
    copied = folder_state(target)
    if content_only(copied) != content_only(expected):
        raise ExperimentError(f"Copy verification failed: {source} -> {target}")
    return copied


def set_read_only(folder: Path, read_only: bool) -> None:
    """Mark a folder and its files read-only, or undo that.

    On Windows only the files are affected: the read-only attribute on a folder
    does not stop new files from being created in it.
    """
    file_mode = stat.S_IREAD if read_only else stat.S_IREAD | stat.S_IWRITE
    folder_mode = 0o555 if read_only else 0o755
    if not read_only and os.name != "nt":
        folder.chmod(folder_mode)
    for path in folder.iterdir():
        path.chmod(file_mode)
    if read_only and os.name != "nt":
        folder.chmod(folder_mode)


# ------------------------------------------------------------- fabricated rows


def padding(marker: str) -> str:
    """Filler that repeats the marker, so that rows spread over several pages."""
    return ((marker + "|") * 60)[:900]


def make_row(row_id: int, marker: str) -> Row:
    return [row_id, marker, hashlib.sha256(padding(marker).encode("utf-8")).hexdigest()]


def apply_ops(rows: list[Row], transactions: list[list[list[Any]]]) -> list[Row]:
    """Work out the expected rows from the writer's script, without using SQLite."""
    table = {row[0]: row for row in rows}
    for transaction in transactions:
        for op in transaction:
            kind, row_id = op[0], op[1]
            if kind == "insert":
                if row_id in table:
                    raise ExperimentError(f"Script error: row {row_id} already exists")
                table[row_id] = make_row(row_id, op[2])
            elif kind == "update":
                if row_id not in table:
                    raise ExperimentError(f"Script error: row {row_id} does not exist")
                table[row_id] = make_row(row_id, op[2])
            elif kind == "delete":
                del table[row_id]
            else:
                raise ExperimentError(f"Script error: unknown operation {kind}")
    return [table[key] for key in sorted(table)]


# --------------------------------------------------- byte-level file inspection
# These functions follow https://www.sqlite.org/fileformat2.html and do not use
# the SQLite library.


def header_says_wal(db_path: Path) -> bool | None:
    """True if the header selects WAL mode, None if this is not a SQLite header."""
    with db_path.open("rb") as handle:
        header = handle.read(100)
    if len(header) < 100 or not header.startswith(b"SQLite format 3\x00"):
        return None
    return header[18] == 2 and header[19] == 2


def _wal_checksum(data: bytes, order: str, s0: int, s1: int) -> tuple[int, int]:
    words = struct.unpack(f"{order}{len(data) // 4}I", data)
    for i in range(0, len(words), 2):
        s0 = (s0 + words[i] + s1) & 0xFFFFFFFF
        s1 = (s1 + words[i + 1] + s0) & 0xFFFFFFFF
    return s0, s1


def inspect_wal(wal_path: Path) -> dict[str, Any]:
    """Check WAL frame salts and checksums.

    `last_commit_frame` is the last frame a reader following the documented rules
    may use. `unusable_frames` counts whole or partial frames after it.
    """
    result: dict[str, Any] = {
        "present": wal_path.exists(),
        "size": 0,
        "header_valid": None,
        "page_size": None,
        "total_frames": 0,
        "valid_frames": 0,
        "commit_frames": [],
        "last_commit_frame": 0,
        "unusable_frames": 0,
    }
    if not result["present"]:
        return result
    data = wal_path.read_bytes()
    result["size"] = len(data)
    if not data:
        return result

    result["header_valid"] = False
    result["unusable_frames"] = 1  # Replaced below if the header can be read.
    if len(data) < 32:
        return result
    magic, _version, page_size, _seq, salt1, salt2, c1, c2 = struct.unpack(">8I", data[:32])
    if magic not in (0x377F0682, 0x377F0683):
        return result
    if not 512 <= page_size <= 65536 or page_size & (page_size - 1):
        return result
    order = ">" if magic == 0x377F0683 else "<"
    s0, s1 = _wal_checksum(data[:24], order, 0, 0)
    if (s0, s1) != (c1, c2):
        return result

    frame_size = 24 + page_size
    total, remainder = divmod(len(data) - 32, frame_size)
    valid = 0
    commits: list[int] = []
    for index in range(total):
        start = 32 + index * frame_size
        head = data[start : start + 24]
        _page, commit_size, f_salt1, f_salt2, f_c1, f_c2 = struct.unpack(">6I", head)
        if (f_salt1, f_salt2) != (salt1, salt2):
            break
        s0, s1 = _wal_checksum(head[:8], order, s0, s1)
        s0, s1 = _wal_checksum(data[start + 24 : start + frame_size], order, s0, s1)
        if (s0, s1) != (f_c1, f_c2):
            break
        valid = index + 1
        if commit_size:
            commits.append(valid)
    last_commit = commits[-1] if commits else 0
    result.update(
        header_valid=True,
        page_size=page_size,
        total_frames=total,
        valid_frames=valid,
        commit_frames=commits,
        last_commit_frame=last_commit,
        unusable_frames=total - last_commit + (1 if remainder else 0),
    )
    return result


# ---------------------------------------------------------------- subprocesses


def run_script(name: str, *args: str) -> subprocess.CompletedProcess[str]:
    """Run one of the EXP-001 scripts in a fresh Python process."""
    command = [sys.executable, "-B", "-E", "-s", str(SCRIPT_DIR / name), *args]
    return subprocess.run(  # noqa: S603 - fixed interpreter and script paths
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="backslashreplace",
        timeout=OPEN_TIMEOUT_SECONDS,
        check=False,
    )


def open_in_fresh_process(folder: Path, mode: str) -> dict[str, Any]:
    """Open and read the database in a folder, recording what happened to the files."""
    before = folder_state(folder)
    try:
        done = run_script("open_once.py", str(folder / DB_NAME), mode)
    except subprocess.TimeoutExpired:
        outcome = crashed_outcome(f"timed out after {OPEN_TIMEOUT_SECONDS} s")
    else:
        try:
            outcome = json.loads(done.stdout)
        except json.JSONDecodeError:
            outcome = crashed_outcome(f"exit code {done.returncode}: {done.stderr[-2000:]}")
    after = folder_state(folder)
    return {
        "mode": mode,
        "outcome": outcome,
        "files_before": before,
        "files_after": after,
        "file_changes": describe_changes(before, after),
    }


def crashed_outcome(text: str) -> dict[str, Any]:
    return {
        "schema": None,
        "rows": None,
        "quick_check": None,
        "errors": [{"step": "process", "name": "PROCESS_FAILED", "text": text}],
    }


def error_names(opened: dict[str, Any]) -> list[str]:
    return [error["name"] for error in opened["outcome"]["errors"]]


def read_cleanly(opened: dict[str, Any]) -> bool:
    outcome = opened["outcome"]
    return not outcome["errors"] and outcome["quick_check"] == ["ok"]


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
