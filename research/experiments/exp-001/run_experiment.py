"""Run EXP-001 in one environment.

Usage: run_experiment.py --work NEW_FOLDER --label E1-py311 --operator NAME_OR_HANDLE \
           --file-system NTFS

Creates fabricated databases, opens disposable copies of them, and records raw results.
Draws no conclusions: evaluate.py does that.

Exit codes: 0 completed, 2 could not complete, 3 stopped because a source or reference
file changed.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import sqlite3
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, TextIO

sys.dont_write_bytecode = True  # Before local imports: keeps caches out of the repository.

from build_cases import build_all  # noqa: E402
from common import (  # noqa: E402
    CONDITION_CASES,
    CONDITIONS,
    MODES,
    REPEATS,
    SCRIPT_DIR,
    ExperimentError,
    copy_set,
    describe_changes,
    folder_state,
    open_in_fresh_process,
    sha256_file,
    write_json,
)
from procedure_p import run_procedure  # noqa: E402


class IntegrityFailure(Exception):
    """A source or reference file changed. The protocol says to stop."""


def now() -> str:
    return datetime.now(UTC).isoformat()


def script_state() -> dict[str, str]:
    """Everything in the script folder except Python's caches, which do no harm."""
    return {
        p.name: sha256_file(p) if p.is_file() else "folder"
        for p in sorted(SCRIPT_DIR.iterdir())
        if p.name != "__pycache__"
    }


def environment(label: str, operator: str, file_system: str) -> dict[str, Any]:
    con = sqlite3.connect(":memory:")
    options = [row[0] for row in con.execute("PRAGMA compile_options")]
    con.close()
    return {
        "label": label,
        "operator": operator,
        "started": now(),
        "system": platform.system(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "python_build": sys.version,
        "sqlite": sqlite3.sqlite_version,
        "sqlite_compile_options": options,
        "file_system": file_system,
        "script_sha256": {p.name: sha256_file(p) for p in sorted(SCRIPT_DIR.glob("*.py"))},
    }


class Runner:
    def __init__(self, work: Path, log: TextIO, label: str) -> None:
        self.work = work
        self.log = log
        self.label = label
        self.count = 0

    def record(self, entry: dict[str, Any]) -> None:
        self.log.write(json.dumps({"environment": self.label, "time": now(), **entry}, sort_keys=True) + "\n")
        self.log.flush()

    def next_id(self) -> str:
        self.count += 1
        return f"r{self.count:04d}"

    def procedure(self, case: str, condition: str, repeat: int) -> None:
        run_id = self.next_id()
        name = run_id if condition == "plain" else f"{run_id} {CONDITIONS[condition]}"
        result = run_procedure(self.work / "cases" / case, self.work / "runs" / name, condition)
        common = {"run_id": run_id, "case": case, "condition": condition, "repeat": repeat}
        for opened in result.pop("opens"):
            self.record({"kind": "procedure_open", **common, **opened})
        self.record({"kind": "procedure", **common, **result})
        changed = result["source_changes"] + result["reference_changes"]
        if changed:
            raise IntegrityFailure(f"{run_id} {case} {condition}: {changed}")

    def single(self, case: str, mode: str, repeat: int) -> None:
        run_id = self.next_id()
        source = self.work / "cases" / case
        before = folder_state(source)
        folder = self.work / "runs" / run_id
        copy_set(source, folder)
        opened = open_in_fresh_process(folder, mode)
        changes = describe_changes(before, folder_state(source))
        self.record(
            {
                "kind": "single",
                "run_id": run_id,
                "case": case,
                "condition": "plain",
                "repeat": repeat,
                "source_changes": changes,
                **opened,
            }
        )
        if changes:
            raise IntegrityFailure(f"{run_id} {case} {mode}: {changes}")


def prepare_work_folder(work: Path) -> None:
    repository = SCRIPT_DIR.parents[2]
    if work == repository or repository in work.parents:
        raise ExperimentError("The work folder must be outside the repository.")
    if work.exists() and any(work.iterdir()):
        raise ExperimentError(f"The work folder is not empty: {work}")
    work.mkdir(parents=True, exist_ok=True)
    (work / "results").mkdir()
    (work / "runs").mkdir()


def run(work: Path, label: str, operator: str, file_system: str) -> None:
    results = work / "results"
    write_json(results / "environment.json", environment(label, operator, file_system))
    scripts_before = script_state()

    print("Building fabricated databases ...", flush=True)
    cases = list(build_all(work))

    with (results / "results.jsonl").open("w", encoding="utf-8", newline="\n") as log:
        runner = Runner(work, log, label)
        for case in cases:
            print(f"Testing {case} ...", flush=True)
            for repeat in range(1, REPEATS + 1):
                runner.procedure(case, "plain", repeat)
                for mode in MODES:
                    runner.single(case, mode, repeat)
        for condition in CONDITIONS:
            print(f"Testing path condition {condition} ...", flush=True)
            for case in CONDITION_CASES:
                for repeat in range(1, REPEATS + 1):
                    runner.procedure(case, condition, repeat)
        runner.record({"kind": "end", "runs": runner.count})

    if script_state() != scripts_before:
        raise ExperimentError("Files in the script folder changed during the run.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run EXP-001 in one environment.")
    parser.add_argument("--work", type=Path, required=True, help="new or empty folder outside the repository")
    parser.add_argument("--label", required=True, help="environment label, for example E1-py311")
    parser.add_argument("--operator", required=True, help="name or handle of the person running this")
    parser.add_argument("--file-system", required=True, help="file system of the work folder, for example NTFS")
    args = parser.parse_args()
    get_user = getattr(os, "geteuid", None)
    if get_user is not None and get_user() == 0:
        print("Do not run as root: root ignores read-only permissions.", file=sys.stderr)
        return 2

    work = args.work.resolve()
    code = 0
    prepared = False  # A folder that was refused must be left exactly as it was.
    try:
        prepare_work_folder(work)
        prepared = True
        run(work, args.label, args.operator, args.file_system)
    except IntegrityFailure as error:
        print(f"STOPPED, a protected file changed: {error}", file=sys.stderr)
        code = 3
    except (ExperimentError, OSError, subprocess.SubprocessError) as error:
        print(f"NOT COMPLETED: {error}", file=sys.stderr)
        code = 2

    log = work / "results" / "results.jsonl"
    if prepared and log.exists():
        digest = sha256_file(log)
        (work / "results" / "results.sha256").write_text(f"{digest}  results.jsonl\n", encoding="utf-8")
        print(f"Results: {log}\nSHA-256: {digest}")
    return code


if __name__ == "__main__":
    sys.exit(main())
