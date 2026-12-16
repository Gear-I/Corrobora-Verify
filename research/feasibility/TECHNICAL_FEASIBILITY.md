# Technical Feasibility

| Field | Value |
|---|---|
| Document version | 0.2.1 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [ARCHITECTURE.md](../../docs/ARCHITECTURE.md) · [KNOWLEDGE_AUDIT.md](../../docs/KNOWLEDGE_AUDIT.md) · [RISK_REGISTER.md](RISK_REGISTER.md) |

## 1. Summary

| Area | Assessment | Main condition |
|---|---|---|
| App-independent core | Feasible | Keep the first version small |
| Plugins | Feasible; defer public API | Prove it with one plugin first |
| Report adapters | Feasible for LEAPP LAVA and JSON exporters | Formats change; pin versions |
| Independent validation | Feasible for active records | Deleted records remain research |
| Deterministic matching | Feasible with identifiers; limited without | Ambiguous results must be allowed |
| Provenance | Feasible | Align with CASE terms |
| Discrepancy classification | Partly proven | Separate the observation from its explanation |
| Synthetic data and ground truth | Feasible for fabricated data | Realistic data needs legal review |
| Automated regression testing | Feasible | Fabricated data only in CI |

"Feasible" is a judgement from documents, source code and one small experiment. Nothing has been built.

## 2. Architecture

