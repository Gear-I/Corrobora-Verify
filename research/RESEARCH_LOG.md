# Research Log

| Field | Value |
|---|---|
| Document version | 0.6.0 |
| Status | Active — living document |
| Last updated | 2026-12-19 |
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
| LIT-001 | Levine & Liberatore 2009, DEX | Comparing examinations | Generic | Tool-independent provenance allows comparison | Not attempted | Abstract only; obtain full paper |
| LIT-002 | Hargreaves, Nelson & Casey 2024 | Dual-tool verification | Generic | Agreement is weak if tools share lineage | n/a | Read |
| LIT-003 | Külper et al. 2026, ADARE | Automated tool testing | Desktop | Cross-tool diffing is planned work | Code available; not run | Read |
| LIT-004 | Wickramasekara et al. 2025, AutoDFBench | Benchmarking | SQLite and others | Reusable test cases | Code available; not run | Read |
| LIT-005 | Bulla 2026 (preprint, not peer reviewed) | Silent parser failure | ALEAPP, synthetic WhatsApp | No warning in four wrong runs | Not attempted | Read |
| LIT-006 | Claij-Swart et al. 2025, Puma | Reference data | Android, iOS | Scripted activity with ground-truth log | Code available; not run | Abstract and slides |
| LIT-007 | NIST CFTT programme | Tool testing | Generic | Tests one tool against known data | n/a | Read |
| LIT-008 | NIST mobile specification v3.3, 2025 | Tool testing | Mobile | Active SQLite data in scope | n/a | Read |
| LIT-009 | NIST SQLite recovery specification v1.0, 2021 | SQLite | Generic | Files not modified; source reported | Not attempted | Read |
| LIT-010 | SWGDE 18-Q-001 | Tool testing | Generic | Minimum testing requirements | n/a | v1.0 read; v2.1 not obtained |
| LIT-011 | SWGDE 12-Q-001 v2.0 | Error mitigation | Generic | Confidence through error mitigation | n/a | Abstract only |
| LIT-012 | UK FSR-G-218 Issue 2, 2024 | Method validation | Generic | Updates may need re-validation | n/a | Partly read |
| LIT-013 | SANS 2021, Six Steps | Practice | Mobile | Use and compare several tools | n/a | Summary read |
| LIT-014 | Horsman 2019 | Tool reliability | Generic | Testing is difficult and limited | n/a | Abstract only |
| LIT-015 | Gandhi & Rogers 2021 | Tool comparison | iOS 13 Notes | Reliability and accuracy criteria | No results given | Read |
| LIT-016 | Craiger et al., NIJ 311530 | Tool validity | Generic | Experimental method | Not attempted | Abstract only |
| LIT-017 | Umar, Riadi et al. | Tool comparison | WhatsApp Android | Earlier comparisons exist | Not attempted | Abstract only |
| LIT-018 | Azahari, Oliveri & Balzarotti 2026 | Schema drift | 20 Android apps, 2021–2025 | WhatsApp is high-drift | Dataset repository is empty | Read in part |
| LIT-019 | Nemetz, Schmitt & Freiling 2018 | SQLite corpus | Generic | No tested tool handled all cases | Corpus public; not run | Abstract only |
| LIT-020 | Lee et al. 2025 | SQLite recovery | Generic | Techniques vary; false positives | Not attempted | Secondary only |
| LIT-021 | bring2lite, DFRWS | SQLite recovery | Generic | Structural recovery | Not attempted | Abstract only |
| LIT-022 | Anglano 2014 | WhatsApp artifacts | Android, WhatsApp 2.11 | Controlled experiment method | Schema obsolete | Read in part |
| LIT-023 | Shin & Seo 2022 | WhatsApp deletion | iOS backups | Row kept, text emptied | Not attempted | Read |

