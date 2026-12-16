# Supported Tools

| Field | Value |
|---|---|
| Document version | 0.1.0 |
| Status | Draft — **no integration is validated**; all entries are Proposed |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [ARCHITECTURE.md](ARCHITECTURE.md#5-forensic-tool-adapter-architecture) · [RESEARCH_METHODOLOGY.md](RESEARCH_METHODOLOGY.md#6-cross-tool-validation-methodology) · [RESEARCH_LOG.md](../research/RESEARCH_LOG.md) · [DATA_MODEL.md](DATA_MODEL.md) |

> **Important.** Corrobora Verify does not currently support any forensic tool. This document lists tools the project intends to investigate. Descriptions of tool capabilities are limited to what is needed to plan research and must be verified against official documentation and pinned tool versions before any adapter is written. Nothing here is a statement of what a tool can or cannot do.

## 1. Integration status definitions

| Status | Meaning |
|---|---|
| **Proposed** | Listed for investigation; no research done yet. |
| **Researching** | Report formats and licensing being documented. |
| **Prototype** | Adapter code exists but is not validated against ground truth. Outputs marked "unvalidated". |
| **Validated** | Adapter tested against a ground-truth corpus dataset for the listed tool version(s) and report format(s). |
| **Deprecated** | No longer maintained or superseded. |

An adapter is "Validated" only for the exact tool versions and report formats listed. A new tool version is "not yet validated" until re-tested.

## 2. Summary

| Tool | Platform focus (to verify) | Status | Report formats to investigate | Licensing / access to verify |
|---|---|---|---|---|
| ALEAPP | Android | Proposed | TBD — survey HTML and tabular exports of a pinned version | Open-source; license TBD (verify in repository) |
| iLEAPP | iOS | Proposed | TBD — survey HTML and tabular exports of a pinned version | Open-source; license TBD (verify in repository) |
| Autopsy | Multi-platform forensic platform | Proposed | TBD — survey report modules and case data of a pinned version | Open-source; license TBD (verify) |
| WAInsight | TBD | Proposed | TBD | TBD |
| Crush Forensics | TBD | Proposed | TBD | TBD |
| Generic CSV / JSON | Any | Proposed | User-mapped CSV and JSON | N/A |
| Direct SQLite / WAL examination | Evidence, not a tool report | Proposed (core capability) | SQLite databases and sidecars | N/A |

## 3. Tool notes

### 3.1 ALEAPP

- **What is known:** ALEAPP (Android Logs, Events, And Protobuf Parser) is an open-source Python project in the "LEAPP" family, widely used for Android artifact parsing.
- **To research:** which WhatsApp artifacts it parses for a pinned version; which report outputs it produces and whether they are machine-readable; how it represents timestamps and time zones; whether it reads WAL content; how it labels deleted records; whether its output includes source file and record identifiers.
- **Known limitations:** TBD.

### 3.2 iLEAPP

- **What is known:** iLEAPP is the iOS counterpart in the LEAPP family, also open-source Python.
- **To research:** same questions as ALEAPP, for iOS WhatsApp artifacts.
- **Known limitations:** TBD.

### 3.3 Autopsy

- **What is known:** Autopsy is an open-source digital forensics platform built on The Sleuth Kit.
- **To research:** whether and how it parses WhatsApp data for a pinned version (core modules vs third-party modules); which report or export mechanisms give machine-readable output; whether direct access to its case data is appropriate or whether only exported reports should be used.
- **Known limitations:** TBD.

### 3.4 WAInsight

- **What is known:** Not yet researched by this project. No capability claims are made.
- **To research:** developer, license, availability, platforms, report formats, version history.
- **Known limitations:** TBD.

### 3.5 Crush Forensics

- **What is known:** Not yet researched by this project. No capability claims are made.
- **To research:** developer, license, availability, platforms, report formats, version history; terms governing study and publication of outputs.
- **Known limitations:** TBD.

### 3.6 Generic CSV and JSON

- **Purpose:** let examiners import reports from any tool by supplying a column/field mapping.
- **Planned behaviour:** mapping file declares which source fields map to which normalized fields, the timestamp encoding and time zone of each time field, and the record state if the tool provides one. The mapping is hashed and recorded in provenance.
- **Known limitations (expected):** accuracy depends on the user's mapping; tools that do not export identifiers limit matching to composite tiers (see [VALIDATION_RULES.md](VALIDATION_RULES.md#32-match-tiers-proposed)).

### 3.7 Other tools

Additional tools may be added where a documented report format exists. Candidates are proposed through a "new tool integration" issue (see [CONTRIBUTING.md](../CONTRIBUTING.md)) with: tool name, version, license, documented report format, and a sample report produced from synthetic data.

## 4. Supported report formats

None yet. When an adapter reaches Validated status, this section will list per tool: tool version(s), report format and version, file extension, detection signature, fields mapped, and the corpus dataset IDs used for validation.

## 5. Known limitations (project-wide)

- Commercial tools may restrict redistribution of reports; corpus inclusion is per-license (TBD).
- Tools change output formats between versions; adapters are version-bound.
- Some tools may not export record identifiers, source file paths or record states, limiting how strongly records can be matched and validated.
- Report display timestamps may already be converted to a local time zone; adapters must not guess the zone.

## 6. Per-tool research checklist

- [ ] Official documentation and license reviewed and cited
- [ ] Tool version pinned and hashed installer/source recorded
- [ ] Report formats inventoried
- [ ] Sample reports produced from a synthetic dataset
- [ ] Timestamp and time zone handling documented
- [ ] Record state labelling (deleted / recovered) documented
- [ ] Identifier and source-reference availability documented
- [ ] Findings logged in [RESEARCH_LOG.md](../research/RESEARCH_LOG.md)
- [ ] Tool developer contacted where findings are tool-specific (optional but encouraged)
