# Roadmap

| Field | Value |
|---|---|
| Document version | 0.3.0 |
| Status | Draft — **Proposed**; dates intentionally omitted until Phase 0 completes |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [REQUIREMENTS.md](REQUIREMENTS.md) · [ARCHITECTURE.md](ARCHITECTURE.md) · [RESEARCH_METHODOLOGY.md](RESEARCH_METHODOLOGY.md) · [SUPPORTED_TOOLS.md](SUPPORTED_TOOLS.md) · [DECISIONS.md](DECISIONS.md) |

## 1. Overview

```mermaid
flowchart LR
    P0[Phase 0<br/>Research & Feasibility] --> P1[Phase 1<br/>Core Foundation]
    P1 --> P2[Phase 2<br/>First Plugin & Adapters]
    P2 --> P3[Phase 3<br/>MVP Release]
    P3 --> P4[Phase 4<br/>Breadth & Hardening]
    P4 --> P5[Phase 5<br/>v1.0 & Publication]
    P5 --> P6[Phase 6<br/>Expansion]
```

Each phase ends with a milestone review. A phase does not start until the previous milestone's acceptance criteria are met and the maintainer approves.

## 2. Phases and milestones

### Phase 0 — Research and Feasibility *(current)*

**Goal:** Establish whether and how the project is feasible, without writing product code.

| Deliverable | Notes |
|---|---|
| Project knowledge documents | This set. |
| Literature and tool review | Prior work, overlap with existing projects. |
| Dataset strategy | How authorized/synthetic WhatsApp datasets will be produced. |
| Dataset production plan | Owner, equipment and steps (DEC-A-011). Owner TBD. |
| Schema research plan | Experiments to verify WhatsApp database structures. |
| Tool report format survey | Documented formats for each candidate tool. |
| Key decisions | License (done, DEC-A-012), workspace format, safe SQLite open procedure. |

**Milestone M0 — Feasibility review. Acceptance criteria:**

- [ ] Knowledge documents approved by the maintainer.
- [ ] Literature review logged in [RESEARCH_LOG.md](../research/RESEARCH_LOG.md) with references.
- [ ] Overlap analysis completed; go/no-go or scope adjustment recorded in [DECISIONS.md](DECISIONS.md).
- [ ] At least one viable path to an authorized or synthetic WhatsApp dataset documented.
- [x] License decision made: MIT (DEC-A-012).
- [ ] Dataset production plan has an owner and equipment list.
- [ ] Safe read-only SQLite procedure verified experimentally (RQ-003).

### Phase 1 — Core Foundation

**Goal:** Application-independent core with integrity guarantees.

Scope: case manager, ingestion, hashing, working copies, provenance ledger, schema fingerprinting, base Pydantic models, internal plugin and adapter interfaces (DEC-A-028; no real plugins), CI.

**Milestone M1 — Core alpha. Acceptance criteria:**

