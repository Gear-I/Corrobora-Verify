"""Procedure P from the EXP-001 protocol, section 2."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from common import (
    DB_NAME,
    ExperimentError,
    Row,
    content_only,
    copy_set,
    describe_changes,
    error_names,
    folder_state,
    header_says_wal,
    inspect_wal,
    open_in_fresh_process,
    read_cleanly,
    set_read_only,
)


def compare_views(current: list[Row] | None, main: list[Row] | None) -> dict[str, list[Any]]:
    now = {row[0]: row for row in current or []}
    old = {row[0]: row for row in main or []}
    return {
        "only_in_current": [now[k] for k in sorted(now.keys() - old.keys())],
        "only_in_main_file": [old[k] for k in sorted(old.keys() - now.keys())],
        "different": [[now[k], old[k]] for k in sorted(now.keys() & old.keys()) if now[k] != old[k]],
    }


def open_analysis_copy(reference: Path, folder: Path, mode: str, read_only: bool) -> dict[str, Any]:
    copy_set(reference, folder)
    if read_only:
        set_read_only(folder, True)
    try:
        opened = open_in_fresh_process(folder, mode)
    finally:
        if read_only:
            set_read_only(folder, False)
    opened["copy"] = folder.name
    return opened


def run_procedure(source: Path, run_folder: Path, condition: str) -> dict[str, Any]:
    """Apply Procedure P to one case and return everything that was observed."""
    run_folder.mkdir(parents=True, exist_ok=False)
    analysis_read_only = condition == "analysis_read_only"

    # Step 1: source -> reference copy, with the source hashed before and after.
    source_before = folder_state(source)
    reference = run_folder / "reference"
    copy_set(source, reference)
    if describe_changes(source_before, folder_state(source)):
        raise ExperimentError(f"Source changed while it was copied: {source}")
    if condition == "reference_read_only":
        set_read_only(reference, True)
    reference_before = folder_state(reference)
    if content_only(reference_before) != content_only(source_before):
        raise ExperimentError(f"Reference copy does not match its source: {source}")

    # Step 2: what was supplied, read as bytes only.
    wal = inspect_wal(reference / (DB_NAME + "-wal"))
    says_wal = header_says_wal(reference / DB_NAME)

    # Steps 3 and 4: current view.
    opens = [open_analysis_copy(reference, run_folder / "a-ro", "ro", analysis_read_only)]
    rolled_back = False
    if "SQLITE_READONLY_ROLLBACK" in error_names(opens[0]):
        opens.append(open_analysis_copy(reference, run_folder / "a-rw", "rw", analysis_read_only))
        rolled_back = read_cleanly(opens[-1])
    current = opens[-1]

    # Step 5: main-file view.
    main = open_analysis_copy(reference, run_folder / "b-immutable", "immutable", analysis_read_only)
    opens.append(main)

    # Step 6: compare the views. Step 7 (file changes) is recorded with each open.
    current_rows, main_rows = current["outcome"]["rows"], main["outcome"]["rows"]
    warnings = []
    if says_wal and not wal["present"]:
        warnings.append("W1")
    if current_rows != main_rows:
        warnings.append("W2")
    if wal["unusable_frames"]:
        warnings.append("W3")
    if rolled_back:
        warnings.append("W4")
    if not read_cleanly(current) or not read_cleanly(main):
        warnings.append("W5")

    # Step 8: the source and the reference copy must be untouched.
    source_changes = describe_changes(source_before, folder_state(source))
    reference_changes = describe_changes(reference_before, folder_state(reference))
    if condition == "reference_read_only":
        set_read_only(reference, False)

    return {
        "header_says_wal": says_wal,
        "wal": wal,
        "journal_rolled_back": rolled_back,
        "current_rows": current_rows,
        "current_clean": read_cleanly(current),
        "main_rows": main_rows,
        "main_clean": read_cleanly(main),
        "view_differences": compare_views(current_rows, main_rows),
        "warnings": warnings,
        "source_changes": source_changes,
        "reference_changes": reference_changes,
        "opens": opens,
    }
