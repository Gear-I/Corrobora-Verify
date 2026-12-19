# Risk Register

| Field | Value |
|---|---|
| Document version | 0.3.0 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-19 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [TECHNICAL_FEASIBILITY.md](TECHNICAL_FEASIBILITY.md) · [LICENSING_ANALYSIS.md](LICENSING_ANALYSIS.md) · [KNOWLEDGE_AUDIT.md](../../docs/KNOWLEDGE_AUDIT.md) |

Likelihood and impact are judgements (Low, Medium, High), not measurements. All risks are open.

## 1. Forensic risks

| ID | Risk | Likelihood | Impact | Mitigation | Trigger to act |
|---|---|---|---|---|---|
| R-01 | Opening a copy changes it or its sidecar files (AUD-001) | High | High | Reference copy plus disposable analysis copy; hash before and after | Any hash change |
| R-02 | WAL content ignored, so new records are missed and deleted ones shown as live | High | High | Read with and without WAL; report the difference | WAL present |
| R-25 | A WAL from a different database is read as if it belonged, mixing in foreign records | Unknown | High | Statement in every report that uses a WAL; acquisition recorded in the manifest (DEC-A-021). Cannot be detected at present (RQ-010) | WAL present |
| R-03 | Validator repeats a mistake shared with the tools it checks | Medium | High | Own schema experiments; second SQLite reader; published error rates | Same source used for query and tool |
| R-04 | Agreement between related tools is presented as corroboration | High | High | Record lineage; show "not independent" | Autopsy with LEAPP, Crush with LEAPP |
| R-05 | "Validated" is read as proof that a message is genuine | Medium | High | Mandatory definition in every report (DEC-A-015) | Peer review of the wording |
| R-06 | Time-zone or epoch error hides true matches (AUD-003) | High | High | Time supports, never defines, identity; detect constant offset | Many missing plus many extra records |
| R-07 | Ambiguous matches are forced into an answer | Medium | High | "Ambiguous" is a valid outcome; no silent tie-breaking | More than one candidate |
| R-08 | Message attributed to the wrong person (LID, group sender) | Medium | High | Keep original identifier; record every mapping and its source | `@lid` or group chats |

## 2. Technical risks

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-09 | WhatsApp schema changes break the plugin or give partial results silently | High | High | Schema fingerprint; reject unknown schemas; strict mode (DEC-P-007) |
| R-10 | Tool report formats change | High | Medium | Pin versions; detect format; fail visibly |
| R-11 | Reports without message ids make matching too ambiguous to help | High | High | Measured in the [pilot](../tools/T4_PILOT_RESULTS.md#4-matching): 45 of 229 messages matched without ids. Compare each report with the database; propose ids upstream |
| R-12 | Malicious or corrupt evidence file harms the examiner's machine | Low | High | SQLite hardening, limits, no plugin network access; threat model (D-07) |
| R-13 | HTML report runs script or leaks data from evidence text | Medium | High | Escape everything; no remote content |
| R-14 | Architecture grows before one useful comparison exists | High | Medium | Narrow first version; postpone public API |

## 3. Project risks

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-15 | ADARE or another group delivers the same function first | Medium | High | Contact authors; keep the mobile messaging and casework focus |
| R-16 | Examiners do not need or would not use it | Unknown | High | Short practitioner survey before Phase 1 |
| R-17 | Single maintainer; work stalls | Medium | High | Small scope; governance decision (DEC-O-007); upstream useful parts early |
| R-18 | No realistic data with ground truth | High | High | Fabricated data first; legal review for scripted data |
| R-19 | Research claims are overstated or become outdated | Medium | Medium | Evidence labels; dated sources; pinned commits |

## 4. Legal and privacy risks

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-20 | Scripted WhatsApp use breaches terms or loses accounts | Medium | High | Legal review first; dedicated accounts; manual alternative |
| R-21 | Real personal data enters the repository or an issue | Medium | High | Synthetic data only; issue template warning; documented removal process |
| R-22 | Incompatible code or data is bundled | Low | Medium | Follow the licensing table; record sources |
| R-23 | A vendor licence forbids comparison or publication | Medium | Medium | No commercial adapters until checked |
| R-24 | Phone numbers in test data belong to, or identify, real people | Medium | Medium | Fabricated data: ranges reserved for fiction. Test devices: only project-controlled numbers, recorded in the datasheet (DEC-A-016) |

## 5. Most important five

R-01, R-02, R-06, R-16 and R-18. The first three are solvable by design and should be settled before code is written. R-16 and R-18 need people and permissions, so they should start early.

## 6. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Initial register. |
| 2026-12-16 | v0.2.0: added R-25 (DEC-A-021). |
| 2026-12-19 | v0.3.0: R-11 raised to High likelihood after the pilot. |
