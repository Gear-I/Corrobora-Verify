# Requirements

| Field | Value |
|---|---|
| Document version | 0.1.0 |
| Status | Draft — all requirements **Proposed** unless marked **Approved** |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) · [FORENSIC_PRINCIPLES.md](FORENSIC_PRINCIPLES.md) · [ARCHITECTURE.md](ARCHITECTURE.md) · [VALIDATION_RULES.md](VALIDATION_RULES.md) · [DECISIONS.md](DECISIONS.md) |

## 1. Conventions

- **ID prefixes:** `FR` functional, `NFR` nonfunctional, `FIR` forensic integrity, `MVP` minimum viable product, `AC` acceptance criterion.
- **Priority:** Must / Should / Could (MoSCoW).
- **Status:** *Approved (PI)* means the requirement comes directly from the project instructions and is treated as approved. *Proposed* means it was derived by this document and awaits maintainer review.
- Requirements state **what**, not **how**. Design lives in [ARCHITECTURE.md](ARCHITECTURE.md).

## 2. Functional requirements

### 2.1 Evidence ingestion and integrity

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-001 | The system shall register evidence sources (files or folders) into a case workspace without modifying them. | Must | Approved (PI) |
| FR-002 | The system shall calculate SHA-256 hashes for every ingested file, including SQLite sidecar files (`-wal`, `-shm`, `-journal`). | Must | Approved (PI) |
| FR-003 | The system shall create working copies and verify each copy's hash against the original before analysis. | Must | Approved (PI) |
| FR-004 | The system shall keep SQLite sidecar files together with their main database in working copies. | Must | Approved (PI) |
| FR-005 | The system shall record an evidence manifest (path, size, hash, file system timestamps where available, acquisition notes). | Must | Proposed |
| FR-006 | The system shall re-verify working-copy hashes at the end of each run and report any change. | Must | Proposed |

### 2.2 Schema detection and application plugins

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-010 | The system shall detect the database schema of an ingested SQLite database by reading its catalogue without executing writes. | Must | Approved (PI) |
| FR-011 | Application plugins shall declare which schema signatures they recognise; the core shall select a plugin only on a documented signature match. | Must | Proposed |
| FR-012 | When no plugin matches, the system shall report "unrecognised schema" and not attempt partial parsing. | Must | Proposed |
| FR-013 | Application plugins shall extract records into the normalized model in [DATA_MODEL.md](DATA_MODEL.md). | Must | Approved (PI) |
| FR-014 | Plugins shall label each extracted record's state as Active, Deleted, Reconstructed, Historical or Unknown. | Must | Approved (PI) |

### 2.3 Forensic tool adapters

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-020 | Tool adapters shall import forensic tool reports into the normalized model. | Must | Approved (PI) |
| FR-021 | Adapters shall record the tool name, tool version, report file hash and report format version where available. | Must | Proposed |
| FR-022 | Adapters shall reject report formats or versions they have not been validated against, unless the user explicitly opts in, in which case outputs are marked "unvalidated adapter". | Must | Proposed |
| FR-023 | A generic CSV/JSON adapter shall allow user-supplied column mappings. | Should | Proposed |

### 2.4 Normalization

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-030 | The system shall normalize timestamps to UTC while keeping the original raw value, its source encoding and the conversion applied. | Must | Approved (PI) |
| FR-031 | The system shall never discard or overwrite original values during normalization. | Must | Approved (PI) |
| FR-032 | The system shall record time zone assumptions explicitly when a source value carries no zone information. | Must | Proposed |

### 2.5 Matching and validation

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-040 | The system shall match records across sources using deterministic rules (same input, same output). | Must | Approved (PI) |
| FR-041 | The system shall flag ambiguous matches for manual review instead of choosing one. | Must | Approved (PI) |
| FR-042 | The system shall run independent validation queries against the working copies of the underlying evidence. | Must | Approved (PI) |
| FR-043 | The system shall assign one of the five classifications in [VALIDATION_RULES.md](VALIDATION_RULES.md) to each validation subject. | Must | Approved (PI) |
| FR-044 | Each classification shall include supporting evidence, an explanation and limitations. | Must | Approved (PI) |
| FR-045 | The system shall not output numerical confidence scores unless a defensible methodology is approved. | Must | Approved (PI) |

### 2.6 Reporting

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-050 | The system shall produce JSON reports conforming to a published schema. | Must | Approved (PI) |
| FR-051 | The system shall produce CSV reports for tabular review. | Should | Approved (PI) |
| FR-052 | The system shall produce HTML reports for human review. | Could (MVP) / Must (v1.0) | Approved (PI) |
| FR-053 | Every report shall include the evidence manifest, framework version, plugin and adapter versions, configuration and run timestamp. | Must | Proposed |
| FR-054 | Every report shall record the exact validation queries executed. | Must | Approved (PI) |

### 2.7 Interface

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-060 | The primary interface shall be a CLI. | Must | Approved (PI) |
| FR-061 | The CLI shall support non-interactive operation for scripted, reproducible runs. | Must | Proposed |
| FR-062 | A GUI shall not be developed before the CLI reaches v1.0. | Must | Approved (PI) |

## 3. Nonfunctional requirements