The approved split between core, plugins and adapters (DEC-A-003) is sound and matches the standardized intermediate layer argued for in [LIT-002](../literature/LITERATURE_REVIEW.md#3-closest-prior-work).

Main risk: designing a general API around one application. Recommendation: keep DEC-P-001 and DEC-P-002 internal and unstable until a second schema has used them. Two WhatsApp generations, or Android and iOS, would be a fair test.

## 3. Safe SQLite access

### 3.1 What the documentation says

- A WAL-mode database can be opened read-only only if the `-shm` and `-wal` files already exist or can be created, or if the database is opened as immutable ([SQLite WAL](https://www.sqlite.org/wal.html)).
- `immutable=1` skips locking and change detection ([SQLite URI](https://www.sqlite.org/uri.html)).
- A WAL separated from its database can lose transactions, and closing the last connection normally checkpoints and deletes it ([SQLite WAL](https://www.sqlite.org/wal.html)).
- The `-shm` file holds no database content and can be rebuilt ([WAL format](https://www.sqlite.org/walformat.html)).

### 3.2 Preliminary check

Run on 2026-12-16 with a **fabricated** database, on Windows 11, Python 3.14.6 and SQLite 3.50.4. The main file held 10 checkpointed rows. The WAL then added 5 rows and deleted row 3. Correct current state: 14 rows, with row 3 absent.

| Open mode | Files present | Rows seen | Row 3 | Files changed |
|---|---|---|---|---|
| `mode=rw` | db, wal, shm | 14 | Absent | db, wal, shm |
| `mode=ro` | db, wal, shm | 14 | Absent | **shm** |
| `mode=ro` | db, wal | 14 | Absent | **shm created** |
| `mode=ro` | db only | 10 | Present | **shm and wal created** |
| `immutable=1` | db, wal, shm | **10** | **Present** | None |
| `mode=ro&immutable=1` | db, wal, shm | **10** | **Present** | None |

**Neither mode both left every file unchanged and returned the current data.** Immutable mode silently missed 5 new rows and showed a deleted row as live.

This is one platform and one database layout. It is **not** EXP-001 and not a verified finding. It supports audit finding AUD-001 and decision D-01, and shows a mechanism for HYP-005.

### 3.3 Proposed procedure

The full version is in the [EXP-001 protocol](../experiments/EXP-001_PROTOCOL.md), run on Windows and Linux ([results](../experiments/EXP-001_RESULTS.md)).

1. Hash the database and every sidecar file as received.
2. Copy them together to a reference copy and verify the hashes.
3. Make a disposable analysis copy for each run. SQLite opens only this one.
4. Read it twice: with the WAL, and without it (immutable). Record the difference as a result.
5. Hash the reference copy again at the end. Report any change as a failure.

Step 4 turns the problem into useful evidence: it shows which records exist only because of the WAL.

### 3.4 Hostile input

Evidence databases are untrusted. SQLite [recommends](https://www.sqlite.org/security.html) `trusted_schema=OFF`, `cell_size_check=ON`, `mmap_size=0` and an integrity check. Python exposes resource limits from 3.11 but defensive mode only from [3.12](https://docs.python.org/3/library/sqlite3.html). Raising the minimum to 3.12 is worth considering, and would change DEC-A-002.

SQLite also documents a WAL-reset bug in 3.7.0–3.51.2, fixed in 3.51.3 with backports. Python bundles its own SQLite, so each report must record the SQLite version in use.

## 4. Report adapters

| Format | Feasibility | Notes |
|---|---|---|
| LEAPP LAVA | High | Structured, with column maps and source paths; covers ALEAPP and iLEAPP |
| LEAPP TSV | High | Simple, but less metadata |
| WhatsApp-Chat-Exporter JSON | High | Has message ids |
| WAInsight CSV or database | Medium | Has ids; format not yet inspected |
| Autopsy | Medium | Several report types; not yet inspected |
| Commercial tools | Unknown | Formats and licence terms unresolved |

Adapters must report every row they could not read, and must state the tool version and lineage.

## 5. Matching

Proposed tiers, consistent with audit decision D-03:

| Tier | Basis | Result if more than one candidate |
|---|---|---|
| 1 | Same source file and row id | Error in adapter; report |
| 2 | Same chat and message id | Ambiguous |
| 3 | Same chat, direction, text or media hash, **with time as support** | Ambiguous |
| 4 | No match | Unmatched, listed on both sides |

- **Time supports a match but does not define it.** Otherwise a time-zone error turns every message into one missing and one extra record.
- Before matching, test whether one constant offset explains most of the time differences, and report it as a single finding.
- LEAPP output reaches only tier 3 today, because it contains no message ids.
- Empty text, repeated short messages ("ok") and media without captions will often be ambiguous. The pilot should measure how often.

## 6. Independent validation

The validator is itself software that can be wrong. If it uses the same published queries as ALEAPP, it repeats ALEAPP's mistakes and calls them confirmed. Mitigations:

1. Write queries from the project's own schema experiments and record their source.
2. Check the SQLite layer against a reader that does not use SQLite, such as [sqlite-dissect](https://github.com/dod-cyber-crime-center/sqlite-dissect).
3. Measure the validator's own errors on ground truth and publish them.
4. State in each report that validation covers only the supplied files.

## 7. Classification

The five approved classes are workable, but a class and its cause should be separate fields:

| Field | Example | Status |
|---|---|---|
| Observation | Record in tool A, not in tool B | Fact |
| Class | Discrepancy Detected | Rule applied |
| Likely cause | Present only in WAL | Supported by a named check, or "unknown" |

"Cause unknown" must be a normal, visible outcome. "Validated" may be read in court as more than intended, so every report must carry its definition (DEC-A-015).

## 8. Provenance

Each result should trace to: source file, its hash and verification result, table and row id, query, tool and SQLite versions, and whether the record came from the main file or the WAL. [CASE](https://github.com/casework/CASE) supplies vocabulary, and the [DEX](https://doi.org/10.1016/j.diin.2009.06.011) design should be studied. CASE export can wait, but names should be compatible from the start.

## 9. Testing

| Level | Data | Runs in CI | Shows |
|---|---|---|---|
| Unit | Fabricated | Yes | Logic on known input |
| SQLite layer | Fabricated, plus SQLite Forensic Corpus if terms allow | Yes | Handling of unusual files |
| Tool comparison | Public images | No; run by maintainer | Behaviour on real app data |
| Field use | Examiner's own data | No | Behaviour in practice |

Passing CI is not forensic validation.

## 10. Scope for a first version

**In:** Android; one verified modern schema; ALEAPP LAVA plus one tool that keeps ids; active and WAL-resident records; JSON report; command line.

**Out for now:** deleted-record recovery, media content, iOS, commercial tools, HTML, public plugin API.

This follows audit decision D-09 and is narrower than the current MVP.

## 11. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Initial assessment. |
| 2026-12-16 | v0.2.0: terms aligned with DEC-A-008; linked the EXP-001 protocol. |
