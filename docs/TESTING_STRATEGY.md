# Testing Strategy

| Field | Value |
|---|---|
| Document version | 0.5.0 |
| Status | Draft — **Proposed** |
| Last updated | 2026-12-29 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [REQUIREMENTS.md](REQUIREMENTS.md#6-acceptance-criteria) · [VALIDATION_RULES.md](VALIDATION_RULES.md) · [RESEARCH_METHODOLOGY.md](RESEARCH_METHODOLOGY.md) · [CONTRIBUTING.md](../CONTRIBUTING.md) |

## 1. Goals

1. Prove the framework never alters evidence.
2. Prove results are deterministic and reproducible.
3. Prove outputs match ground truth on known datasets.
4. Detect behaviour changes in the framework, plugins, adapters and upstream tools.
5. Run identically on Windows and Linux.

## 2. Test levels

### 2.1 Unit testing

- Framework: Pytest (Mandated, PI).
- Scope: pure functions — hashing, timestamp conversion, identifier normalization, matching tiers, classification rules, report rendering.
- Every `VR-` rule in [VALIDATION_RULES.md](VALIDATION_RULES.md) has at least one positive and one negative unit test.
- Timestamp converters tested at boundaries: epoch zero, negative values, leap years, DST transitions, precision limits.
- Property-based testing (e.g. Hypothesis library): Proposed, subject to dependency review.
- Coverage target: TBD (proposal: ≥ 90% line coverage for `core/` and `models/`).

### 2.2 Integration testing

- End-to-end CLI runs on synthetic datasets: create case → ingest → import → validate → export.
- Plugin loading and schema detection against fixture databases.
- Adapter parsing against fixture reports (fabricated per Approach D in [RESEARCH_METHODOLOGY.md](RESEARCH_METHODOLOGY.md#4-synthetic-dataset-generation), clearly labelled).

### 2.3 Regression testing

- **Golden reports:** for each corpus dataset, a reviewed JSON report is stored. CI compares new output with the golden file (excluding run metadata). Any change requires an explicit, reviewed golden-file update with a justification in the PR.
- **Upstream tool regression:** when a new version of a supported tool is released, re-run the cross-tool validation and record differences in [SUPPORTED_TOOLS.md](SUPPORTED_TOOLS.md).
- Every fixed bug gets a regression test.

## 3. Test data rules

- **No real evidence or client data, ever** (FIR-013).
- **New tests use public test images only, no synthetic or fabricated data** (DEC-A-031). Name the image by link and SHA-256, and check the hash before use.
- The image, files from it and output that shows its contents are never committed. A test whose image is missing, as in CI, is reported as skipped.
- Parts of this document written before DEC-A-031 still plan synthetic data: sections 2.2, 2.3, 4, 5 and 7.1. They are under revision and must not be followed for new test data.

## 4. Synthetic forensic corpus

The corpus is a versioned collection of datasets with ground truth.

| Element | Content |
|---|---|
| Dataset ID | `DS-NNN` |
| Datasheet | Creation method (A/B/C/D), devices, OS and app versions, script, acquisition, hashes, license, limitations |
| Evidence files | Acquired or fabricated files (where redistributable) |
| Ground truth | Machine-readable expected events (format TBD: JSON or CSV with a published schema) |
| Tool reports | Reports from pinned tool versions (where license permits) |
| Golden output | Reviewed Corrobora Verify report |

### 4.1 Corpus coverage goals (Proposed)

- Direct and group conversations.
- Text, media, system events.
- Deleted messages (deleted at different times relative to database checkpoints — research-dependent).
- Edited messages, if the application supports it.
- Multiple time zones and DST transitions on the device.
- A seeded one-hour offset in a tool report (AC-11).
- Seeded ambiguous cases (e.g. identical messages sent within the same second). These must not be reported as `duplicate` (AC-18).
- Hostile content: formulas, HTML, scripts and control characters in message text and file names (AC-16).
- Unicode edge cases (emoji, RTL text, combining characters).

### 4.2 Identifier conventions

- Fictional names only.
- Phone numbers (DEC-A-016): fabricated data uses ranges reserved for fictional or testing use. Scripted real-app data may use numbers the project controls, recorded in the datasheet.
- Before the first dataset is published, decide whether identifiers must be replaced (DEC-O-010). Replacing them changes file hashes, so the result is a separate derived dataset.
- Large binary datasets: storage location TBD (Git LFS, release assets or external archive — license and size review needed).

## 5. Ground-truth validation

For each corpus dataset, CI checks:

- every ground-truth event is accounted for: matched, reported missing, or explained as not representable in evidence (AC-05);
- no extra records appear without being reported as extra;
- seeded ambiguous cases appear in the manual review queue (AC-06);
- timestamp normalization matches ground truth within the documented precision.

Discrepancies between the framework and ground truth are framework defects or ground-truth errors — investigated, never silently accepted.

## 6. Determinism testing

- Run the pipeline twice (and in different working directories, and with shuffled input file order) and compare reports byte-for-byte (excluding run metadata) (AC-03).
- Run on Windows and Linux and compare reports.

## 7. Evidence integrity testing

| Test | Expectation |
|---|---|
| Hash originals before and after a full run | Unchanged (AC-01). |
| Make original files read-only at OS level, then run | Run succeeds; no write attempts. |
| Tamper with a reference copy mid-run | Run stops with an integrity error (AC-02). |
| Analysis copy changes during a run | Change logged; run continues (AC-12). |
| SQLite asked to open an original or reference copy | Refused. |
| Database with WAL and SHM sidecars | Original and reference sidecars unchanged; analysis-copy changes logged. |
| Database beside a WAL from a different database | Report states that the match was not established (AC-14). Detection is not expected (DEC-A-021). |
| File system timestamp check on originals | Modification times unchanged. Access-time behaviour depends on OS/mount settings — recorded, not asserted (TBD). |
| Static check | No code path opens evidence paths with write modes (lint rule or test, implementation TBD). |

### 7.1 Hostile input testing

Evidence and tool reports are untrusted (DEC-A-022).

- Crafted SQLite files: malformed pages, oversized values, and unexpected views and triggers (AC-17).
- Crafted reports: malformed, deeply nested and very large JSON and CSV files, and path traversal in names.
- Parser fuzzing, with every crash kept as a regression case. Fuzzing tool: TBD, subject to dependency review.

All test files are fabricated.

## 8. Cross-platform compatibility

- GitHub Actions matrix: Windows and Ubuntu (latest), Python 3.11 and the newest supported Python. macOS: TBD.
- Tests cover path handling (separators, long paths on Windows, Unicode file names), line endings in CSV output, and locale-independent number/date formatting.
- The SQLite library version bundled with Python differs across platforms; tests record `sqlite3.sqlite_version` and any version-dependent behaviour is documented.

## 9. Independent community validation

- Publish corpus datasets and golden reports (where licensing allows) so others can reproduce results.
- Invite examiners to run Corrobora Verify on their own authorized datasets and submit **findings, not data**, via a validation report issue template (TBD).
- Track independent reproductions in [RESEARCH_LOG.md](../research/RESEARCH_LOG.md).
- Milestone M4 requires at least one independent reproduction (DEC-A-019; see [ROADMAP.md](ROADMAP.md)). An M3 release without one is a pre-release.

## 10. CI quality gates

These gates apply to pull requests that change code, once CI exists (DEC-A-024). Documentation and research pull requests follow the checklist in [CONTRIBUTING.md](../CONTRIBUTING.md#8-pull-request-requirements).

A code pull request merges only if: Ruff passes, Mypy passes, all Pytest suites pass on all matrix platforms, golden-report changes are justified and reviewed, and documentation is updated where behaviour changes.
