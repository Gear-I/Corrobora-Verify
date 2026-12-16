# Corrobora Verify — Knowledge Index

| Field | Value |
|---|---|
| Document version | 0.1.0 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |

## Purpose

This index lists every project knowledge document, what each one is for, and how they relate. Together these files are the project's source of truth for research, development, testing, documentation, and community collaboration.

No software has been implemented. Nothing in this set claims that any application, database schema, or forensic tool report format is supported.

## Status conventions used across all documents

| Marker | Meaning |
|---|---|
| **Proposed** | Suggested by the documentation; not yet approved by the project maintainer. |
| **Approved** | Accepted by the maintainer, or mandated by the project instructions. Recorded in [DECISIONS.md](DECISIONS.md). |
| **Verified finding** | Confirmed by a documented, reproducible experiment logged in [RESEARCH_LOG.md](../research/RESEARCH_LOG.md). |
| **Hypothesis** | Plausible but not yet confirmed by this project. Must not be relied on in software or reports. |
| **Not yet validated** | An integration or format the project intends to examine but has not tested. |
| **TBD** | An open question that needs a decision or research. |

## Document catalogue

| # | Document | Purpose | Primary audience |
|---|---|---|---|
| 1 | [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) | Background, mission, problem statement, scope, outcomes | Everyone |
| 2 | [REQUIREMENTS.md](REQUIREMENTS.md) | Functional, nonfunctional, forensic integrity and MVP requirements; acceptance criteria | Developers, reviewers |
| 3 | [FORENSIC_PRINCIPLES.md](FORENSIC_PRINCIPLES.md) | The forensic rules every component, contribution and report must follow | Everyone |
| 4 | [ARCHITECTURE.md](ARCHITECTURE.md) | Proposed system design, plugin and adapter architecture, data flow, repository layout | Developers |
| 5 | [ROADMAP.md](ROADMAP.md) | Phases, milestones, priorities, dependencies, milestone acceptance criteria | Maintainers, contributors |
| 6 | [RESEARCH_METHODOLOGY.md](RESEARCH_METHODOLOGY.md) | How research, experiments, ground truth and reproduction are carried out | Researchers |
| 7 | [DATA_MODEL.md](DATA_MODEL.md) | Proposed normalized models for artifacts, provenance, discrepancies and validation results | Developers, plugin authors |
| 8 | [VALIDATION_RULES.md](VALIDATION_RULES.md) | Classification definitions, matching methodology, discrepancy detection, manual review | Developers, examiners |
| 9 | [TESTING_STRATEGY.md](TESTING_STRATEGY.md) | Test levels, synthetic corpus, ground-truth and integrity testing | Developers, testers |
| 10 | [SUPPORTED_TOOLS.md](SUPPORTED_TOOLS.md) | Proposed tool integrations and their (unvalidated) status | Developers, examiners |
| 11 | [CONTRIBUTING.md](../CONTRIBUTING.md) | How to contribute code, research, datasets and plugins responsibly | Contributors |
| 12 | [RESEARCH_LOG.md](../research/RESEARCH_LOG.md) | Templates and running record of literature, experiments, findings and hypotheses | Researchers |
| 13 | [DECISIONS.md](DECISIONS.md) | Architectural decision records: approved, proposed, rejected, outstanding | Maintainers |
| 14 | [CLAUDE.md](../CLAUDE.md) | Persistent instructions for Claude Code working in the repository | AI assistants, maintainers |
| 15 | KNOWLEDGE_INDEX.md | This index | Everyone |

## Relationships

```mermaid
flowchart TD
    PO[PROJECT_OVERVIEW] --> REQ[REQUIREMENTS]
    FP[FORENSIC_PRINCIPLES] --> REQ
    FP --> VR[VALIDATION_RULES]
    FP --> RM[RESEARCH_METHODOLOGY]
    REQ --> ARCH[ARCHITECTURE]
    REQ --> RD[ROADMAP]
    ARCH --> DM[DATA_MODEL]
    DM --> VR
    VR --> TS[TESTING_STRATEGY]
    RM --> RL[RESEARCH_LOG]
    RM --> TS
    RL --> ST[SUPPORTED_TOOLS]
    ARCH --> ST
    ARCH --> DEC[DECISIONS]
    REQ --> DEC
    CON[CONTRIBUTING] --> FP
    CON --> TS
    CON --> RM
    CL[CLAUDE.md] --> FP
    CL --> CON
    CL --> DEC
```

Reading the diagram: an arrow from A to B means B depends on, implements, or must stay consistent with A.

### Single sources of truth

To avoid duplication, each topic has one owning document. Other documents link to it rather than restating it.

| Topic | Owning document |
|---|---|
| Forensic integrity rules | [FORENSIC_PRINCIPLES.md](FORENSIC_PRINCIPLES.md) |
| Requirement IDs (FR, NFR, FIR, MVP) | [REQUIREMENTS.md](REQUIREMENTS.md) |
| Validation classifications and their criteria | [VALIDATION_RULES.md](VALIDATION_RULES.md) |
| Entity and field definitions | [DATA_MODEL.md](DATA_MODEL.md) |
| Tool integration status | [SUPPORTED_TOOLS.md](SUPPORTED_TOOLS.md) |
| Decision status (approved / proposed / rejected) | [DECISIONS.md](DECISIONS.md) |
| Verified findings and hypotheses | [RESEARCH_LOG.md](../research/RESEARCH_LOG.md) |
| Phases and milestones | [ROADMAP.md](ROADMAP.md) |

## Suggested reading order

1. New to the project: PROJECT_OVERVIEW → FORENSIC_PRINCIPLES → ROADMAP → CONTRIBUTING.
2. Developers: add REQUIREMENTS → ARCHITECTURE → DATA_MODEL → VALIDATION_RULES → TESTING_STRATEGY → DECISIONS.
3. Researchers: add RESEARCH_METHODOLOGY → RESEARCH_LOG → SUPPORTED_TOOLS.

## Document maintenance

- Every document carries a version, status and last-updated date in its header table.
- Versions follow `MAJOR.MINOR.PATCH`: patch for wording, minor for added content, major for changes to approved requirements or decisions.
- A document moves from **Draft** to **Approved** only by maintainer sign-off, recorded in [DECISIONS.md](DECISIONS.md).
- TBD: whether this knowledge set lives in the repository's `docs/` folder, a separate documentation site, or both (see DEC-O-004 in [DECISIONS.md](DECISIONS.md)).