Initial scoping review completed on 2026-12-16; it is not systematic. Links, evidence levels, conflicts and inaccessible sources are in the [literature review](literature/LITERATURE_REVIEW.md). Search plan in [RESEARCH_METHODOLOGY.md](../docs/RESEARCH_METHODOLOGY.md#2-literature-review-methodology).

### 3.1 Overlap analysis tracking

| Project / tool | Purpose | License | Compares tool outputs? | Validates against raw evidence? | Relationship to Corrobora Verify |
|---|---|---|---|---|---|
| ALEAPP / iLEAPP | Mobile artifact parsing | MIT | No | Parses it | First adapter candidate |
| Autopsy | Forensic platform | Apache-2.0 | No | Parses it | Later adapter; partly shares LEAPP lineage |
| WAInsight | WhatsApp Android analysis | MIT | No | Parses it | Pilot candidate; keeps identifiers |
| WhatsApp-Chat-Exporter | WhatsApp export | MIT | No | Parses it | Pilot candidate; keeps identifiers |
| chat4n6 | Messaging analysis | MIT | No | Own output only | Closest single-tool overlap |
| Crush Forensics | Forensic workbench | Apache-2.0 | No | Shows it | Manual review; shares LEAPP lineage |
| FQLite | SQLite recovery | Apache-2.0 | No | File level | Independent check for WAL and deleted data |
| sqlite-dissect | SQLite parsing | DC3 custom | No | File level | Independent second reader |
| ADARE | Tool testing | MIT | Planned | Known data | **Closest emerging overlap; contact authors** |
| AutoDFBench | Tool benchmarking | Apache-2.0 | Scores against ground truth | Known data | Reuse test cases |
| DEX (2009) | Provenance comparison | To be read | Yes | Yes | Conceptual predecessor; inactive |
| NIST CFTT | Tool testing | n/a | No | Known data | Complementary |

Based on documentation and source code. No tool was run. Versions and details: [tools analysis](tools/EXISTING_TOOLS_ANALYSIS.md), [feature comparison](tools/FEATURE_COMPARISON.md), [gap analysis](feasibility/RESEARCH_GAP_ANALYSIS.md).

## 4. Experiment tracking

| ID | Title | RQ | Dataset | Status | Result | Reproduced? |
|---|---|---|---|---|---|---|
| EXP-001 | Safe SQLite access using disposable copies ([protocol](experiments/EXP-001_PROTOCOL.md)) | RQ-003 | Fabricated test DBs | Run on Windows and Linux | Supported with limits (DEC-A-021): H1–H4 and H6 hold; H5 has exceptions in S07 ([results](experiments/EXP-001_RESULTS.md)) | No |
| EXP-002 | Timestamp encoding verification on an authorized/synthetic WhatsApp dataset | RQ-004 | TBD | Planned | — | — |

### 4.1 Preliminary observations

These are exploratory, or come from an experiment that has not been independently reproduced. They are not verified findings.

| Date | Observation | Environment | Related |
|---|---|---|---|
| 2026-12-16 | On one fabricated WAL-mode database, `mode=ro` returned current data but changed or created sidecar files. `immutable=1` changed nothing but missed 5 WAL-only rows and showed a deleted row as live. Details in [TECHNICAL_FEASIBILITY.md](feasibility/TECHNICAL_FEASIBILITY.md#32-preliminary-check). | Windows 11, Python 3.14.6, SQLite 3.50.4 | RQ-003, HYP-005, EXP-001 |
| 2026-12-16 | SQLite combined a fabricated database with a WAL from a different one: 16 of 44 returned rows were foreign, with no error and a clean `quick_check`. Details in [EXP-001 results](experiments/EXP-001_RESULTS.md#3-main-result-a-wal-from-another-database). | Windows 11 and Ubuntu 24.04, Python 3.11 and 3.14 | RQ-010, EXP-001 (S07) |
| 2026-12-16 | On DS-002, 7 of 17 WhatsApp databases had no tables unless the WAL was read. The WAL changed no row of `message`. Details in the [inventory](datasets/DS-002_INVENTORY.md#4-databases). | Windows 11, Python 3.14.6, SQLite 3.50.4 | HYP-005, RQ-003 |
| 2026-12-16 | On DS-002, 165 of 230 rows in `message` were system entries, and ALEAPP's published row counts include them. Details in the [inventory](datasets/DS-002_INVENTORY.md#5-msgstoredb). | As above | HYP-001, RQ-017 |
| 2026-12-19 | On DS-002, ALEAPP and WhatsApp-Chat-Exporter reported the same 229 messages. Without identifiers, 45 could be matched between the reports. Details in the [pilot results](tools/T4_PILOT_RESULTS.md). | As above; ALEAPP v2026.5.0, WhatsApp-Chat-Exporter 0.14.0 | RQ-005, RQ-006, RQ-017, HYP-001, HYP-003 |
| 2026-12-19 | WhatsApp-Chat-Exporter 0.14.0 stopped on a repeated contact, changed the database copy it opened, and displayed local times without naming the zone. Details in the [pilot results](tools/T4_PILOT_RESULTS.md#5-differences-and-their-causes). | As above | HYP-003 |

### 4.2 Dataset register

| ID | Description | Method | Status |
|---|---|---|---|
| DS-001 | TBD — first scripted WhatsApp dataset | A (scripted real-app activity) | Planning; depends on RQ-002 |
| DS-002 | Public Android 14 image, Pixel 7a, WhatsApp 2.24.14.81 ([details](datasets/DATASET_INVENTORY.md#5-selected-image-ds-002)) | Public device image with a partial activity log | Verified against published hashes; [inventoried](datasets/DS-002_INVENTORY.md) |

Other candidate public datasets are listed in the [dataset inventory](datasets/DATASET_INVENTORY.md).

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
| HYP-003 | Some tool reports display timestamps converted to a local time zone without stating it. | General observation in forensic practice | Inspect reports of pinned tool versions produced from DS-001 | Open; seen in one tool on DS-002 (section 4.1) |
| HYP-004 | The main WhatsApp message databases are commonly identified as `msgstore.db` (Android) and `ChatStorage.sqlite` (iOS), and their schemas vary across app versions. | Commonly reported in practitioner literature; not yet checked by this project | Examine authorized/synthetic datasets across app versions | Open |
| HYP-005 | Records present only in a WAL file may be absent from reports of tools that do not process WAL content. | General SQLite forensic knowledge | Controlled experiment with uncheckpointed WAL | Open; see section 4.1 |
| HYP-006 | Autopsy's native WhatsApp module returns no messages on databases that have only the modern `message` table. | Source code at `cb3dacd` | Run on a fabricated and a public modern database | Open |
| HYP-007 | WAInsight misses WAL-only records unless the WAL was merged beforehand. | Source code at `12b63b7` uses `immutable=1` | Fabricated database with uncheckpointed WAL | Open |
| HYP-008 | Chat, message identifier and direction together identify a WhatsApp message uniquely within one database. | Tool source code and practitioner reports | Uniqueness check on public images | Open; held on DS-002 (230 rows) |
| HYP-009 | iOS `ZSTANZAID` equals Android `key_id` for the same message. | Similar reported roles; no direct evidence found | Same conversation acquired from both phones | Open |
| HYP-010 | Treating LID and phone-number chats separately or together changes conversation counts between tools. | ALEAPP notes on one public image | Compare tools on that image | Open |

## 7. Unresolved research questions

| ID | Question | Priority | Blocks |
|---|---|---|---|
| RQ-001 | What prior research and tools already address cross-tool validation of messaging artifacts, and where does Corrobora Verify overlap? | High | M0 |
| RQ-002 | How can authorized or synthetic WhatsApp datasets be produced legally and reproducibly (devices, accounts, acquisition, terms of service)? | High | M0, DS-001 |
| RQ-003 | What procedure reads SQLite analysis copies correctly, without altering the reference copy or hiding missed data, on Windows and Linux with Python's `sqlite3`? | High | M0, Phase 1 |
| RQ-004 | Which timestamp encodings and precisions are used, by platform and app version? | High | Plugin |
| RQ-005 | What time tolerances (T1/T2) are defensible for composite record matching? | Medium | Matching rules |
| RQ-006 | Which record identifiers are stable and exported by each candidate tool? | Medium | Adapters |
| RQ-007 | How can deleted and historical records be detected reliably and labelled consistently? | Medium | Phase 4 |
| RQ-008 | What licensing terms govern studying and publishing outputs from each candidate tool? | Medium | Adapters, corpus |
| RQ-009 | Is any numerical uncertainty measure scientifically defensible for classification? | Low | DEC-A-007 review |
| RQ-010 | How can WAL/SHM consistency with the main database be detected? | TBD | TBD (AUD-002) |
| RQ-011 | What acquisition paths per platform are viable, lawful and repeatable for dataset creation? | TBD | TBD (AUD-008) |
| RQ-012 | Which SQLite hardening options can be applied from Python 3.11+? | TBD | TBD (AUD-021) |
| RQ-013 | Which input container formats appear in practice, and how should file paths map to provenance? | TBD | Phase 4 (DEC-A-017) |
| RQ-014 | How do tools transform message text (escaping, truncation, emoji, newlines), and what does that mean for content-hash matching? | TBD | TBD |
| RQ-015 | How can the application version be inferred from evidence, and how do schema fingerprints map to version ranges? | TBD | TBD |
| RQ-016 | How do multi-device use, linked devices and backup/restore affect duplicates and timestamps? | TBD | TBD |
| RQ-017 | How does each tool define a "message" (system events, calls, reactions, edits)? This is the testable form of HYP-001. | TBD | TBD |
| RQ-018 | What is the legal position on reverse-engineering and on studying application data, by contributor jurisdiction? | TBD | TBD |
| RQ-019 | How should Corrobora Verify's own matching and classification error rates be measured and reported? Separate from confidence scores (RQ-009). | TBD | TBD (AUD-031) |

Priorities and blockers for RQ-010 to RQ-019 are for the maintainer to set.

**Progress, 2026-12-16.** All questions remain open.

| ID | Progress | Still needed |
|---|---|---|
| RQ-001 | Scoping review and overlap analysis done | Read RVEF, the Chae protocol and Argus; maintainer decision |
| RQ-002 | Public images and generation methods listed; terms checked for DS-002 | Terms of the Cellebrite images; legal review of scripted activity |
| RQ-003 | EXP-001 run on Windows and Linux | Independent reproduction |
| RQ-004, RQ-005 | Reported encodings collected; pilot times agreed to the second on one image | EXP-002; tolerances |
| RQ-006 | Pilot: ALEAPP's message reports have no identifier, though its receipts report does; WhatsApp-Chat-Exporter exports one. WAInsight: source code only | Other tools |
| RQ-007 | Conflicting reports collected | Scripted deletion tests |
| RQ-008 | Open-source licences reviewed | Commercial licence agreements |
| RQ-009 | Not studied | — |
| RQ-010 | Frame checks and `quick_check` did not detect a foreign WAL (EXP-001, S07) | Study other detection methods |
| RQ-012 | Candidate settings listed in [TECHNICAL_FEASIBILITY.md](feasibility/TECHNICAL_FEASIBILITY.md#34-hostile-input) | Test on the supported Python versions |
| RQ-017 | Pilot: ALEAPP and WhatsApp-Chat-Exporter both count system and call rows among messages, and list calls again separately | Other tools; edits, polls |
| RQ-011, RQ-013 to RQ-016, RQ-018, RQ-019 | Added 2026-12-16 | Not started |

## 8. References

| ID | Reference | Accessed |
|---|---|---|
| REF-001 | [Literature review](literature/LITERATURE_REVIEW.md), with links for LIT-001 to LIT-023 | 2026-12-16 |
| REF-002 | [Tools analysis](tools/EXISTING_TOOLS_ANALYSIS.md), with repository commits | 2026-12-16 |
| REF-003 | [Android](whatsapp/android/ARTIFACT_RESEARCH.md) and [iOS](whatsapp/ios/ARTIFACT_RESEARCH.md) artifact sources | 2026-12-16 |

Citation style: TBD (APA or IEEE).

## 9. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Log created with initial hypotheses and research questions. |
| 2026-12-16 | v0.2.0: added LIT-001 to LIT-023, overlap analysis, one preliminary observation, HYP-006 to HYP-010, RQ-010 to RQ-019 (DEC-A-020) and research question progress. EXP-001 protocol approved and scripts written, not run. No verified findings added. |
| 2026-12-16 | v0.3.0: recorded the EXP-001 runs on Windows and Linux. No verified findings added. |
| 2026-12-16 | v0.4.0: S07 accepted as a documented limit (DEC-A-021). |
| 2026-12-16 | v0.5.0: added DS-002 and two preliminary observations. No verified findings added. |
| 2026-12-19 | v0.6.0: added two pilot observations and updated RQ-004 to RQ-006, RQ-017 and HYP-003. No verified findings added. |
