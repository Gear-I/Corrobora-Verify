# Project Overview

| Field | Value |
|---|---|
| Document version | 0.3.0 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [REQUIREMENTS.md](REQUIREMENTS.md) · [FORENSIC_PRINCIPLES.md](FORENSIC_PRINCIPLES.md) · [ROADMAP.md](ROADMAP.md) · [KNOWLEDGE_INDEX.md](KNOWLEDGE_INDEX.md) |

## 1. Background

Corrobora Verify started from a discussion in the digital forensics community about WhatsApp examinations. Different forensic tools, run against the same evidence, reported different message counts, different timestamps, and different numbers of deleted or recovered records.

When tools disagree, an examiner has to work out why. Today that is usually a manual, case-by-case effort: open the underlying databases, write ad hoc queries, and compare results by hand. The reasoning is rarely captured in a form another examiner can reproduce.

Corrobora Verify is a proposed open-source framework to make that work systematic, transparent and reproducible.

## 2. Mission

To reconcile forensic tool reports and help digital forensic examiners understand and explain their differences (DEC-A-026), by independently examining the underlying evidence and producing reproducible, evidence-based reports.

Corrobora Verify **complements** existing forensic tools. It does not replace them, rank them, or certify them.

## 3. Objectives

| ID | Objective |
|---|---|
| OBJ-1 | Compare outputs from multiple forensic tools for the same evidence. |
| OBJ-2 | Independently examine the underlying evidence (for example SQLite databases and their sidecar files). |
| OBJ-3 | Identify and classify discrepancies using defined, published rules. |
| OBJ-4 | Explain each discrepancy with verifiable evidence and stated limitations. |
| OBJ-5 | Preserve evidence provenance from source file to final report. |
| OBJ-6 | Support reproducible forensic research. |
| OBJ-7 | Improve transparency in forensic reporting. |
| OBJ-8 | Build an open, welcoming community of researchers, developers and examiners. |

## 4. Problem statement

Forensic tools that parse the same application data can produce different results because of, among other possible causes:

- different handling of deleted, historical, or reconstructed records;
- whether SQLite write-ahead log (WAL) content is considered;
- different timestamp interpretations or time zone handling;
- different definitions of what counts as a "message" (for example system events or calls);
- support for different application versions and schema variants;
- filtering, deduplication, or export choices in the tool's report.

These causes are **hypotheses** at this stage; the project will test them (see [RESEARCH_LOG.md](../research/RESEARCH_LOG.md)).

Examiners lack an open, documented method to:

1. reconcile records across tool reports;
2. check those records against the underlying evidence;
3. classify each difference consistently;
4. present the explanation in a form a peer or a court can reproduce.

Two common reasoning errors make the problem worse, and the project is designed to avoid both:

- treating agreement between tools as proof of accuracy;
- treating disagreement as proof that one tool is wrong.

## 5. Target audience

| Audience | Needs |
|---|---|
| Digital forensic examiners (law enforcement, private sector, defence experts) | Explain tool discrepancies in casework; produce defensible reports. |
| Forensic researchers and academics | Reproducible methods, synthetic datasets, published validation results. |
| Forensic tool developers | Independent feedback on parsing behaviour; regression references. |
| Quality managers and accreditation leads | Evidence of tool validation and documented methodology. |
| Open-source contributors | Clear, modular places to contribute code, research and datasets. |

## 6. Scope

### 6.1 Initial scope (Proposed)

- Applications: WhatsApp on Android and iOS.
- Evidence types: SQLite databases, SQLite WAL and other sidecar files, and associated media where relevant.
- Tool reports to investigate: ALEAPP, iLEAPP, Autopsy, WAInsight, Crush Forensics, generic CSV and JSON reports, and other tools with documented report formats. Status of each is tracked in [SUPPORTED_TOOLS.md](SUPPORTED_TOOLS.md); none is validated yet.
- Interface: command-line interface first.
- Outputs: structured JSON, CSV and HTML reports.

### 6.2 Long-term scope (Proposed)

- Additional applications such as Signal, Telegram and NINJA Workspace, each as a plugin.
- Additional forensic tool adapters.
- A graphical user interface, after the CLI is stable.
- A public, reproducible synthetic forensic corpus.
- A published validation methodology, potentially submitted to *DFIR Review*.

### 6.3 Explicitly out of scope

See the out-of-scope list in [REQUIREMENTS.md](REQUIREMENTS.md#7-out-of-scope-functionality).

## 7. Expected outcomes

| Outcome | Description |
|---|---|
| Open-source framework | An application-independent core with application plugins and tool adapters. |
| Validation methodology | A documented, peer-reviewable method for cross-tool validation ([VALIDATION_RULES.md](VALIDATION_RULES.md)). |
| Synthetic corpus | Reproducible datasets with known ground truth ([TESTING_STRATEGY.md](TESTING_STRATEGY.md)). |
| Plugin and adapter documentation | Guides that let others add applications and tools. |
| Reports | JSON, CSV and HTML reports with full provenance. |
| Regression suite | Automated tests that detect changes in tool or framework behaviour. |
| Research output | Technical documentation and a potential *DFIR Review* publication. |

## 8. Guiding principles (summary)

The full rules are in [FORENSIC_PRINCIPLES.md](FORENSIC_PRINCIPLES.md). In short:

- Never modify original evidence.
- Every conclusion is backed by evidence, an explanation and its limitations.
- "Validated" means consistent with the examined evidence. It does not prove that an event happened ([definition](VALIDATION_RULES.md#23-meaning-of-validated)).
- Verified findings are kept separate from hypotheses.
- Nothing is called "supported" until it has been tested.
- Only authorized or synthetic data is used.

## 9. Current status

The project is in **Phase 0: Research and Feasibility**. The current work is establishing documentation, reviewing existing research and tools, and designing experiments. No software has been implemented. See [ROADMAP.md](ROADMAP.md).

## 10. Open questions

- TBD: Governance model and maintainer roles.
- TBD: Degree of overlap with existing open-source projects (Phase 0 literature and tool review).
- TBD: Name and trademark clearance for "Corrobora Verify".
