"""Compare EXP-001 results with the hypotheses fixed in the protocol.

Usage: evaluate.py RESULTS_FOLDER [RESULTS_FOLDER ...]

Give the `results` folder of every environment. Reads only; writes nothing.

Exit codes: 0 supported, 1 refuted or needs review, 2 inconclusive.
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True  # Before local imports: keeps caches out of the repository.

from common import (  # noqa: E402
    CONDITION_CASES,
    CONDITIONS,
    MODES,
    REPEATS,
    error_names,
    read_cleanly,
    sha256_file,
)

CASES = ("S01", "S02", "S03", "S04", "S05", "S06a", "S06b", "S07", "S08", "S09", "S10", "S11", "S12a", "S12b")

# Undamaged databases for which H2 predicts the last committed state.
H2_CASES = ("S01", "S02", "S03", "S05", "S08", "S10", "S11")
# Warnings that tell the reader the current view may be incomplete or wrong.
# W2 (views differ) and W4 (journal rolled back) are normal for healthy data.
SUFFICIENT_WARNINGS = {"W1", "W3", "W5"}
HYPOTHESES = ("H1", "H2", "H3", "H4", "H5", "H6")


class Evaluation:
    def __init__(self) -> None:
        self.failures: dict[str, list[str]] = {h: [] for h in HYPOTHESES}
        self.checked: dict[str, int] = {h: 0 for h in HYPOTHESES}
        self.incomplete: list[str] = []
        self.notes: list[str] = []

    def test(self, hypothesis: str, passed: bool, text: str) -> None:
        self.checked[hypothesis] += 1
        if not passed:
            self.failures[hypothesis].append(text)


def load(folder: Path, ev: Evaluation) -> dict[str, Any]:
    environment = json.loads((folder / "environment.json").read_text(encoding="utf-8"))
    label = environment["label"]
    log = folder / "results.jsonl"
    recorded = (folder / "results.sha256").read_text(encoding="utf-8").split()[0]
    if sha256_file(log) != recorded:
        ev.incomplete.append(f"{label}: results.jsonl does not match its recorded SHA-256")
    entries = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    if not entries or entries[-1]["kind"] != "end":
        ev.incomplete.append(f"{label}: the run did not finish")
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if sorted(manifest) != sorted(CASES):
        raise ValueError(f"{label}: manifest.json does not list exactly the protocol's cases")
    return {"environment": environment, "label": label, "entries": entries, "manifest": manifest}


def check_procedure(entry: dict[str, Any], case: dict[str, Any], where: str, ev: Evaluation) -> None:
    name, rows, warnings = entry["case"], entry["current_rows"], entry["warnings"]
    correct = case["truth"] is not None and rows == case["truth"] and entry["current_clean"]
    protected = entry["source_changes"] + entry["reference_changes"]
    ev.test("H1", not protected, f"{where}: {protected}")
    ev.test("H5", correct or bool(SUFFICIENT_WARNINGS & set(warnings)),
            f"{where}: wrong or incomplete result, warnings {warnings}")
    # A clear failure is acceptable when the analysis folder is read-only.
    if entry["condition"] != "analysis_read_only":
        if name in H2_CASES:
            ev.test("H2", correct, f"{where}: current view differs from the last committed state")
        if name == "S09":
            ev.test("H4", correct and "W4" in warnings, f"{where}: rollback did not give the last committed state")
    if entry["condition"] == "plain":
        predicted = case["predicted_current"]
        if predicted is not None and rows != predicted:
            ev.notes.append(f"{where}: rows differ from the prediction")
        if case["predicted_warnings"] is not None and warnings != case["predicted_warnings"]:
            ev.notes.append(f"{where}: predicted warnings {case['predicted_warnings']}, got {warnings}")


def expected_runs() -> Counter[tuple[str, str, str, str, int]]:
    """Every result the protocol requires, as (kind, case, mode, condition, repeat)."""
    procedures = [(case, "plain") for case in CASES]
    procedures += [(case, condition) for condition in CONDITIONS for case in CONDITION_CASES]
    expected: Counter[tuple[str, str, str, str, int]] = Counter()
    for repeat in range(1, REPEATS + 1):
        for case, condition in procedures:
            expected["procedure", case, "P", condition, repeat] += 1
            for mode in ("ro", "immutable"):
                expected["procedure_open", case, mode, condition, repeat] += 1
        for case in CASES:
            for mode in MODES:
                expected["single", case, mode, "plain", repeat] += 1
    return expected


def check_coverage(data: dict[str, Any], ev: Evaluation) -> None:
    found = Counter(
        (e["kind"], e["case"], e.get("mode", "P"), e["condition"], e["repeat"])
        for e in data["entries"]
        # Procedure P opens with mode=rw only when a journal has to be rolled back.
        if e["kind"] != "end" and not (e["kind"] == "procedure_open" and e["mode"] == "rw")
    )
    expected = expected_runs()
    for title, difference in (("missing", expected - found), ("unexpected or repeated", found - expected)):
        if difference:
            examples = "; ".join(" ".join(map(str, key)) for key in sorted(difference)[:3])
            ev.incomplete.append(f"{data['label']}: {difference.total()} results {title}, for example {examples}")


def check_immutable(entry: dict[str, Any], case: dict[str, Any], where: str, ev: Evaluation) -> None:
    ev.test("H3", not entry["file_changes"], f"{where}: {entry['file_changes']}")
    if case["main_view"] is not None:
        ev.test("H3", entry["outcome"]["rows"] == case["main_view"],
                f"{where}: rows differ from the main file's content")


def check_single(entry: dict[str, Any], case: dict[str, Any], where: str, ev: Evaluation) -> None:
    name, mode, rows = entry["case"], entry["mode"], entry["outcome"]["rows"]
    ev.test("H1", not entry["source_changes"], f"{where}: {entry['source_changes']}")
    if mode == "immutable":
        check_immutable(entry, case, where, ev)
    elif mode == "ro":
        if name in H2_CASES:
            ev.test("H2", rows == case["truth"] and read_cleanly(entry), f"{where}: differs from the last commit")
        if name == "S09":
            ev.test("H4", bool(error_names(entry)), f"{where}: mode=ro succeeded on a hot journal")


def signature(entry: dict[str, Any]) -> str:
    """The part of a result that must agree between repeats and environments."""
    if entry["kind"] == "procedure":
        return json.dumps([entry["current_rows"], entry["warnings"]])
    return json.dumps([entry["outcome"]["rows"], error_names(entry)])


def check_environment(data: dict[str, Any], ev: Evaluation) -> dict[tuple[str, ...], str]:
    label = data["label"]
    check_coverage(data, ev)
    groups: dict[tuple[str, ...], set[str]] = defaultdict(set)
    control_changed: list[bool] = []
    for entry in data["entries"]:
        if entry["kind"] == "end":
            continue
        mode = entry.get("mode", "P")
        where = f"{label} {entry['run_id']} {entry['case']} {mode} {entry['condition']}"
        case = data["manifest"][entry["case"]]
        if entry["kind"] == "procedure_open":
            if mode == "immutable":
                check_immutable(entry, case, f"{where} (inside Procedure P)", ev)
            continue
        if entry["kind"] == "procedure":
            check_procedure(entry, case, where, ev)
        else:
            check_single(entry, case, where, ev)
            if entry["case"] == "S02" and mode == "rw":
                control_changed.append(bool(entry["file_changes"]))
        groups[(entry["kind"], entry["case"], mode, entry["condition"])].add(signature(entry))
    if not control_changed or not all(control_changed):
        ev.incomplete.append(f"{label}: control failed, mode=rw on S02 did not change files; the run is void")
    for key, values in groups.items():
        if len(values) > 1:
            ev.incomplete.append(f"{label}: repeats disagree for {' '.join(key)}")
    return {key: sorted(values)[0] for key, values in groups.items()}


def compare_environments(runs: list[dict[str, Any]], signatures: list[dict[tuple[str, ...], str]],
                         ev: Evaluation) -> None:
    versions: dict[str, set[str]] = defaultdict(set)
    for run in runs:
        env = run["environment"]
        versions[env["system"]].add(".".join(env["python"].split(".")[:2]))
    for system in ("Windows", "Linux"):
        found = versions.get(system, set())
        if "3.11" not in found or len(found) < 2:
            ev.incomplete.append(f"{system}: needs Python 3.11 and a newer version, found {sorted(found) or 'none'}")
    first = signatures[0]
    for run, other in zip(runs[1:], signatures[1:], strict=True):
        for key in sorted(first.keys() | other.keys()):
            # How much of an uncommitted change reached the S09 main file is not fixed.
            if key[1] == "S09" and key[2] == "immutable":
                continue
            # Folder permissions work differently on Windows and Linux.
            if key[3] == "analysis_read_only":
                continue
            ev.test("H6", first.get(key) == other.get(key),
                    f"{runs[0]['label']} and {run['label']} differ for {' '.join(key)}")


def report(ev: Evaluation) -> int:
    for hypothesis in HYPOTHESES:
        failures = ev.failures[hypothesis]
        if not ev.checked[hypothesis]:
            state = "NOT TESTED"
        else:
            state = f"{len(failures)} exceptions" if failures else "holds"
        print(f"{hypothesis}: {state} ({ev.checked[hypothesis]} checks)")
        for text in failures:
            print(f"    {text}")
    for title, lines in (("Incomplete or void", ev.incomplete), ("Differences from predictions", ev.notes)):
        print(f"\n{title}: {len(lines)}")
        for text in lines:
            print(f"    {text}")

    print("\nFabricated data only. This is not validation on real evidence.")
    if any(ev.failures[h] for h in ("H1", "H2", "H3", "H4")):
        print("Result: REFUTED" + (" (the data is also incomplete)" if ev.incomplete else ""))
        return 1
    if ev.incomplete or not all(ev.checked.values()):
        print("Result: INCONCLUSIVE")
        return 2
    if ev.failures["H5"] or ev.failures["H6"]:
        print("Result: NEEDS REVIEW. 'Supported with limits' only if every exception is understood and documented.")
        return 1
    print("Result: SUPPORTED, pending independent reproduction")
    return 0


def main() -> int:
    folders = [Path(arg) for arg in sys.argv[1:]]
    if not folders:
        print(__doc__)
        return 2
    ev = Evaluation()
    try:
        runs = [load(folder, ev) for folder in folders]
    except (OSError, ValueError, KeyError) as error:
        print(f"Cannot read results: {error!r}", file=sys.stderr)
        return 2
    signatures = [check_environment(run, ev) for run in runs]
    compare_environments(runs, signatures, ev)
    return report(ev)


if __name__ == "__main__":
    sys.exit(main())
