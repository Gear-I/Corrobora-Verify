# Decisions

| Field | Value |
|---|---|
| Document version | 0.3.0 |
| Status | Active — living document |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [ARCHITECTURE.md](ARCHITECTURE.md) · [REQUIREMENTS.md](REQUIREMENTS.md) · [ROADMAP.md](ROADMAP.md) · [CLAUDE.md](../CLAUDE.md) |

This document records architectural and project decisions. It is the single source of truth for whether something is **approved**, **proposed**, **rejected** or **outstanding**.

## 1. Decision ID scheme

| Prefix | Meaning |
|---|---|
| DEC-A-NNN | Approved |
| DEC-P-NNN | Proposed (awaiting maintainer approval) |
| DEC-R-NNN | Rejected alternative |
| DEC-O-NNN | Outstanding (decision needed, no proposal yet chosen) |

When a proposed decision is approved, it keeps its number and its record is moved to section 3 with the prefix changed (e.g. DEC-P-002 → DEC-A-002), with a note in the change history.

"Mandated (PI)" means the decision comes directly from the project instructions set by the project owner. "Approved (maintainer)" means the maintainer approved a specific proposal.

Until the numbering question in AUD-010 is settled, newly approved decisions take the next free DEC-A number.

## 2. Decision record template

```markdown
### DEC-X-NNN — <title>
- Status: Proposed | Approved | Rejected | Superseded by <ID>
- Date: YYYY-MM-DD
- Deciders: <names>
- Context: <problem and forces>
- Decision: <what is decided>
- Alternatives considered: <list, with DEC-R refs>
- Rationale: <why>
- Consequences: <positive, negative, follow-up work>
- Related: <requirement IDs, research IDs>
```

## 3. Approved decisions

### DEC-A-001 — CLI before GUI
- Status: Mandated (PI), confirmed by the maintainer · Date: 2026-12-16
- Decision: The command-line interface is built first; a GUI is not developed before CLI v1.0.
- Rationale: Scriptable, reproducible runs; smaller surface; faster validation.
- Related: FR-060, FR-062

### DEC-A-002 — Core technology stack
- Status: Mandated (PI), confirmed by the maintainer · Date: 2026-12-16
- Decision: Python 3.11+, Pydantic, Typer, Rich, sqlite3, Pytest, Ruff, Mypy, GitHub Actions; Windows and Linux.
- Related: NFR-001 to NFR-003

### DEC-A-003 — Application-independent core with plugins and adapters
- Status: Mandated (PI), confirmed by the maintainer · Date: 2026-12-16
- Decision: Application knowledge lives in application plugins; tool report knowledge lives in tool adapters; the core is independent of both.
- Note: The specific plugin/adapter interfaces in [ARCHITECTURE.md](ARCHITECTURE.md) are still Proposed (DEC-P-001).

### DEC-A-004 — SHA-256 as mandatory hash
- Status: Mandated (PI), confirmed by the maintainer · Date: 2026-12-16
- Related: FR-002, FIR-003

### DEC-A-005 — Five validation classifications
- Status: Mandated (PI), confirmed by the maintainer · Date: 2026-12-16
- Decision: Validated, Partially Validated, Discrepancy Detected, Contradicted by Evidence, Unable to Validate. Criteria remain Proposed in [VALIDATION_RULES.md](VALIDATION_RULES.md).

### DEC-A-006 — Initial application focus: WhatsApp on Android and iOS
- Status: Mandated (PI), confirmed by the maintainer · Date: 2026-12-16

### DEC-A-007 — No numerical confidence scores
- Status: Mandated (PI), confirmed by the maintainer · Date: 2026-12-16
- Decision: No numerical confidence scores unless a scientifically defensible methodology is established and approved.
- Related: FR-045, RQ-009

### DEC-A-008 — Three-tier evidence copies
- Status: Approved (maintainer) · Date: 2026-12-16 · Audit decision D-01
- Context: Opening a SQLite file can change it or its sidecar files (AUD-001).
- Decision:
  1. **Original** — never opened by SQLite, only read to hash and copy.
  2. **Reference copy** — hash-verified against the original and never opened by SQLite. End-of-run verification checks this copy.
  3. **Analysis copy** — disposable, made from the reference copy and hashed before and after use. Every change is logged.
- Consequences: More disk space and copying. A change to an analysis copy is expected and logged; a change to a reference copy is a failure.
- Still open: how SQLite opens an analysis copy (RQ-003), to be settled by EXP-001.
- Related: FR-003, FR-006, FIR-002, FIR-014

### DEC-A-009 — Record identity is separate from time
- Status: Approved (maintainer) · Date: 2026-12-16 · Audit decision D-03
- Context: With time in the match key, a one-hour offset produced a missing record plus an extra one (AUD-003).
- Decision: Records are matched on identity keys that leave time out, and times are compared afterwards. Time may support a candidate pairing, which always needs manual review. It never establishes a match.
- Consequences: Repeated identical messages become ambiguous when no identifier is available. The manual pilot should measure how often.
- Related: VR-MATCH-01 to 04, VR-TIME-00 to 06, AC-11

