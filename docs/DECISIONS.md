# Decisions

| Field | Value |
|---|---|
| Document version | 0.1.0 |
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

"Approved (PI)" means the decision comes directly from the project instructions set by the project owner.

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
- Status: Approved (PI) · Date: 2026-12-16
- Decision: The command-line interface is built first; a GUI is not developed before CLI v1.0.
- Rationale: Scriptable, reproducible runs; smaller surface; faster validation.
- Related: FR-060, FR-062

### DEC-A-002 — Core technology stack
- Status: Approved (PI) · Date: 2026-12-16
- Decision: Python 3.11+, Pydantic, Typer, Rich, sqlite3, Pytest, Ruff, Mypy, GitHub Actions; Windows and Linux.
- Related: NFR-001 to NFR-003

### DEC-A-003 — Application-independent core with plugins and adapters
- Status: Approved (PI) · Date: 2026-12-16
- Decision: Application knowledge lives in application plugins; tool report knowledge lives in tool adapters; the core is independent of both.
- Note: The specific plugin/adapter interfaces in [ARCHITECTURE.md](ARCHITECTURE.md) are still Proposed (DEC-P-001).

### DEC-A-004 — SHA-256 as mandatory hash
- Status: Approved (PI) · Date: 2026-12-16
- Related: FR-002, FIR-003

### DEC-A-005 — Five validation classifications
- Status: Approved (PI) · Date: 2026-12-16
- Decision: Validated, Partially Validated, Discrepancy Detected, Contradicted by Evidence, Unable to Validate. Criteria remain Proposed in [VALIDATION_RULES.md](VALIDATION_RULES.md).

### DEC-A-006 — Initial application focus: WhatsApp on Android and iOS
- Status: Approved (PI) · Date: 2026-12-16

### DEC-A-007 — No numerical confidence scores
- Status: Approved (PI) · Date: 2026-12-16
- Decision: No numerical confidence scores unless a scientifically defensible methodology is established and approved.
- Related: FR-045, RQ-009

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
- Proposal: The core opens working copies using the verified safe procedure (RQ-003) and passes handles to plugins.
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
| DEC-O-001 | Open-source license | TBD — permissive (e.g. Apache-2.0, MIT) vs copyleft (e.g. GPL-3.0); compatibility with any integrated tools to be checked | M0 (before public repo) |
| DEC-O-002 | Case workspace storage format | Files + JSON; SQLite case database; hybrid | Phase 1 start |
| DEC-O-003 | Packaging and build backend | TBD | Phase 1 start |
| DEC-O-004 | Location of knowledge documents | Repository `docs/`; separate site; both | Phase 1 start |
| DEC-O-005 | First MVP platform (Android or iOS) | Depends on dataset availability (RQ-002) | M1 |
| DEC-O-006 | HTML templating library | TBD, subject to license review | Phase 4 |
| DEC-O-007 | Governance and maintainer model | TBD | M0 |
| DEC-O-008 | Corpus storage for large binaries | Git LFS; release assets; external archive | Phase 2 |
| DEC-O-009 | macOS support | Yes / no / best-effort | M3 |

## 7. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Initial decision register created. |
