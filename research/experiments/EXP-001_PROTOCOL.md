# EXP-001 — Safe SQLite Access Using Disposable Copies

| Field | Value |
|---|---|
| Document version | 0.4.0 |
| Status | **Approved 2026-12-16. Run on Windows and Linux; not independently reproduced.** See [results](EXP-001_RESULTS.md). |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [RESEARCH_LOG.md](../RESEARCH_LOG.md) · [DECISIONS.md](../../docs/DECISIONS.md) · [TECHNICAL_FEASIBILITY.md](../feasibility/TECHNICAL_FEASIBILITY.md#3-safe-sqlite-access) |

## 1. Question

How can Python's `sqlite3` read an evidence database correctly, on Windows and Linux, without changing the reference copy and without hiding what was missed? (RQ-003)

DEC-A-008 already protects the reference copy by keeping SQLite away from it. This experiment tests two further things: whether that protection holds in practice, and **which way of opening the analysis copy gives correct data or a visible warning**.

## 2. Procedure under test

Called **Procedure P** below.

1. Hash the source files. Copy the database and any `-wal`, `-shm` and `-journal` files to a reference folder. Hash the source again, then the copies. All three sets must match.
2. Record which sidecar files are present, and whether the database header says WAL mode.
3. **Current view.** Make analysis copy A from the reference folder and verify it. Open with `mode=ro` and read.
4. If step 3 fails with `SQLITE_READONLY_ROLLBACK`, discard A. Make a new copy, open it with `mode=rw` so SQLite can roll back, and label the result "derived: journal rolled back".
5. **Main-file view.** Make analysis copy B from the reference folder and verify it. Open with `mode=ro&immutable=1` and read. This ignores the WAL and any journal.
6. Compare the two views and report every row that differs.
7. Hash A and B again and log every changed, created or deleted file.
8. Hash the reference folder again. Any change is a failure.

Procedure P must give these warnings:

| Code | Condition |
|---|---|
| W1 | Header says WAL mode but there is no `-wal` file. Recent changes may be missing, or the database may simply have been closed cleanly. |
| W2 | The two views differ. |
| W3 | The WAL contains frames after the last one SQLite can use. They may be damaged, uncommitted or left over from earlier use. |
| W4 | A journal was rolled back. |
| W5 | The integrity check failed, or the database could not be read. |

W3 needs a small read-only check of WAL frame salts and checksums, following the [published file format](https://www.sqlite.org/fileformat2.html#the_write_ahead_log). It reads bytes only and does not use SQLite.

## 3. Hypotheses

Predictions are fixed here before any run. They come from SQLite documentation and from one earlier [exploratory check](../feasibility/TECHNICAL_FEASIBILITY.md#32-preliminary-check), so they are not blind.

| ID | Hypothesis | Refuted if |
|---|---|---|
| H1 | Procedure P never changes a source or reference file. | Any hash, size, name or modification time changes. |
| H2 | For an undamaged database with its matching WAL, the current view equals the last committed state, with or without `-shm`. | Any row differs from ground truth. |
| H3 | Immutable mode changes no file in the analysis copy and returns only the main file's content. | Any file changes, or any WAL-only change is visible. |
| H4 | A hot rollback journal makes `mode=ro` fail, and step 4 then returns the last committed state. | `mode=ro` succeeds, or step 4 returns anything else. |
| H5 | Every case where the result is incomplete or wrong produces at least one warning. | Any wrong result without a warning. **This is the most important test.** |
| H6 | Windows and Linux, and the Python versions tested, return the same rows and warnings. | Any difference. File-level differences in `-shm` are recorded but do not refute H6. |

## 4. Test databases

All are **fabricated**. The tables are invented and do not resemble WhatsApp. Every row carries a unique marker such as `EXP001-ROW-0011`.

| ID | Case | Files supplied | Current view should be | Expected warnings |
|---|---|---|---|---|
| S01 | WAL mode, closed cleanly | db | Full state | W1 |
| S02 | WAL with inserts, updates and deletes not yet checkpointed | db, wal, shm | Last commit | W2 |
| S03 | As S02, `-shm` missing | db, wal | Last commit | W2 |
| S04 | As S02, WAL lost | db | **Old state only** | W1 |
| S05 | Empty `-wal` file | db, wal (0 bytes), shm | Full state | None |
| S06 | As S02, one byte changed in the last committed transaction's frames | db, wal, with and without shm | **No prediction** | W3 |
| S07 | WAL taken from a different database with the same page size | db, foreign wal | **No prediction** | W2 or W5; see below |
| S08 | Rollback-journal mode, closed cleanly | db | Full state | None |
| S09 | Hot rollback journal left by a killed writer | db, journal | Last commit, through step 4 | W4; W2 if the killed writer had changed the main file |
| S10 | WAL ends with an uncommitted transaction | db, wal | Last commit, without the uncommitted rows | W2, W3 |
| S11 | `-shm` taken from an earlier moment than the WAL | db, wal, old shm | Last commit | W2 |
| S12 | Database cut short, and a file that is not SQLite | db | Cannot be read reliably | W5 |

Two cases are expected to show limits that no procedure can remove:

- **S01 and S04 look the same from the files alone.** Only the examiner's acquisition notes can tell them apart, so W1 must appear for both.
- **S07 may not be detectable.** WAL frames carry values that match them to their own WAL header, but the documentation describes nothing that ties a WAL to one particular database. If S07 gives wrong data with only W2, that counts against H5 and feeds RQ-010.

### 4.1 Building the databases

- A separate writer process creates each database with `wal_autocheckpoint=0`.
- For S02 and the cases based on it, the writer first checkpoints with `TRUNCATE`, and the main file's hash is recorded as the **baseline**. It then commits inserts, updates and deletes in at least three transactions.
- The writer exits without closing the connection (`os._exit`), so SQLite cannot tidy up. Files are copied only after the process has ended.
- For S09, the writer uses a small page cache so changed pages reach the main file before commit, then exits the same way.
- The generator script, its settings and the hash of every resulting file are recorded.

### 4.2 Ground truth

Expected rows come from the **writer's script**, never from reading the result with SQLite. Independent checks before a database is used:

| Check | Shows |
|---|---|
| After the WAL writes, the main file still has its baseline hash (S02–S04, S10) | WAL-only rows are truly absent from the main file |
| Byte search finds the WAL-only markers in the WAL and not in the main file | Same, by a second method |
| The journal is larger than 512 bytes with a non-zero header, and the main file's hash has changed (S09) | The journal meets SQLite's published conditions for being hot, and the main file holds uncommitted data |

A database that fails its check is rebuilt, and the failure is recorded.

## 5. Environments

| ID | System | File system | Python |
|---|---|---|---|
| E1 | Windows 11 | NTFS | 3.11 and the newest stable version |
| E2 | Ubuntu 24.04 under WSL 2 | ext4 | 3.11 and the newest stable version |

- Record for each: OS build, Python version, `sqlite3.sqlite_version`, `PRAGMA compile_options` and file system.
- If Linux runs under WSL, use its own file system, not a mounted Windows drive, because file locking may differ.
- Only the Python standard library is needed. If a Python version has to be installed, that needs separate approval.

## 6. Steps

1. Create a new work folder outside the repository and outside any evidence folder. Stop if it is not empty.
2. Build S01–S12 and run the checks in section 4.2.
3. Run **Procedure P** on every case, three times each.
4. Run the **single-mode tests** on every case, three times each, with a fresh analysis copy every time:

   | Mode | Purpose |
   |---|---|
   | `mode=ro` | Used in step 3 of Procedure P |
   | `mode=ro&immutable=1` | Used in step 5 |
   | `mode=rw` | **Control.** On S02 this must change files. If no change is seen, the measurement is broken and the run is void. |

5. Repeat Procedure P on S02, S03 and S09 under each path condition:
   - a path with spaces and non-English characters;
   - a path containing `#` and `%`, which have special meaning in database URIs;
   - a reference folder marked read-only;
   - an **analysis** folder marked read-only. A clear failure is acceptable here, but silently wrong data is not.
6. After each open, in this order: read the schema, read all rows in id order, run `PRAGMA quick_check`, close.
7. Before opening and after closing, record every file's name, size, SHA-256 and modification time.
8. Repeat steps 1–7 in each environment.

Every open happens in a fresh Python process, so nothing carries over from an earlier one. On Windows, files are hashed only after the connection is closed, because locks can interfere with reading.

## 7. Data recorded

One JSON line per open: run ID, time, environment, case, mode, path condition, file states before and after, rows returned, warnings, and the full error name and text. Raw output is kept unedited, and its SHA-256 is recorded. Failed and void runs are kept and counted.

## 8. Deciding the result

| Result | Condition |
|---|---|
| **Supported** | H1–H6 all hold in every environment. |
| **Supported with limits** | H1–H4 hold, and every H5 or H6 exception is understood, listed and turned into a documented limitation. |
| **Refuted** | H1 fails at all, or H2, H3 or H4 fails for any case. |
| **Inconclusive** | An environment is missing, a control fails, or repeats disagree with no explanation. |

Percentages are not used: one silent wrong result matters, however many others pass.

Stop and review if any source or reference file changes, or if a file outside the work folder is written.

**Changes to this protocol** after approval are listed in section 12 with a reason. Changes made after seeing results are marked as such.

## 9. What this will not show

- Behaviour on real WhatsApp databases or phone extractions.
- Anything about recovering deleted data.
- Safety against a database built to attack SQLite; that belongs to the threat model (D-07) and RQ-012.
- Encrypted databases, network drives, macOS, or file systems not listed.
- Behaviour of SQLite versions other than those recorded. SQLite documents a [WAL-reset bug](https://www.sqlite.org/wal.html) in versions before 3.51.3, apart from some patched releases. This experiment does not try to trigger it.

A supported result would be validation on fabricated data only.

## 10. Reproduction

Someone other than the original operator repeats the experiment from this document and the published scripts. Only then can a verified finding (VF) be recorded. Operator: Gear-I. Reproducer: TBD.

## 11. Before this can run

- [x] Maintainer approves this protocol (2026-12-16).
- [x] Maintainer approves writing the [scripts](exp-001/README.md) (2026-12-16).
- [x] Maintainer approves running them (run by the maintainer on Windows, 2026-12-16).
- [x] Linux system chosen: Ubuntu 24.04 under WSL 2, on ext4.
- [x] Python versions settled: 3.11 and 3.14 on both systems, installed separately on Linux with the maintainer's approval.
- [x] Operator named: Gear-I.
- [ ] Reproducer named.

Sources used for the predictions, read 2026-12-16: SQLite [WAL](https://www.sqlite.org/wal.html), [URI filenames](https://www.sqlite.org/uri.html), [file format](https://www.sqlite.org/fileformat2.html), [WAL index format](https://www.sqlite.org/walformat.html), [locking and hot journals](https://www.sqlite.org/lockingv3.html), [result codes](https://www.sqlite.org/rescode.html).

## 12. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Initial draft. |
| 2026-12-16 | v0.2.0: protocol approved; scripts written. Clarifications below added **before any run**. |
| 2026-12-16 | v0.3.0: status and operator updated after the Windows runs. No change to the procedure, hypotheses or predictions. |
| 2026-12-16 | v0.4.0: Linux system recorded. **Changed after seeing results:** the evaluator now checks that no result is missing, and applies H3 to the immutable opens inside Procedure P; the runner no longer touches a refused folder and ignores Python caches. Procedure, hypotheses and predictions unchanged. See [results](EXP-001_RESULTS.md#5-script-fixes-after-the-runs). |

### Clarifications made while writing the scripts

| # | Section | Clarification | Reason |
|---|---|---|---|
| 1 | 3 (H5) | Only W1, W3 and W5 count as a sufficient warning. W2 and W4 alone do not. | W2 and W4 also appear for healthy databases, so they do not tell the reader that data may be wrong. This makes H5 stricter. |
| 2 | 4 | S06 is split into S06a (with `-shm`) and S06b (without). S12 is split into S12a (cut short) and S12b (not SQLite). | Each is a separate case. |
| 3 | 4 | In S07 the main database is complete by itself, so its correct state is known. | Otherwise a wrong result could not be recognised. |
| 4 | 4.2 | For S10, all frames after the last commit are counted, not only valid ones. | SQLite may leave checksums unfinished inside an open transaction. |
| 5 | 6 | On Windows, marking a folder read-only protects its files but does not stop new files being created. | Windows ignores that attribute on folders. The "analysis folder read-only" result is therefore not compared between systems. |
| 6 | 3 (H3, H6) | The main-file content of S09 is not checked or compared. | How much of an unfinished change reached the file is not fixed. |