### DEC-A-010 — Recovery location is separate from interpreted state
- Status: Approved (maintainer) · Date: 2026-12-16 · Audit decision D-04
- Context: Finding data in free space or an old WAL frame does not show that a user deleted it (AUD-017).
- Decision: Record where data was found separately from what that means. Recovered data defaults to "Not current (cause unknown)". "Deleted" requires a verified finding about the application's deletion behaviour.
- Related: FR-014, FIR-007

### DEC-A-011 — Smaller MVP
- Status: Approved (maintainer) · Date: 2026-12-16 · Audit decision D-09
- Decision: One platform with one free named tool; Active and Unknown record states only; MVP-04 becomes one validated named-tool adapter plus a generic adapter tested for mapping correctness. Phase 0 gains a dataset production plan.
- Related: MVP-03, MVP-04, MVP-05

### DEC-A-012 — MIT licence
- Status: Approved (maintainer) · Date: 2026-12-16 · Resolves DEC-O-001
- Decision: Keep the MIT licence already in the repository.
- Consequences: GPL, EUPL and non-commercial code must not be copied into the project. Contributor sign-off is settled in DEC-A-018.
- Related: [LICENSING_ANALYSIS.md](../research/feasibility/LICENSING_ANALYSIS.md)

### DEC-A-013 — Android first
- Status: Approved (maintainer) · Date: 2026-12-16 · Resolves DEC-O-005
- Decision: The MVP targets WhatsApp on Android, with ALEAPP as the named tool. iOS follows later.
- Rationale: More tools to compare, more documented differences and cheaper test data. See the [comparison](../research/whatsapp/ios/ARTIFACT_RESEARCH.md#11-android-or-ios-first).
- Related: DEC-A-006, DEC-A-011

### DEC-A-014 — Approval labels
- Status: Approved (maintainer) · Date: 2026-12-16 · Audit decision D-02
- Decision: "Approved (PI)" becomes "Mandated (PI)" and is kept for what the project instructions say. Additions to the instructions are marked Proposed unless a decision approves them. DEC-A-001 to DEC-A-007 are confirmed as written, including no GUI before CLI v1.0.
- Related: AUD-007

### DEC-A-015 — Meaning of "Validated"
- Status: Approved (maintainer) · Date: 2026-12-16 · Audit decision D-05
- Decision: Keep the name "Validated", with a mandatory definition in the rules and in every report that uses it. Revisit the name after peer review.
- Definition: see [VALIDATION_RULES.md](VALIDATION_RULES.md#23-meaning-of-validated).
- Related: FR-055, AC-13, AUD-018

### DEC-A-016 — Phone numbers in test data
- Status: Approved (maintainer) · Date: 2026-12-16 · Audit decision D-06
- Decision: Real phone numbers are allowed only if the project controls them and the dataset's datasheet records them. Fabricated data uses numbers reserved for fiction or testing. Whether identifiers must be replaced is decided before the first dataset is published (DEC-O-010).
- Related: AUD-009

### DEC-A-017 — MVP accepts extracted files only
- Status: Approved (maintainer) · Date: 2026-12-16 · Audit decision D-08
- Decision: The MVP accepts files and folders that have already been extracted. ZIP, TAR and backup containers move to Phase 4.
- Consequences: The steps before ingestion, such as unpacking, are outside what the MVP can verify.
- Related: FR-001, MVP-02, RQ-013, AUD-023

### DEC-A-018 — Contributor sign-off by DCO
- Status: Approved (maintainer) · Date: 2026-12-16 · Audit decision D-10 (part)
- Decision: Contributors certify each commit under the Developer Certificate of Origin 1.1 with a `Signed-off-by` line. There is no contributor licence agreement.
- Alternative not chosen: a CLA, which adds paperwork for contributors.
- Still open: governance (DEC-O-007) and the remaining community files (AUD-039).
- Related: [CONTRIBUTING.md](../CONTRIBUTING.md)

### DEC-A-019 — Independent reproduction gates M4
- Status: Approved (maintainer) · Date: 2026-12-16 · Audit decision D-11
- Decision: Independent reproduction moves from M3 to M4. M3 may be published as a pre-release that says its results have not been independently reproduced.
- Related: [ROADMAP.md](ROADMAP.md), AUD-038

### DEC-A-020 — New research questions
- Status: Approved (maintainer) · Date: 2026-12-16 · Audit decision D-12
- Decision: Add RQ-010 to RQ-019 to the [research log](../research/RESEARCH_LOG.md#7-unresolved-research-questions).
- Related: AUD-030, AUD-031

### DEC-A-021 — A WAL's match to its database is not established
- Status: Approved (maintainer) · Date: 2026-12-16
- Context: In EXP-001 case S07, SQLite combined a fabricated database with a WAL from a different one. It raised no error, and `quick_check` returned `ok`. Procedure P could not tell this from a healthy database ([results](../research/experiments/EXP-001_RESULTS.md#3-main-result-a-wal-from-another-database)).
- Decision: Accept this as a documented limit, with two rules:
  1. Every report that uses a WAL states that its match to the database was not established.
  2. The evidence manifest records whether the database and the WAL were acquired together, with the basis for that statement, or "unknown".
- Consequences: Acquisition together supports the match but does not prove it, so rule 1 applies in every case. EXP-001 is "Supported with limits".
- Revisit if: a tested method can detect a mismatch (RQ-010).
- Related: FR-007, FR-056, AC-14, AC-15

## 4. Proposed decisions

### DEC-P-001 — Plugin and adapter protocols as defined in ARCHITECTURE.md
- Context: Need stable extension points.
- Proposal: Python `Protocol` classes `ApplicationPlugin` and `ToolAdapter`, versioned with semantic versioning.
- Alternatives: abstract base classes (DEC-R-003).
- Consequences: Structural typing works well with Mypy; contributors need no inheritance from core classes.

### DEC-P-002 — Plugin discovery via Python entry points
- Proposal: Plugins and adapters register through package entry points.
- Alternatives: directory scanning (DEC-R-004).
- Consequences: Standard packaging; third-party plugins installable separately. Trust model TBD.

### DEC-P-003 — Plugins receive read-only database handles, not file paths
- Proposal: The core opens analysis copies using the verified safe procedure (RQ-003) and passes handles to plugins.
- Rationale: Centralises integrity control in one component.

### DEC-P-004 — JSON as canonical report format
- Proposal: JSON (with published JSON Schema generated from Pydantic models) is canonical; CSV and HTML are rendered from it.
- Rationale: One source of truth for reports; supports determinism tests.

### DEC-P-005 — Append-only provenance ledger
- Proposal: Every pipeline step appends to a ledger with sequence numbers and input/output hashes.
- Storage format depends on DEC-O-002.

### DEC-P-006 — Validation queries declared as data
- Proposal: Plugins declare SQL text and metadata; the core executes and logs it verbatim.
- Rationale: Auditability; enables read-only checks before execution.

### DEC-P-007 — Strict mode by default for unvalidated formats
- Proposal: Unvalidated schemas/report formats are rejected unless an explicit flag is passed; outputs are then labelled "unvalidated".
- Related: FR-012, FR-022

## 5. Rejected alternatives

| ID | Alternative | Rejected because |
|---|---|---|
| DEC-R-001 | GUI-first development | Conflicts with DEC-A-001. |
| DEC-R-002 | Numerical confidence scoring of classifications | Conflicts with DEC-A-007; no defensible method yet. |
| DEC-R-003 | Abstract base classes for plugin interfaces | *(Proposed rejection, pending DEC-P-001)* Forces inheritance coupling; Protocols suffice. |
| DEC-R-004 | Directory scanning for plugin discovery | *(Proposed rejection, pending DEC-P-002)* Less standard; harder to version and distribute. |
| DEC-R-005 | Analysing original evidence in place | Violates FIR-001/FIR-002. |
| DEC-R-006 | Majority vote across tools as the basis for "correct" values | Violates FIR-008/FIR-009. |

## 6. Outstanding decisions

| ID | Decision needed | Options under consideration | Needed by |
|---|---|---|---|
| DEC-O-002 | Case workspace storage format | Files + JSON; SQLite case database; hybrid | Phase 1 start |
| DEC-O-003 | Packaging and build backend | TBD | Phase 1 start |
| DEC-O-004 | Location of knowledge documents | Repository `docs/`; separate site; both | Phase 1 start |
| DEC-O-006 | HTML templating library | TBD, subject to license review | Phase 4 |
| DEC-O-007 | Governance and maintainer model | TBD | M0 |
| DEC-O-008 | Corpus storage for large binaries | Git LFS; release assets; external archive | Phase 2 |
| DEC-O-009 | macOS support | Yes / no / best-effort | M3 |
| DEC-O-010 | Whether identifiers in published datasets must be replaced | Replace; keep project-controlled numbers; decide per dataset | Before the first dataset is published |

Resolved: DEC-O-001 by DEC-A-012, and DEC-O-005 by DEC-A-013.

Audit decisions still awaiting the maintainer: D-07, the governance part of D-10, D-13 and D-14. See [KNOWLEDGE_AUDIT.md](KNOWLEDGE_AUDIT.md#7-outstanding-decisions-requiring-your-approval).

## 7. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Initial decision register created. |
| 2026-12-16 | v0.2.0: added DEC-A-008 to DEC-A-020 after maintainer approval (audit D-01 to D-06, D-08, D-09, D-10 in part, D-11 and D-12; DEC-O-001; DEC-O-005). Added DEC-O-010. Affected documents updated to match. |
| 2026-12-16 | v0.3.0: added DEC-A-021 on the S07 limit. |