| ID | Requirement | Priority | Status |
|---|---|---|---|
| NFR-001 | Python 3.11 or later. | Must | Approved (PI) |
| NFR-002 | Runs on Windows and Linux. macOS: TBD. | Must | Approved (PI) |
| NFR-003 | Uses Pydantic, Typer, Rich, SQLite3; tested with Pytest; linted with Ruff; type-checked with Mypy; CI on GitHub Actions. | Must | Approved (PI) |
| NFR-004 | Full type hints; Mypy passes in strict mode for core packages (strictness level TBD for plugins). | Must | Proposed |
| NFR-005 | Deterministic output: identical inputs and configuration produce byte-identical JSON reports, excluding fields explicitly marked as run metadata. | Must | Proposed |
| NFR-006 | Every new dependency is reviewed for license compatibility and maintenance status before adoption. | Must | Approved (PI) |
| NFR-007 | Operates fully offline; no network calls during analysis. | Must | Proposed |
| NFR-008 | Performance targets: TBD after Phase 0 measures realistic database sizes. | Should | Proposed |
| NFR-009 | Logs are structured, timestamped and contain no evidence content by default. | Should | Proposed |
| NFR-010 | Public interfaces (plugin and adapter APIs) are versioned using semantic versioning. | Must | Proposed |

## 4. Forensic integrity requirements

These implement the rules in [FORENSIC_PRINCIPLES.md](FORENSIC_PRINCIPLES.md). All are **Approved (PI)** unless marked.

| ID | Requirement |
|---|---|
| FIR-001 | Original evidence is never opened in write mode by any component. |
| FIR-002 | Analysis runs only on hash-verified working copies. |
| FIR-003 | SHA-256 is calculated for all evidence and report inputs. |
| FIR-004 | Original timestamps and values are preserved alongside any normalized value. |
| FIR-005 | SQLite sidecar files are preserved and their handling is recorded. |
| FIR-006 | Every finding references its source file, table, column, query and record identifier. |
| FIR-007 | Active, deleted, reconstructed and historical records are distinguished. |
| FIR-008 | Agreement between tools is not treated as proof of accuracy. |
| FIR-009 | Disagreement between tools is not treated as proof that one is incorrect. |
| FIR-010 | Missing evidence is not treated as automatic proof of inaccuracy. |
| FIR-011 | Ambiguous matches are flagged for manual review. |
| FIR-012 | Verified findings and hypotheses are labelled distinctly in all outputs. |
| FIR-013 | Only authorized or synthetic datasets are used in development and testing. |
| FIR-014 | *(Proposed)* Opening a SQLite working copy in a way that could checkpoint the WAL into the main database is prohibited unless that is the documented, intended step on a separate derived copy. |

## 5. Minimum viable product requirements (Proposed)

The MVP targets milestone **M3** in [ROADMAP.md](ROADMAP.md). Its scope depends on Phase 0 findings.

| ID | Requirement |
|---|---|
| MVP-01 | CLI commands to create a case, ingest evidence, import reports, run validation and export reports. |
| MVP-02 | Evidence ingestion with hashing, working copies and verification (FR-001 to FR-006). |
| MVP-03 | One WhatsApp plugin (platform TBD: Android or iOS, chosen after Phase 0) for at least one verified schema variant. |
| MVP-04 | At least two tool adapters validated against the same synthetic dataset; the generic CSV/JSON adapter counts as one. |
| MVP-05 | Deterministic matching and the five classifications for message records. |
| MVP-06 | JSON and CSV reports with full provenance. |
| MVP-07 | A synthetic dataset with documented ground truth, used in CI. |
| MVP-08 | Documentation for installation, usage, and the validated scope and limitations. |

## 6. Acceptance criteria

| ID | Criterion | Verifies |
|---|---|---|
| AC-01 | After a full run, SHA-256 hashes of all original evidence files are unchanged. | FIR-001, FR-006 |
| AC-02 | A working copy whose hash differs from the original causes the run to stop with an error. | FR-003 |
| AC-03 | Two runs with the same inputs and configuration produce identical JSON reports (excluding run metadata). | NFR-005, FR-040 |
| AC-04 | Every classification in a report has non-empty evidence, explanation and limitations fields. | FR-044 |
| AC-05 | For the synthetic dataset, every ground-truth record is accounted for as matched, missing or extra, with no silent drops. | FR-040, FR-043 |
| AC-06 | Records seeded as ambiguous in the synthetic dataset appear in the manual review queue. | FR-041 |
| AC-07 | Every normalized timestamp in a report is accompanied by its raw value and conversion rule. | FR-030 |
| AC-08 | An unrecognised schema produces an "unrecognised schema" result and no extracted records. | FR-012 |
| AC-09 | CI passes on Windows and Linux with Ruff, Mypy and Pytest. | NFR-002, NFR-003 |
| AC-10 | Every report lists the validation queries executed, verbatim. | FR-054 |

## 7. Out-of-scope functionality

The following are out of scope for the foreseeable future unless a decision in [DECISIONS.md](DECISIONS.md) changes this:

- Acquiring or extracting data from devices (imaging, rooting, jailbreaking, backups).
- Decrypting encrypted databases or backups, or bypassing access controls.
- Replacing the parsing and reporting functions of existing forensic tools.
- Ranking, scoring or certifying forensic tools.
- Producing legal conclusions or opinions on guilt, intent or authorship.
- Numerical confidence or probability scores (until an approved methodology exists).
- Cloud services, telemetry or remote processing of evidence.
- Live or network forensics.
- A GUI before CLI v1.0.

## 8. Open questions

- TBD: Which WhatsApp platform the MVP targets first (depends on dataset availability).
- TBD: macOS support.
- TBD: Performance targets (NFR-008).
- TBD: Whether media files (attachments) are in MVP scope or deferred.
