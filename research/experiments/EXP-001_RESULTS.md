# EXP-001 — Results

| Field | Value |
|---|---|
| Document version | 0.3.0 |
| Status | **All four planned runs done. Overall result: Supported with limits** (DEC-A-021). Not independently reproduced, so not a verified finding. |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [EXP-001_PROTOCOL.md](EXP-001_PROTOCOL.md) · [Scripts](exp-001/README.md) · [RESEARCH_LOG.md](../RESEARCH_LOG.md) |

All databases were fabricated. These results say nothing about real WhatsApp data or real devices.

## 1. Runs

Operator: Gear-I. The Linux runs were started by an automated session on the operator's instruction. All four runs used the scripts from commit `81a746a`, completed, passed all 20 checks on the test databases, and were not void.

| Label | System | Python | SQLite | Records | SHA-256 of `results.jsonl` |
|---|---|---|---|---|---|
| E1-py311 | Windows 11 build 26300, NTFS | 3.11.9 | 3.45.1 | 376 | `4e95b556ad80f143778ff64e530feadaab0b27146209ea7f4b0534252018229e` |
| E1-py314 | Windows 11 build 26300, NTFS | 3.14.6 | 3.50.4 | 376 | `e381c918ff3df00e31cbb4df6ea6c718012ca74f1e9ad0b17de1dd4f0de5dac4` |
| E2-py311 | Ubuntu 24.04 under WSL 2, ext4 | 3.11.18 | 3.55.0 | 376 | `81011dfb9c3e21ae500a6f737ed0ef248ab7332f4daa36e33ed0fd55fe9cced2` |
| E2-py314 | Ubuntu 24.04 under WSL 2, ext4 | 3.14.11 | 3.55.0 | 376 | `dd79ccf2fe53a0ebb89a9abc99d3d69c47103358ced39ced6b0fa7d036bbdf35` |

The two Linux runs share one SQLite version, so together the runs cover three SQLite versions, not four. Linux Python came from `uv` 0.13.16, not from Ubuntu.

Raw results are kept by the operator outside the repository. The hashes were recomputed from the files and match.

## 2. Hypotheses

| ID | Result in all four runs | Checks |
|---|---|---|
| H1 Source and reference never change | Holds | 816 |
| H2 Current view is the last committed state, for undamaged databases | Holds | 240 |
| H3 Immutable mode changes nothing and shows only the main file | Holds | 840 |
| H4 Hot journal is refused, then rolled back correctly | Holds | 60 |
| H5 Every wrong result gives a sufficient warning | **12 exceptions, all S07** | 312 |
| H6 Environments agree | Holds | 192 |

The first evaluation made 300 checks for H3. After the script fixes in section 5 it made 840, from the same raw results. No verdict changed.

## 3. Main result: a WAL from another database

In S07 a complete database was placed beside a WAL from a different database with the same table layout and page size. SQLite accepted it and returned a blend of the two. This happened in all twelve Procedure P runs, on both systems.

| | Rows |
|---|---|
| Correct state | 45 |
| Returned | 44 |
| Correct rows among those returned | 28 |
| Rows from the other database | **16** |
| Correct rows missing altogether | 2 |

- One of the 16 foreign rows took the place of a record that had been deleted.
- No error was raised and `PRAGMA quick_check` returned `ok`.
- Every WAL frame was valid, so W3 did not appear. Only W2 did, and W2 is also normal for a healthy database.
- The main-file view was correct in this case. That cannot be used as a general rule, because in S02 the same view misses committed changes.
- With `mode=rw`, SQLite also wrote the blend into the analysis copy and removed the WAL. The reference copy was unaffected.

**What it means.** Procedure P cannot detect a mismatched WAL. A clean integrity check does not show that a WAL belongs to its database. This was anticipated in protocol section 4 and bears on RQ-010.

**What it does not show.** How often mismatched files occur in practice, or whether a WAL with a different table layout would behave the same way.

## 4. Other observations

| Case | Observation |
|---|---|
| S06a, S06b | One damaged byte made SQLite silently drop the last transaction: 42 of 45 rows returned and `quick_check` said `ok`. Procedure P warned with W3. |
| S04 | A lost WAL returned the old state: 40 of 45 rows. W1 appeared, as it also does for the healthy S01. |
| S10 | Correct rows, with W3. The same W3 appears for S06, where rows are missing, so W3 means "check", not "wrong". |
| S09 with a read-only analysis copy | The journal could not be rolled back. Procedure P failed visibly, with W5. |
| S03 with a read-only analysis folder | Systems differed, as the protocol expected. Windows created the missing `-shm` file and read correctly. Linux refused with `SQLITE_CANTOPEN`, and Procedure P failed visibly, with W5. |
| Paths with spaces, non-English characters, `#` and `%` | Rows and warnings matched the normal runs. |

**Difference from prediction.** For S06a and S06b the protocol predicted W3, and the runs gave W2 and W3. The prediction was incomplete: earlier transactions in the WAL were still usable, so the two views differ. It does not affect any hypothesis.

## 5. Script fixes after the runs

Code review found four faults after the runs. They were fixed, and each was reproduced with the old scripts and checked with the new ones. The raw results were not changed.

| Fault | Effect on the recorded results |
|---|---|
| Reusing a folder rewrote its saved checksum | None. Every run used a new folder |
| A Python cache folder stopped the run from starting | None. Every run completed |
| The evaluator did not notice missing results | None. All 376 records are present in every run |
| Immutable opens inside Procedure P were not checked for H3 | 540 more checks, all passed |

## 6. Still needed

- [ ] Study whether comparing page content can reveal a mismatched WAL (RQ-010).
- [ ] Independent reproduction by someone other than the operator. Reproducer: TBD.

### Accepted limit

On 2026-12-16 the maintainer accepted S07 as a documented limit ([DEC-A-021](../../docs/DECISIONS.md)). Under protocol section 8, this makes the result "Supported with limits":

- every report that uses a WAL must state that its match to the database was not established;
- the evidence manifest must record whether the two files were acquired together.

`evaluate.py` still prints "NEEDS REVIEW". It reports the exceptions and cannot record a decision about them.

## 7. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Windows results recorded. |
| 2026-12-16 | v0.2.0: Linux results and script fixes recorded. |
| 2026-12-16 | v0.3.0: S07 accepted as a documented limit; result set to "Supported with limits". |
