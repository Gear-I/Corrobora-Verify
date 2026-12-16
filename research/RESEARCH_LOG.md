# Research Log

| Field | Value |
|---|---|
| Document version | 0.1.0 |
| Status | Active — living document |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [RESEARCH_METHODOLOGY.md](../docs/RESEARCH_METHODOLOGY.md) · [SUPPORTED_TOOLS.md](../docs/SUPPORTED_TOOLS.md) · [DECISIONS.md](../docs/DECISIONS.md) · [FORENSIC_PRINCIPLES.md](../docs/FORENSIC_PRINCIPLES.md) |

This log is the single place where research questions, literature, experiments, verified findings and hypotheses are recorded. Other documents cite entries by ID.

**Current state: no verified findings exist.** Every statement about WhatsApp storage or tool behaviour in this project is a hypothesis until it appears in section 5.

## 1. ID scheme

| Prefix | Item |
|---|---|
| RQ | Research question |
| LIT | Literature source |
| EXP | Experiment |
| DS | Dataset |
| VF | Verified finding |
| HYP | Hypothesis |
| REF | Reference |

## 2. Log entry template

```markdown
### <ID> — <short title>
- Date: YYYY-MM-DD
- Author: <name or handle>
- Type: RQ | LIT | EXP | DS | VF | HYP
- Status: Open | In progress | Supported | Refuted | Inconclusive | Superseded
- Related: <IDs>
- Environment: <device, OS, app version, tool versions> (experiments only)
- Summary: <2–5 sentences>
- Evidence / data: <dataset IDs, file hashes, outputs>
- Limitations: <scope, versions, assumptions>
- Reproduced by: <name, date, result> (VF only)
- References: <REF IDs>
```

## 3. Literature review tracking

| ID | Citation | Topic | Platforms / versions | Claim(s) relevant to project | Reproducible? | Status for this project |
|---|---|---|---|---|---|---|
| LIT-001 | TBD | | | | | Not started |

Review not yet started. Search plan in [RESEARCH_METHODOLOGY.md](../docs/RESEARCH_METHODOLOGY.md#2-literature-review-methodology).

### 3.1 Overlap analysis tracking

| Project / tool | Purpose | License | Compares tool outputs? | Validates against raw evidence? | Relationship to Corrobora Verify |
|---|---|---|---|---|---|
| TBD | | | | | |

## 4. Experiment tracking

| ID | Title | RQ | Dataset | Status | Result | Reproduced? |
|---|---|---|---|---|---|---|
| EXP-001 | Safe read-only SQLite open without altering DB, WAL or SHM | RQ-003 | Fabricated test DBs | Planned | — | — |
| EXP-002 | Timestamp encoding verification on an authorized/synthetic WhatsApp dataset | RQ-004 | TBD | Planned | — | — |

### 4.1 Dataset register

| ID | Description | Method | Status |
|---|---|---|---|
| DS-001 | TBD — first scripted WhatsApp dataset | A (scripted real-app activity) | Planning; depends on RQ-002 |

## 5. Verified findings

| ID | Finding | Evidence | Scope / limitations | Reproduced by |
|---|---|---|---|---|
| — | *None yet.* | | | |

A finding moves here only after its experiment is complete and reproduced per [RESEARCH_METHODOLOGY.md](../docs/RESEARCH_METHODOLOGY.md#7-independent-reproduction).

## 6. Hypotheses

| ID | Hypothesis | Basis | Test plan | Status |
|---|---|---|---|---|
| HYP-001 | Differences in WhatsApp message counts between tools are partly explained by differing inclusion of deleted, WAL-resident, system or call records. | Community discussion that motivated the project | Cross-tool comparison on DS-001 with ground truth | Open |
| HYP-002 | WhatsApp timestamps are stored as Unix epoch milliseconds on Android and Apple absolute time (seconds since 2001-01-01 UTC) on iOS. | Commonly reported in practitioner literature; not yet checked by this project | EXP-002 | Open |
| HYP-003 | Some tool reports display timestamps converted to a local time zone without stating it. | General observation in forensic practice | Inspect reports of pinned tool versions produced from DS-001 | Open |
| HYP-004 | The main WhatsApp message databases are commonly identified as `msgstore.db` (Android) and `ChatStorage.sqlite` (iOS), and their schemas vary across app versions. | Commonly reported in practitioner literature; not yet checked by this project | Examine authorized/synthetic datasets across app versions | Open |
| HYP-005 | Records present only in a WAL file may be absent from reports of tools that do not process WAL content. | General SQLite forensic knowledge | Controlled experiment with uncheckpointed WAL | Open |

## 7. Unresolved research questions

| ID | Question | Priority | Blocks |
|---|---|---|---|
| RQ-001 | What prior research and tools already address cross-tool validation of messaging artifacts, and where does Corrobora Verify overlap? | High | M0 |
| RQ-002 | How can authorized or synthetic WhatsApp datasets be produced legally and reproducibly (devices, accounts, acquisition, terms of service)? | High | M0, DS-001 |
| RQ-003 | What procedure opens SQLite working copies read-only without altering the database, WAL or SHM, on Windows and Linux with Python's `sqlite3`? | High | M0, Phase 1 |
| RQ-004 | Which timestamp encodings and precisions are used, by platform and app version? | High | Plugin |
| RQ-005 | What time tolerances (T1/T2) are defensible for composite record matching? | Medium | Matching rules |
| RQ-006 | Which record identifiers are stable and exported by each candidate tool? | Medium | Adapters |
| RQ-007 | How can deleted and historical records be detected reliably and labelled consistently? | Medium | Phase 4 |
| RQ-008 | What licensing terms govern studying and publishing outputs from each candidate tool? | Medium | Adapters, corpus |
| RQ-009 | Is any numerical uncertainty measure scientifically defensible for classification? | Low | DEC-A-007 review |

## 8. References

| ID | Reference | Accessed |
|---|---|---|
| REF-001 | TBD | |

Citation style: TBD (APA or IEEE).

## 9. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Log created with initial hypotheses and research questions. |
