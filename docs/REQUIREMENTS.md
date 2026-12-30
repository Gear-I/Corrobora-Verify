# Requirements

| Field | Value |
|---|---|
| Document version | 0.5.0 |
| Status | Draft — all requirements **Proposed** unless marked **Mandated** or **Approved** |
| Last updated | 2026-12-29 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) · [FORENSIC_PRINCIPLES.md](FORENSIC_PRINCIPLES.md) · [ARCHITECTURE.md](ARCHITECTURE.md) · [VALIDATION_RULES.md](VALIDATION_RULES.md) · [DECISIONS.md](DECISIONS.md) |

## 1. Conventions

- **ID prefixes:** `FR` functional, `NFR` nonfunctional, `FIR` forensic integrity, `MVP` minimum viable product, `AC` acceptance criterion.
- **Priority:** Must / Should / Could (MoSCoW).
- **Status:** *Mandated (PI)* means the requirement comes directly from the project instructions (DEC-A-014). *Proposed* means it was derived by this document and awaits maintainer review.
- *Approved (DEC-A-NNN)* means the maintainer approved it through that decision.
- **Working copy** covers two kinds of copy. A **reference copy** is never opened by SQLite. An **analysis copy** is disposable and made from the reference copy (DEC-A-008).
- Requirements state **what**, not **how**. Design lives in [ARCHITECTURE.md](ARCHITECTURE.md).

## 2. Functional requirements

### 2.1 Evidence ingestion and integrity

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-001 | The system shall register evidence sources (files or folders) into a case workspace without modifying them. | Must | Mandated (PI) |
| FR-002 | The system shall calculate SHA-256 hashes for every ingested file, including SQLite sidecar files (`-wal`, `-shm`, `-journal`). | Must | Mandated (PI); `-journal` Proposed |
| FR-003 | The system shall create a reference copy of each source and verify its hash against the original. It shall create disposable analysis copies from the reference copy and verify each one before first use. | Must | Mandated (PI); tiers Approved (DEC-A-008) |
| FR-004 | The system shall keep SQLite sidecar files together with their main database in working copies. | Must | Mandated (PI) |
| FR-005 | The system shall record an evidence manifest (path, size, hash, file system timestamps where available, acquisition notes). | Must | Proposed |
| FR-006 | The system shall re-verify reference-copy hashes at the end of each run and fail the run on any change. It shall hash analysis copies before and after use and log every change. | Must | Approved (DEC-A-008) |
| FR-007 | The evidence manifest shall record, for each WAL file, whether it was acquired together with its main database (yes, no or unknown) and the basis for that statement. | Must | Approved (DEC-A-021) |

### 2.2 Schema detection and application plugins

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-010 | The system shall detect the database schema of an ingested SQLite database by reading its catalogue without executing writes. | Must | Mandated (PI); "without executing writes" Proposed |
| FR-011 | Application plugins shall declare which schema signatures they recognise; the core shall select a plugin only on a documented signature match. | Must | Proposed |
| FR-012 | When no plugin matches, the system shall report "unrecognised schema" and not attempt partial parsing. | Must | Proposed |
| FR-013 | Application plugins shall extract records into the normalized model in [DATA_MODEL.md](DATA_MODEL.md). | Must | Mandated (PI) |
| FR-014 | Plugins shall record where each record was found and, separately, its interpreted state: Active, Not current (cause unknown), Deleted, Reconstructed, Historical or Unknown. | Must | Mandated (PI); split Approved (DEC-A-010) |

### 2.3 Forensic tool adapters

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-020 | Tool adapters shall import forensic tool reports into the normalized model. | Must | Mandated (PI) |
| FR-021 | Adapters shall record the tool name, tool version, report file hash and report format version where available. | Must | Proposed |
| FR-022 | Adapters shall reject report formats or versions they have not been validated against, unless the user explicitly opts in, in which case outputs are marked "unvalidated adapter". | Must | Proposed |
| FR-023 | A generic CSV/JSON adapter shall allow user-supplied column mappings. | Should | Proposed |
| FR-024 | Adapters shall record what is known about the code or parsers a tool shares with other tools, with the source of that information, or "unknown". | Must | Approved (DEC-A-027) |

