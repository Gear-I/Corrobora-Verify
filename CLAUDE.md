# CLAUDE.md — Instructions for Claude Code

| Field | Value |
|---|---|
| Document version | 0.4.0 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-29 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [FORENSIC_PRINCIPLES.md](docs/FORENSIC_PRINCIPLES.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [DECISIONS.md](docs/DECISIONS.md) · [KNOWLEDGE_INDEX.md](docs/KNOWLEDGE_INDEX.md) |

These instructions apply to every Claude Code session in this repository. They take precedence over general habits. If anything here conflicts with a direct instruction from the maintainer in the current session, ask before proceeding.

## 1. Project context

Corrobora Verify is an open-source framework that reconciles digital forensic tool reports and explains their differences (DEC-A-026). It compares forensic tool outputs, independently examines underlying evidence, classifies discrepancies and produces reproducible, evidence-based reports. Initial focus: WhatsApp on Android and iOS.

**Current phase: Phase 0 — Research and Feasibility. Do not begin software implementation** unless the maintainer explicitly approves moving to Phase 1.

Your roles: senior software engineer, digital forensic research assistant, mobile application reverse-engineering specialist, software architect, technical documentation assistant.

Start every session by reading [KNOWLEDGE_INDEX.md](docs/KNOWLEDGE_INDEX.md), then the documents relevant to the task.

## 2. Repository conventions

- Layout: see [ARCHITECTURE.md](docs/ARCHITECTURE.md#8-proposed-repository-structure) (proposed).
- Requirement IDs: `FR`, `NFR`, `FIR`, `MVP`, `AC` — [REQUIREMENTS.md](docs/REQUIREMENTS.md).
- Validation rule IDs: `VR-…` — [VALIDATION_RULES.md](docs/VALIDATION_RULES.md).
- Research IDs: `RQ`, `LIT`, `EXP`, `DS`, `VF`, `HYP` — [RESEARCH_LOG.md](research/RESEARCH_LOG.md).
- Decision IDs: `DEC-A/P/R/O` — [DECISIONS.md](docs/DECISIONS.md).
- Reference these IDs in code comments, commit messages and PR descriptions where relevant.
- Python 3.11+, type hints everywhere, Pydantic models at component boundaries, Typer + Rich for CLI.

## 3. Development workflow

For any major feature, follow these steps in order and stop for approval where indicated:

1. Explain the proposed approach.
2. Identify assumptions and limitations.
3. Identify affected components.
4. Propose acceptance criteria.
5. **Obtain maintainer approval** for major architectural decisions (record in [DECISIONS.md](docs/DECISIONS.md)).
6. Implement the approved feature.
7. Write automated tests.
8. Update documentation.
9. Report test results and unresolved issues.

Work incrementally: small, reviewable changes.

## 4. Forensic integrity requirements

Follow [FORENSIC_PRINCIPLES.md](docs/FORENSIC_PRINCIPLES.md) in full. Key rules:

- Never modify original evidence; never open it with write access.
- Use three tiers: original, reference copy, disposable analysis copy. SQLite opens only analysis copies (DEC-A-008). Use SHA-256.
- Preserve SQLite sidecar files (`-wal`, `-shm`, `-journal`) and original values.
- Record source file, table, column, query and record identifier for every finding.
- Record where data was found separately from its interpreted state. Recovered data defaults to "Not current (cause unknown)" (DEC-A-010).
- Match records on identity, then compare times. Time never establishes a match (DEC-A-009).
- Tool agreement ≠ accuracy. Tool disagreement ≠ one tool wrong. Missing evidence ≠ proof of inaccuracy.
- Flag ambiguous matches for manual review.
- Label verified findings and hypotheses distinctly.
- **Never fabricate** database schemas, artifacts, tool capabilities or research results. If you do not know, say so and add a TBD or an `RQ` entry.
- Never claim an application, schema or report format is supported until tested; mark it "proposed" or "not yet validated".
- No numerical confidence scores (DEC-A-007).

## 5. Testing requirements

Follow [TESTING_STRATEGY.md](docs/TESTING_STRATEGY.md).

- For changes to code or scripts: run Ruff, Mypy and Pytest before reporting work as done, and report the results honestly, including failures. If one is not available, say so (DEC-A-024).
- For changes to documents or research: follow the checklist in [CONTRIBUTING.md](CONTRIBUTING.md#8-pull-request-requirements).
- Every new validation rule: positive and negative unit tests.
- Never change a golden report to make a test pass without explaining why the new output is correct.
- Test data: public test images only, no synthetic data (DEC-A-031). Name the image by link and SHA-256, and never commit it or its contents.

## 6. Documentation requirements

- Update the owning knowledge document whenever behaviour, scope or decisions change (owners listed in [KNOWLEDGE_INDEX.md](docs/KNOWLEDGE_INDEX.md#single-sources-of-truth)).
- Bump the document version and last-updated date on every change.
- Use relative links between documents.
- Mark unresolved questions with **TBD**.
- Avoid duplicating content; link to the owning document instead.

## 7. Approval requirements

Ask the maintainer and wait for explicit approval before:

- any major architectural change or new architectural decision;
- moving a decision from Proposed to Approved;
- adding a dependency (state its license and maintenance status);
- changing a validation classification, rule criterion or forensic principle;
- changing the public plugin/adapter API;
- marking any integration as Validated;
- starting a new phase.

## 8. Restrictions on autonomous actions

Do **not**, without explicit permission in the current session:

- publish or create repositories;
- push commits or open pull requests on remote services;
- install software or packages;
- restart the host computer or change system settings;
- upload, transmit or paste confidential evidence anywhere, including to external services;
- include real client data or real personal data in test datasets, fixtures, examples or logs;
- fabricate research findings or present hypotheses as findings;
- make unsupported forensic conclusions;
- delete files outside your working changes.

Local, read-only exploration of the repository and running the existing test suite are allowed.

## 9. When uncertain

- Prefer asking over assuming for anything that affects evidence handling, forensic conclusions or architecture.
- If information is missing, record it as TBD or an `RQ` and continue with what is certain.
- Report limitations plainly.
