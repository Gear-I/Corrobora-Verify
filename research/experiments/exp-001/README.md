# EXP-001 Scripts

Research scripts for the [EXP-001 protocol](../EXP-001_PROTOCOL.md). They are not application code.

**Status: run on Windows and Linux with Python 3.11 and 3.14.** See the [results](../EXP-001_RESULTS.md). The scripts were fixed after those runs, which used commit `81a746a`. Their hashes are recorded with each run, so use one version for a whole set of runs.

## Safety

- Only fabricated databases are used. Do not point these scripts at evidence; they have no option for it.
- Everything is written to the work folder you choose. It must be new or empty, and outside the repository.
- Standard library only. No network access.

## Files

| File | Purpose |
|---|---|
| `run_experiment.py` | Runs everything in one environment and records raw results |
| `build_cases.py` | Builds S01–S12 and checks them without reading them through SQLite |
| `writer.py` | Writes one stage of a database in its own process, then closes or exits abruptly |
| `procedure_p.py` | Procedure P, protocol section 2 |
| `open_once.py` | Opens and reads one database in a fresh process |
| `evaluate.py` | Compares results with hypotheses H1–H6 |
| `common.py` | Hashing, copying and byte-level WAL checks |

## Running

Run once per environment, with a different work folder and label each time. On Windows:

```powershell
py -3.11 run_experiment.py --work C:\exp001\e1-py311 --label E1-py311 --operator YOUR-HANDLE --file-system NTFS
```

On Linux, use a folder on the Linux file system and not under `/mnt`:

```bash
python3.11 run_experiment.py --work ~/exp001/e2-py311 --label E2-py311 --operator YOUR-HANDLE --file-system ext4
```

Exit codes: `0` completed, `2` could not complete, `3` stopped because a source or reference file changed.

Then evaluate all environments together:

```powershell
py -3.11 evaluate.py C:\exp001\e1-py311\results C:\exp001\e1-py314\results PATH-TO-LINUX-RESULTS
```

Exit codes: `0` supported, `1` refuted or needs review, `2` inconclusive.

## Output

In `results/` inside the work folder:

| File | Content |
|---|---|
| `environment.json` | System, Python and SQLite versions, build options, script hashes |
| `fixture_checks.json` | Checks on the fabricated databases |
| `manifest.json` | Expected rows, predictions and file hashes for each case |
| `results.jsonl` | One line per database open, plus one summary line per Procedure P run |
| `results.sha256` | Hash of `results.jsonl` |

Keep failed and void runs. Record all of them in the research log.
