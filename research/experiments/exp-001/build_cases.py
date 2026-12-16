"""Build the fabricated databases S01-S12 and check them without using SQLite to read them.

Expected rows come from the writer's script (`apply_ops`), never from the database.
Called by run_experiment.py.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from common import (
    DB_NAME,
    ExperimentError,
    Row,
    apply_ops,
    folder_state,
    header_says_wal,
    inspect_wal,
    run_script,
    sha256_file,
    write_json,
)

Op = list[Any]
Transaction = list[Op]


def marker(kind: str, number: int) -> str:
    return f"EXP001-{kind}-{number:04d}"


def inserts(kind: str, first: int, last: int) -> Transaction:
    return [["insert", n, marker(kind, n)] for n in range(first, last + 1)]


BASE = [inserts("ROW", 1, 40)]
WAL_CHANGES: list[Transaction] = [
    inserts("ROW", 41, 43),
    [["update", 5, marker("UPD", 5)], ["delete", 3]],
    inserts("ROW", 44, 46),
]
LATER_CHANGES = [inserts("ROW", 47, 49)]
FOREIGN_BASE = [inserts("FOR", 1, 40)]
FOREIGN_CHANGES = [[["update", n, marker("FUP", n)] for n in range(1, 11)], inserts("FOR", 41, 44)]
BIG_BASE = [inserts("ROW", 1, 200)]


class Builder:
    def __init__(self, work: Path) -> None:
        self.build = work / "build"
        self.cases = work / "cases"
        self.build.mkdir()
        self.cases.mkdir()
        self.manifest: dict[str, Any] = {}
        self.checks: list[dict[str, Any]] = []
        self.stage_count = 0

    # ------------------------------------------------------------ primitives

    def write_stage(
        self,
        folder: Path,
        transactions: list[Transaction],
        *,
        create: str | None = None,
        checkpoint: bool = False,
        uncommitted: Transaction | None = None,
        small_cache: bool = False,
        close: bool = False,
    ) -> None:
        self.stage_count += 1
        spec_path = self.build / f"stage-{self.stage_count:02d}.json"
        write_json(
            spec_path,
            {
                "db": str(folder / DB_NAME),
                "create": create is not None,
                "journal_mode": create,
                "transactions": transactions,
                "checkpoint": checkpoint,
                "uncommitted": uncommitted or [],
                "small_cache": small_cache,
                "close": close,
            },
        )
        done = run_script("writer.py", str(spec_path))
        if done.returncode != 0 or "WRITER-DONE" not in done.stdout:
            raise ExperimentError(f"Writer failed for {folder.name}: {done.stderr[-2000:]}")

    def new_folder(self, name: str) -> Path:
        folder = self.build / name
        folder.mkdir()
        return folder

    def check(self, case: str, text: str, passed: bool) -> None:
        self.checks.append({"case": case, "check": text, "passed": passed})

    def add_case(
        self,
        case: str,
        files: dict[str, Path],
        *,
        truth: list[Row] | None,
        main_view: list[Row] | None,
        predicted: list[Row] | None,
        warnings: list[str] | None,
        note: str,
    ) -> Path:
        """Create a case folder.

        `truth` is the real last committed state. `main_view` is the main file's content
        where the script determines it. `predicted` is the protocol's prediction for the
        current view; None means no prediction.
        """
        folder = self.cases / case
        folder.mkdir()
        for suffix, source in files.items():
            shutil.copyfile(source, folder / (DB_NAME + suffix))
        self.manifest[case] = {
            "note": note,
            "truth": truth,
            "main_view": main_view,
            "predicted_current": predicted,
            "predicted_warnings": warnings,
            "files": folder_state(folder),
        }
        return folder

    # ----------------------------------------------------------------- cases

    def wal_set(self, name: str) -> tuple[Path, str]:
        """Checkpointed baseline, then committed changes that exist only in the WAL."""
        folder = self.new_folder(name)
        self.write_stage(folder, BASE, create="wal", checkpoint=True)
        baseline = sha256_file(folder / DB_NAME)
        self.write_stage(folder, WAL_CHANGES)
        return folder, baseline

    def check_wal_only(self, case: str, folder: Path, baseline: str, markers: list[str]) -> None:
        main = (folder / DB_NAME).read_bytes()
        wal = (folder / (DB_NAME + "-wal")).read_bytes()
        self.check(case, "main file still has its baseline hash", sha256_file(folder / DB_NAME) == baseline)
        self.check(
            case,
            "WAL-only markers are in the WAL and not in the main file",
            all(m.encode() in wal and m.encode() not in main for m in markers),
        )

    def build_wal_cases(self) -> None:
        base = apply_ops([], BASE)
        final = apply_ops(base, WAL_CHANGES)
        wal_markers = [op[2] for tx in WAL_CHANGES for op in tx if op[0] != "delete"]

        # S01: closed cleanly, so SQLite removes the sidecar files itself.
        clean = self.new_folder("s01")
        self.write_stage(clean, BASE + WAL_CHANGES, create="wal", close=True)
        self.check("S01", "no sidecar files remain", [p.name for p in clean.iterdir()] == [DB_NAME])
        self.check("S01", "header says WAL mode", header_says_wal(clean / DB_NAME) is True)
        self.add_case(
            "S01", {"": clean / DB_NAME}, truth=final, main_view=final, predicted=final,
            warnings=["W1"], note="WAL mode, closed cleanly",
        )

        # S02-S04: the same database with different sidecar files supplied.
        live, baseline = self.wal_set("s02")
        db, wal, shm = live / DB_NAME, live / (DB_NAME + "-wal"), live / (DB_NAME + "-shm")
        self.check_wal_only("S02-S04", live, baseline, wal_markers)
        info = inspect_wal(wal)
        self.check("S02", "WAL holds at least three commits and no unusable frames",
                   len(info["commit_frames"]) >= 3 and info["unusable_frames"] == 0)
        self.add_case(
            "S02", {"": db, "-wal": wal, "-shm": shm}, truth=final, main_view=base, predicted=final,
            warnings=["W2"], note="Changes not yet checkpointed",
        )
        self.add_case(
            "S03", {"": db, "-wal": wal}, truth=final, main_view=base, predicted=final,
            warnings=["W2"], note="As S02 without -shm",
        )
        self.add_case(
            "S04", {"": db}, truth=final, main_view=base, predicted=base,
            warnings=["W1"], note="As S02 with the WAL lost; old state expected",
        )

        # S05: a full checkpoint leaves an empty WAL file behind.
        empty = self.new_folder("s05")
        self.write_stage(empty, BASE, create="wal", checkpoint=True)
        empty_wal = empty / (DB_NAME + "-wal")
        self.check("S05", "WAL file exists and is empty", empty_wal.exists() and empty_wal.stat().st_size == 0)
        self.add_case(
            "S05",
            {"": empty / DB_NAME, "-wal": empty_wal, "-shm": empty / (DB_NAME + "-shm")},
            truth=base, main_view=base, predicted=base, warnings=[], note="Empty WAL",
        )

        self.build_damaged_wal(db, wal, shm, info, base, final)
        self.build_foreign_wal(clean / DB_NAME, final)
        self.build_uncommitted_wal(base)
        self.build_stale_shm(base, final)

    def build_damaged_wal(
        self, db: Path, wal: Path, shm: Path, info: dict[str, Any], base: list[Row], final: list[Row]
    ) -> None:
        """S06: change one byte of a marker inside the last committed transaction."""
        data = bytearray(wal.read_bytes())
        frame_size = 24 + info["page_size"]
        start = 32 + info["commit_frames"][-2] * frame_size
        position = data.find(marker("ROW", 46).encode(), start)
        if position < 0:
            raise ExperimentError("S06: marker not found in the last transaction")
        data[position + 7] ^= 0x01  # One character of the marker; still printable text.
        damaged = self.build / "s06-wal"
        damaged.write_bytes(bytes(data))
        after = inspect_wal(damaged)
        self.check("S06", "damage invalidates only the last commit",
                   after["commit_frames"] == info["commit_frames"][:-1])
        for case, files in (
            ("S06a", {"": db, "-wal": damaged, "-shm": shm}),
            ("S06b", {"": db, "-wal": damaged}),
        ):
            self.add_case(
                case, files, truth=final, main_view=base, predicted=None, warnings=["W3"],
                note="One byte changed in the last committed transaction"
                + (", with -shm" if case == "S06a" else ", without -shm"),
            )

    def build_foreign_wal(self, clean_db: Path, final: list[Row]) -> None:
        """S07: a complete database beside a WAL that belongs to a different one."""
        foreign = self.new_folder("s07-foreign")
        self.write_stage(foreign, FOREIGN_BASE, create="wal", checkpoint=True)
        self.write_stage(foreign, FOREIGN_CHANGES)
        wal = foreign / (DB_NAME + "-wal")
        info = inspect_wal(wal)
        self.check("S07", "foreign WAL is valid in itself",
                   info["last_commit_frame"] > 0 and info["unusable_frames"] == 0)
        self.check("S07", "page sizes match",
                   int.from_bytes(clean_db.read_bytes()[16:18], "big") == info["page_size"])
        self.add_case(
            "S07", {"": clean_db, "-wal": wal}, truth=final, main_view=final, predicted=None,
            warnings=None, note="WAL from a different database",
        )

    def build_uncommitted_wal(self, base: list[Row]) -> None:
        """S10: one committed change, then a transaction that never committed."""
        folder = self.new_folder("s10")
        self.write_stage(folder, BASE, create="wal", checkpoint=True)
        baseline = sha256_file(folder / DB_NAME)
        committed = [inserts("ROW", 41, 43)]
        self.write_stage(folder, committed, uncommitted=inserts("UNC", 100, 399), small_cache=True)
        wal = folder / (DB_NAME + "-wal")
        self.check_wal_only("S10", folder, baseline, [marker("ROW", 41)])
        info = inspect_wal(wal)
        # SQLite may rewrite frames inside an open transaction and fix their checksums only at
        # commit, so this counts all frames after the last commit, not only valid ones.
        self.check("S10", "further frames follow the last commit",
                   info["last_commit_frame"] > 0 and info["unusable_frames"] > 0)
        self.check("S10", "uncommitted markers are in the WAL", b"EXP001-UNC-" in wal.read_bytes())
        truth = apply_ops(base, committed)
        self.add_case(
            "S10", {"": folder / DB_NAME, "-wal": wal}, truth=truth, main_view=base, predicted=truth,
            warnings=["W2", "W3"], note="WAL ends with an uncommitted transaction",
        )

    def build_stale_shm(self, base: list[Row], final: list[Row]) -> None:
        """S11: the -shm file is older than the WAL."""
        folder, baseline = self.wal_set("s11")
        shm, wal = folder / (DB_NAME + "-shm"), folder / (DB_NAME + "-wal")
        old_shm = self.build / "s11-old-shm"
        shutil.copyfile(shm, old_shm)
        commits_before = len(inspect_wal(wal)["commit_frames"])
        self.write_stage(folder, LATER_CHANGES)
        self.check("S11", "main file still has its baseline hash", sha256_file(folder / DB_NAME) == baseline)
        self.check("S11", "the WAL gained a commit after the -shm was copied",
                   len(inspect_wal(wal)["commit_frames"]) > commits_before)
        self.check("S11", "old and new -shm differ", sha256_file(old_shm) != sha256_file(shm))
        truth = apply_ops(final, LATER_CHANGES)
        self.add_case(
            "S11", {"": folder / DB_NAME, "-wal": wal, "-shm": old_shm}, truth=truth, main_view=base,
            predicted=truth, warnings=["W2"], note="-shm older than the WAL",
        )

    def build_journal_cases(self) -> None:
        # S08: rollback-journal mode, closed cleanly.
        rows = apply_ops([], BIG_BASE)
        clean = self.new_folder("s08")
        self.write_stage(clean, BIG_BASE, create="delete", close=True)
        self.check("S08", "no sidecar files remain", [p.name for p in clean.iterdir()] == [DB_NAME])
        self.check("S08", "header does not say WAL mode", header_says_wal(clean / DB_NAME) is False)
        self.add_case(
            "S08", {"": clean / DB_NAME}, truth=rows, main_view=rows, predicted=rows,
            warnings=[], note="Rollback-journal mode, closed cleanly",
        )

        # S09: writer killed after changed pages reached the main file.
        hot = self.new_folder("s09")
        self.write_stage(hot, BIG_BASE, create="delete", close=True)
        baseline = sha256_file(hot / DB_NAME)
        self.write_stage(
            hot, [], uncommitted=[["update", n, marker("UNC", n)] for n in range(1, 201)], small_cache=True
        )
        journal = hot / (DB_NAME + "-journal")
        header = journal.read_bytes()[:28] if journal.exists() else b""
        self.check("S09", "journal is larger than 512 bytes with a non-zero header",
                   journal.exists() and journal.stat().st_size > 512 and any(header))
        self.check("S09", "main file holds uncommitted data",
                   sha256_file(hot / DB_NAME) != baseline
                   and b"EXP001-UNC-" in (hot / DB_NAME).read_bytes())
        files = {"": hot / DB_NAME}
        if journal.exists():
            files["-journal"] = journal
        self.add_case(
            "S09", files, truth=rows, main_view=None, predicted=rows,
            warnings=["W2", "W4"], note="Hot rollback journal",
        )

        # S12: files that cannot be read reliably.
        data = (clean / DB_NAME).read_bytes()
        short = self.build / "s12-short"
        short.write_bytes(data[: len(data) // 2 + 100])
        self.add_case(
            "S12a", {"": short}, truth=rows, main_view=None, predicted=None,
            warnings=["W5"], note="Database cut short",
        )
        text = self.build / "s12-text"
        text.write_bytes(b"EXP001 fabricated file that is not a SQLite database.\n" * 200)
        self.add_case(
            "S12b", {"": text}, truth=None, main_view=None, predicted=None,
            warnings=["W5"], note="Not a SQLite file",
        )


def build_all(work: Path) -> dict[str, Any]:
    """Build every case. Stops if any check on the fabricated files fails."""
    builder = Builder(work)
    builder.build_wal_cases()
    builder.build_journal_cases()
    write_json(work / "results" / "fixture_checks.json", builder.checks)
    manifest = {case: builder.manifest[case] for case in sorted(builder.manifest)}
    write_json(work / "results" / "manifest.json", manifest)
    failed = [c for c in builder.checks if not c["passed"]]
    if failed:
        listing = "; ".join(f"{c['case']}: {c['check']}" for c in failed)
        raise ExperimentError(f"Fabricated database checks failed: {listing}")
    return manifest