### 2.4 Normalization

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-030 | The system shall normalize timestamps to UTC while keeping the original raw value, its source encoding and the conversion applied. | Must | Mandated (PI) |
| FR-031 | The system shall never discard or overwrite original values during normalization. | Must | Mandated (PI) |
| FR-032 | The system shall record time zone assumptions explicitly when a source value carries no zone information. | Must | Proposed |

### 2.5 Matching and validation

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-040 | The system shall match records across sources using deterministic rules (same input, same output). | Must | Mandated (PI) |
| FR-041 | The system shall flag ambiguous matches for manual review instead of choosing one. | Must | Mandated (PI) |
| FR-042 | The system shall run independent validation queries against analysis copies of the underlying evidence. | Must | Mandated (PI) |
| FR-043 | The system shall assign one of the five classifications in [VALIDATION_RULES.md](VALIDATION_RULES.md) to each validation subject. | Must | Mandated (PI) |
| FR-044 | Each classification shall include supporting evidence, an explanation and limitations. | Must | Mandated (PI) |
| FR-045 | The system shall not output numerical confidence scores unless a defensible methodology is approved. | Must | Mandated (PI) |

### 2.6 Reporting

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-050 | The system shall produce JSON reports conforming to a published schema. | Must | Mandated (PI) |
| FR-051 | The system shall produce CSV reports for tabular review. | Should | Mandated (PI) |
| FR-052 | The system shall produce HTML reports for human review. | Could (MVP) / Must (v1.0) | Mandated (PI) |
| FR-053 | Every report shall include the evidence manifest, framework version, plugin and adapter versions, configuration and run timestamp. | Must | Proposed |
| FR-054 | Every report shall record the exact validation queries executed. | Must | Mandated (PI) |
| FR-055 | Every report that uses the *Validated* classification shall include its standard definition ([VALIDATION_RULES.md](VALIDATION_RULES.md#23-meaning-of-validated)). | Must | Approved (DEC-A-015) |
| FR-056 | Every report that uses a WAL file shall state that its match to the main database was not established. | Must | Approved (DEC-A-021) |
| FR-057 | Where sources agree, the report shall state whether they are known to share lineage: shared, none found, or unknown. | Must | Approved (DEC-A-027) |

### 2.7 Interface

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-060 | The primary interface shall be a CLI. | Must | Mandated (PI) |
| FR-061 | The CLI shall support non-interactive operation for scripted, reproducible runs. | Must | Proposed |
| FR-062 | A GUI shall not be developed before the CLI reaches v1.0. | Must | Approved (DEC-A-001) |

## 3. Nonfunctional requirements

| ID | Requirement | Priority | Status |
|---|---|---|---|
| NFR-001 | Python 3.11 or later. | Must | Mandated (PI) |
| NFR-002 | Runs on Windows and Linux. macOS: TBD. | Must | Mandated (PI) |
| NFR-003 | Uses Pydantic, Typer, Rich, SQLite3; tested with Pytest; linted with Ruff; type-checked with Mypy; CI on GitHub Actions. | Must | Mandated (PI) |
| NFR-004 | Full type hints; Mypy passes in strict mode for core packages (strictness level TBD for plugins). | Must | Proposed |
| NFR-005 | Deterministic output: identical inputs and configuration produce byte-identical JSON reports, excluding fields explicitly marked as run metadata. | Must | Proposed |
| NFR-006 | Every new dependency is reviewed for license compatibility and maintenance status before adoption. | Must | Mandated (PI) |
| NFR-007 | Operates fully offline; no network calls during analysis. | Must | Proposed |
| NFR-008 | Performance targets: TBD after Phase 0 measures realistic database sizes. | Should | Proposed |
| NFR-009 | Logs are structured, timestamped and contain no evidence content by default. | Should | Proposed |
| NFR-010 | Plugin and adapter interfaces are internal until a second schema uses them (DEC-A-028). Once public, they are versioned using semantic versioning. | Must | Internal stage Approved (DEC-A-028); versioning Proposed |

### 3.1 Security requirements

All evidence and tool reports are untrusted input (DEC-A-022). A suspect may control their content. The threat model is still to be written (task T7 in the [Phase 0 report](../research/PHASE_0_REPORT.md#8-proposed-next-tasks)), so this list may grow.

| ID | Requirement | Priority | Status |
|---|---|---|---|
| NFR-011 | Evidence files, tool reports, and the names and text inside them are treated as untrusted input. | Must | Approved (DEC-A-022) |
| NFR-012 | Connections to analysis copies use tested SQLite hardening settings, such as `trusted_schema=OFF` and no extension loading. The report records which settings applied. Which ones Python 3.11+ can set is RQ-012. | Must | Proposed |
| NFR-013 | Nothing supplied by evidence or a report is executed: no code, macros, scripts or SQL text. Links in them are never followed. | Must | Proposed |
| NFR-014 | Parsers limit size, nesting and time (values TBD). Reaching a limit is reported as an error or an incomplete result, never passed over silently. | Must | Proposed |
| NFR-015 | Names taken from evidence or reports cannot make the system write outside the case workspace. | Must | Proposed |
| NFR-016 | JSON reports keep message text exact. CSV and HTML reports neutralise formulas and markup by a documented rule, and state that rule. | Must | Proposed |
| NFR-017 | HTML reports contain no scripts, load no external resources and set a restrictive Content Security Policy. | Must | Proposed |
| NFR-018 | Control characters from evidence are escaped in terminal output and logs. | Should | Proposed |

## 4. Forensic integrity requirements

These implement the rules in [FORENSIC_PRINCIPLES.md](FORENSIC_PRINCIPLES.md). All are **Mandated (PI)** unless marked.

| ID | Requirement |
|---|---|
| FIR-001 | Original evidence is never opened in write mode by any component. |
| FIR-002 | Analysis runs only on analysis copies made from a hash-verified reference copy. SQLite never opens the original or the reference copy (DEC-A-008). |
| FIR-003 | SHA-256 is calculated for all evidence and report inputs. |
| FIR-004 | Original timestamps and values are preserved alongside any normalized value. |
| FIR-005 | SQLite sidecar files are preserved and their handling is recorded. |
| FIR-006 | Every finding references its source file, table, column, query and record identifier. |
| FIR-007 | Active, deleted, reconstructed and historical records are distinguished. Recovered data is "Not current (cause unknown)" unless a verified finding supports a more specific state (DEC-A-010). |
| FIR-008 | Agreement between tools is not treated as proof of accuracy. |
| FIR-009 | Disagreement between tools is not treated as proof that one is incorrect. |
| FIR-010 | Missing evidence is not treated as automatic proof of inaccuracy. |
| FIR-011 | Ambiguous matches are flagged for manual review. |
| FIR-012 | Verified findings and hypotheses are labelled distinctly in all outputs. |
| FIR-013 | *(DEC-A-031)* Only public test images are used in development and testing. No synthetic data and no case data. |
| FIR-014 | *(DEC-A-008)* Any SQLite access that could change a file, including a WAL checkpoint or journal rollback, happens only on a disposable analysis copy, and the change is logged. |

## 5. Minimum viable product requirements

The MVP targets milestone **M3** in [ROADMAP.md](ROADMAP.md). MVP-03, MVP-04 and the input limit in MVP-02 are approved. The rest is Proposed and depends on Phase 0 findings.

| ID | Requirement |
|---|---|
| MVP-01 | CLI commands to create a case, ingest evidence, import reports, run validation and export reports. |
| MVP-02 | Evidence ingestion with hashing, working copies and verification (FR-001 to FR-007). Accepts only files and folders that are already extracted; ZIP, TAR and backup containers follow in Phase 4 (DEC-A-017). |
| MVP-03 | One WhatsApp **Android** plugin for at least one verified schema variant, assigning only the Active and Unknown states (DEC-A-011, DEC-A-013). |
| MVP-04 | *(To be revised, DEC-A-031: no synthetic dataset.)* One named-tool adapter (ALEAPP) validated against a synthetic dataset, plus a generic CSV/JSON adapter tested for mapping correctness (DEC-A-011). |
| MVP-05 | Deterministic matching and the five classifications for message records. |
| MVP-06 | JSON and CSV reports with full provenance. |
| MVP-07 | *(To be revised, DEC-A-031: no synthetic dataset.)* A synthetic dataset with documented ground truth, used in CI. |
| MVP-08 | Documentation for installation, usage, and the validated scope and limitations. |

## 6. Acceptance criteria

| ID | Criterion | Verifies |
|---|---|---|
| AC-01 | After a full run, SHA-256 hashes of all original evidence files are unchanged. | FIR-001, FR-006 |
| AC-02 | A reference copy whose hash differs from the original, at any check, causes the run to stop with an error. | FR-003 |
| AC-03 | Two runs with the same inputs and configuration produce identical JSON reports (excluding run metadata). | NFR-005, FR-040 |
| AC-04 | Every classification in a report has non-empty evidence, explanation and limitations fields. | FR-044 |
| AC-05 | For the synthetic dataset, every ground-truth record is accounted for as matched, missing or extra, with no silent drops. | FR-040, FR-043 |
| AC-06 | Records seeded as ambiguous in the synthetic dataset appear in the manual review queue. | FR-041 |
| AC-07 | Every normalized timestamp in a report is accompanied by its raw value and conversion rule. | FR-030 |
| AC-08 | An unrecognised schema produces an "unrecognised schema" result and no extracted records. | FR-012 |
| AC-09 | CI passes on Windows and Linux with Ruff, Mypy and Pytest. | NFR-002, NFR-003 |
| AC-10 | Every report lists the validation queries executed, verbatim. | FR-054 |
| AC-11 | A one-hour offset seeded in the synthetic dataset appears as `timestamp_mismatch`, not as a missing record plus an extra one. | DEC-A-009 |
| AC-12 | Every change to an analysis copy during a run appears in the provenance ledger. | FR-006 |
| AC-13 | Every report containing a *Validated* result includes the standard definition. | FR-055 |
| AC-14 | Every report that uses a WAL contains the statement required by FR-056, even when `quick_check` returns `ok`. | FR-056 |
| AC-15 | Every WAL entry in the manifest says whether the WAL was acquired with its database, and on what basis. Missing information is recorded as "unknown". | FR-007 |
| AC-16 | Messages seeded with formulas, HTML and scripts are exact in JSON and inert in CSV and HTML. | NFR-016, NFR-017 |
| AC-17 | Malformed and hostile databases and reports end in a reported result or error, with originals and reference copies unchanged and nothing written outside the workspace. | NFR-011 to NFR-015 |
| AC-18 | Separate identical messages seeded in the synthetic dataset are not reported as `duplicate`. | DEC-A-023 |
| AC-19 | Where two tools known to share a parser agree, the report says their lineage is shared. | FR-057 |

## 7. Out-of-scope functionality

The following are out of scope for the foreseeable future unless a decision in [DECISIONS.md](DECISIONS.md) changes this:

- Acquiring or extracting data from devices (imaging, rooting, jailbreaking, backups).
- Decrypting encrypted databases or backups, or bypassing access controls.
- Replacing the parsing and reporting functions of existing forensic tools.
- Recovering deleted records. Results from recovery tools may be imported (DEC-A-029).
- Ranking, scoring or certifying forensic tools.
- Producing legal conclusions or opinions on guilt, intent or authorship.
- Numerical confidence or probability scores (until an approved methodology exists).
- Cloud services, telemetry or remote processing of evidence.
- Live or network forensics.
- A GUI before CLI v1.0.

## 8. Open questions

- TBD: macOS support.
- TBD: Performance targets (NFR-008).
- TBD: Whether media files (attachments) are in MVP scope or deferred.