- [ ] AC-01, AC-02, AC-08 and AC-09 in [REQUIREMENTS.md](REQUIREMENTS.md#6-acceptance-criteria) pass.
- [ ] Integrity test suite ([TESTING_STRATEGY.md](TESTING_STRATEGY.md#7-evidence-integrity-testing)) passes on Windows and Linux.
- [ ] Internal plugin and adapter interface documented with a toy example plugin on a toy (non-WhatsApp) schema.

### Phase 2 — First Plugin and Adapters

**Goal:** One WhatsApp Android plugin for one verified schema variant; first adapters (DEC-A-011, DEC-A-013).

Dependencies: verified schema findings from Phase 0/1 research; synthetic dataset with ground truth.

**Milestone M2 — Plugin beta. Acceptance criteria:**

- [ ] Plugin extracts records from the synthetic dataset with every ground-truth record accounted for (AC-05).
- [ ] Generic CSV/JSON adapter working with a documented mapping.
- [ ] ALEAPP adapter validated against a pinned tool version on the same dataset.
- [ ] Each supported schema signature references a verified finding.

### Phase 3 — MVP Release

**Goal:** First usable release meeting MVP-01 to MVP-08.

**Milestone M3 — MVP (v0.1.0). Acceptance criteria:**

- [ ] All MVP requirements met.
- [ ] AC-03 to AC-07 and AC-10 pass.
- [ ] Validated scope and limitations published.
- [ ] If no independent reproduction exists yet, the release is marked as a pre-release and says so (DEC-A-019).

### Phase 4 — Breadth and Hardening

Scope: WhatsApp on iOS, ZIP/TAR/backup container input (DEC-A-017), more tool adapters, HTML reports, import of results from recovery tools (DEC-A-029), performance work, community regression contributions.

**Milestone M4 — Beta. Acceptance criteria:**

- [ ] At least one independent reproduction of results by someone outside the core team (DEC-A-019).
- TBD at M3 review: further criteria.

### Phase 5 — v1.0 and Publication

Scope: stable plugin/adapter APIs, published JSON report schema, full documentation, methodology paper (potential *DFIR Review* submission).

**Milestone M5 — v1.0. Acceptance criteria:** TBD at M4 review.

### Phase 6 — Expansion

Candidates: Signal, Telegram, NINJA Workspace and other applications; GUI evaluation. Each new application repeats the research requirements in [RESEARCH_METHODOLOGY.md](RESEARCH_METHODOLOGY.md).

## 3. Feature priorities

| Priority | Feature | Phase |
|---|---|---|
| P0 | Evidence integrity (hashing, working copies, verification) | 1 |
| P0 | Provenance ledger | 1 |
| P0 | Plugin and adapter interfaces (internal, DEC-A-028) | 1 |
| P1 | Deterministic matching + five classifications | 2–3 |
| P1 | Generic CSV/JSON adapter | 2 |
| P1 | First WhatsApp plugin (Android) | 2 |
| P1 | JSON + CSV reports | 3 |
| P1 | ALEAPP adapter | 2 |
| P2 | Other named-tool adapters (iLEAPP, Autopsy, others) | 4 |
| P2 | HTML reports | 4 |
| P2 | Import of results from recovery tools (DEC-A-029) | 4 (research-dependent) |
| P3 | Additional applications | 6 |
| P3 | GUI | 6 (after CLI v1.0) |

## 4. Dependencies

```mermaid
flowchart TD
    D1[Authorized / synthetic datasets] --> D3[Verified schema findings]
    D2[Safe SQLite open procedure] --> C1[Core ingestion]
    D3 --> PL[WhatsApp plugin]
    C1 --> PL
    D4[Pinned tool versions + report samples] --> AD[Tool adapters]
    GT[Ground truth] --> VAL[Validation engine tests]
    PL --> VAL
    AD --> VAL
    LIC[License decision] --> PUB[Public repository]
```

| Dependency | Blocks | Risk |
|---|---|---|
| Authorized/synthetic WhatsApp datasets | Plugin, validation, testing | High — generating realistic data requires real devices and app installs; TBD. |
| Tool availability and licensing | Adapters | Medium — commercial tools may restrict use or redistribution of reports. |
| Maintainer approvals | Every phase | Low |
| License decision | Public repository | Resolved (DEC-A-012) |

## 5. Potential community contributions

| Area | Example contributions | Earliest phase |
|---|---|---|
| Research | Literature summaries, schema observations from authorized data | 0 |
| Datasets | Synthetic dataset generation scripts, ground-truth annotation | 0–2 |
| Peer review | Reviewing this documentation, methodology and findings | 0 |
| Tool expertise | Documenting report formats for tools they use | 0–2 |
| Code | Core features, adapters, plugins | 1+ |
| Testing | Cross-platform testing, regression cases | 1+ |
| Documentation | Tutorials, translations | 3+ |

See [CONTRIBUTING.md](../CONTRIBUTING.md).
