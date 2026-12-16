# Knowledge Audit — Corrobora Verify Project Knowledge Set

| Field | Value |
|---|---|
| Document version | 0.3.0 |
| Status | Partly applied on 2026-12-16. D-01 to D-09, D-11 to D-14 and part of D-10 are approved. Governance (D-10) is pending. |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Audited set | 15 files, all v0.1.0 Draft, dated 2026-12-16 (KNOWLEDGE_INDEX, PROJECT_OVERVIEW, REQUIREMENTS, FORENSIC_PRINCIPLES, ARCHITECTURE, ROADMAP, RESEARCH_METHODOLOGY, DATA_MODEL, VALIDATION_RULES, TESTING_STRATEGY, SUPPORTED_TOOLS, CONTRIBUTING, RESEARCH_LOG, DECISIONS, CLAUDE) |
| Reviewer perspective | Senior software architect; digital forensic research reviewer |
| Revision note | v0.1.1 adds AUD-042 to AUD-044, which came from the automated Greptile review of PR #1 and were confirmed against the documents. |

## 1. Executive summary

The knowledge set is well structured and internally linked. It keeps verified findings apart from hypotheses, and it avoids claiming that any WhatsApp schema or tool is supported. Every cross-document link resolves.

The audit found **44 issues**: 3 Critical, 14 High, 19 Medium and 8 Low. Three of them (AUD-042 to AUD-044) came from the automated review of pull request #1 and were confirmed against the documents. The most important are:

1. **Opening a SQLite working copy can change it** (AUD-001, AUD-002). WAL checkpoints and hot-journal rollback are normal SQLite behaviour. That conflicts with the requirement to re-verify working-copy hashes after a run, and the core architecture depends on a procedure that has not been designed yet.
2. **The matching rules can't produce the timestamp discrepancies they are meant to detect** (AUD-003). Time is part of the composite match key, so a record offset by one hour becomes "missing + extra", not a "timestamp mismatch". The worked example in DATA_MODEL contradicts VALIDATION_RULES.
3. **Approval status was assigned by the documentation itself** (AUD-007). Many items are labelled "Approved (PI)", some go beyond what the project instructions say, and the maintainer has approved none of them.
4. **The synthetic-data and acquisition rules can't be met as written** (AUD-008, AUD-009). Real WhatsApp test accounts need working phone numbers, and building datasets requires acquisition, which is listed as out of scope.
5. **Evidence is treated as trusted input** (AUD-021, AUD-022). Suspect-controlled SQLite files, message text placed into CSV/HTML reports, and third-party plugins all need a threat model.

I recommend fixing all Critical and High items before the knowledge set is approved and before milestone M0.

## 2. Severity definitions

| Severity | Definition |
|---|---|
| **Critical** | Could compromise evidence integrity or the soundness of forensic conclusions, or blocks the core architecture. Must be resolved before approval. |
| **High** | A material contradiction, an unsupported forensic assumption, or a gap that would produce defective software or block a milestone. Resolve before M0. |
| **Medium** | An inconsistency or gap that will cause rework or confusion if left. Resolve before Phase 1. |
| **Low** | Editorial, duplication or minor clarity issue. Resolve when convenient. |

## 3. Findings summary

| Category | Critical | High | Medium | Low | Total |
|---|---|---|---|---|---|
| A. Evidence integrity and core-logic risks | 3 | 0 | 3 | 0 | 6 |
| B. Conflicting requirements / architectural inconsistencies | 0 | 3 | 5 | 3 | 11 |
| C. Unsupported forensic assumptions | 0 | 4 | 1 | 0 | 5 |
| D. Missing requirements | 0 | 3 | 3 | 0 | 6 |
| E. Unverified technical claims | 0 | 0 | 1 | 2 | 3 |
| F. Missing research questions | 0 | 1 | 1 | 0 | 2 |
| G. Dependency and licensing | 0 | 1 | 1 | 1 | 3 |
| H. Reproducibility | 0 | 0 | 2 | 0 | 2 |
| I. MVP feasibility | 0 | 2 | 0 | 0 | 2 |
| J. Community contribution readiness | 0 | 0 | 2 | 1 | 3 |
| K. Duplication | 0 | 0 | 0 | 1 | 1 |
| **Total** | **3** | **14** | **19** | **8** | **44** |

## 4. Detailed findings

Each finding lists the affected documents, the issue and a recommended correction. Nothing has been changed.

### A. Evidence integrity and core-logic risks

#### AUD-001 — Opening a SQLite working copy can change it · **Critical**
- **Affected:** REQUIREMENTS (FR-003, FR-006, FR-010, FIR-002, FIR-014, AC-01), FORENSIC_PRINCIPLES §1–2, ARCHITECTURE §3–6, TESTING_STRATEGY §7.
- **Issue:** Per the SQLite documentation, which this project still needs to confirm in EXP-001:
  - a WAL-mode database can't usually be opened read-only unless the `-shm` file exists or can be created;
  - with the `immutable` flag, SQLite ignores the WAL entirely and silently drops content that exists only in the WAL;
  - when the last read-write connection closes, the WAL can be checkpointed into the main file and deleted;
  - a "hot" rollback journal is rolled back on open.

  The documents require analysis on "verified working copies" and re-verification of those copies' hashes at the end of the run (FR-006). Any SQLite access risks changing the copy, so the run would either fail verification or quietly analyse altered data. FR-010 (schema detection) has the same problem, because reading the catalogue means opening the database.
- **Recommendation:** Use three tiers of copy:
  1. **Original:** never opened.
  2. **Reference copy:** hash-verified and never opened by SQLite. It is what end-of-run verification checks.
  3. **Analysis copies:** disposable, created from the reference copy for each run or operation, hashed before and after, with every change logged as a derived transformation.

  If a WAL-merged view is needed, it is a separate derived copy (this matches the existing FORENSIC_PRINCIPLES §1 intent). Amend FR-003, FR-006 and FIR-014 to match, and make EXP-001 / RQ-003 a hard gate for the Phase 1 ingestion design. *Needs approval: D-01.*

#### AUD-002 — No defined behaviour for missing, extra or inconsistent sidecar files · **Critical**
- **Affected:** REQUIREMENTS FR-002, FR-004; FORENSIC_PRINCIPLES §1; VALIDATION_RULES.
- **Issue:** Extractions often arrive without `-wal`/`-shm` files, or with a WAL that doesn't belong to the database next to it (for example from a different acquisition time). Results then differ silently depending on which files were present, and that is a likely cause of the very cross-tool discrepancies the project wants to explain.
- **Recommendation:**
  - Add a requirement to detect sidecars and check that they are consistent with their database. Whether WAL salts and header checks are usable for this is a research question; add RQ-010.
  - Record "sidecar status" in the manifest and in every report.
  - Classify results that depend on WAL content as *Unable to Validate* when the WAL is absent.
  - Add a limitation template for this case.

#### AUD-003 — Matching rules can't produce the timestamp discrepancies they are meant to detect · **Critical**
- **Affected:** VALIDATION_RULES §3.2 (VR-MATCH-03/04), §4; DATA_MODEL §10.2 example.
- **Issue:** VR-MATCH-03 includes "time within tolerance T1 (initial proposal: exact)" as a match key. A record that differs by exactly 3600 s therefore never matches at tier 03 and ends up as one "missing" plus one "extra" record. The DATA_MODEL example shows the opposite: records matched on conversation, direction and content hash, with a 3600 s difference. The timestamp rules VR-TIME-02 to 04 can only ever fire on records that already matched without time.
- **Recommendation:**
  - Split matching into identity keys that leave time out (tiers 01–03) and a separate time-comparison step.
  - Add an offset-aware candidate tier that tests the systematic offsets in VR-TIME-02 to 04 *as hypotheses* and always sends the result to manual review.
  - Align the DATA_MODEL example with the revised rules.
  - Add an acceptance criterion that a seeded one-hour offset in the corpus appears as `timestamp_mismatch`, not as missing + extra.

  *Needs approval: D-03.*

#### AUD-004 — Hash timing gap (TOCTOU) during ingestion · **Medium**
- **Affected:** REQUIREMENTS FR-002, FR-003; FORENSIC_PRINCIPLES §2.
- **Issue:** Hashing the original, then copying it, then hashing the copy allows the source to change between steps, for example on a live or network share.
- **Recommendation:** Hash the stream during the copy, then re-hash both the original and the copy. Require all three values to agree.

#### AUD-005 — Provenance ledger is "append-only" but not tamper-evident · **Medium**
- **Affected:** ARCHITECTURE §3; DECISIONS DEC-P-005; DATA_MODEL §7.
- **Issue:** Nothing detects an edit made to the ledger after the fact.
- **Recommendation:** Hash-chain the entries (each entry includes the hash of the previous one), record the final chain hash in every report, and hash the generated report files themselves.

#### AUD-006 — The integrity guarantee depends on software discipline only · **Medium**
- **Affected:** FORENSIC_PRINCIPLES §1; TESTING_STRATEGY §7; PROJECT_OVERVIEW §8.
- **Issue:** "Never opened in write mode" is a code property. The documents don't advise operational controls such as read-only mounts or write blockers, and they don't say what the framework can and can't guarantee.
- **Recommendation:** Add an "integrity guarantees and their limits" section, plus operational guidance recommending read-only presentation of originals. Rename the TESTING §7 static check as a defence-in-depth measure rather than a guarantee.

### B. Conflicting requirements and architectural inconsistencies

#### AUD-007 — "Approved" status assigned without maintainer approval, sometimes beyond the project instructions · **High**
- **Affected:** REQUIREMENTS (28 items marked "Approved (PI)"), DECISIONS DEC-A-001 to 007, KNOWLEDGE_INDEX status conventions, FORENSIC_PRINCIPLES header.
- **Issue:** The documents treat anything derived from the project instructions as approved. Several items go beyond them:
  - FR-062 / DEC-A-001 say there is no GUI "before CLI v1.0", while the instructions only say to prioritise the CLI;
  - FR-002 adds `-journal` files;
  - FR-010 adds "without executing writes";
  - FR-014 adds an "Unknown" state.

  The maintainer has approved none of these. That contradicts the workflow requirement to obtain approval for major decisions.
- **Recommendation:** Rename the label to **"Mandated (PI)"** and keep it for verbatim instruction content. Mark extensions as Proposed. Ask the maintainer to confirm the DEC-A list in a single sign-off, and record the confirmation date. *Needs approval: D-02.*

#### AUD-008 — Acquisition is out of scope, but dataset creation needs it · **High**
- **Affected:** REQUIREMENTS §7; RESEARCH_METHODOLOGY §4 (Approach A), §5; ROADMAP M0.
- **Issue:** "Acquiring or extracting data from devices" is out of scope, yet the reference dataset method depends on acquiring data from test devices.
- **Recommendation:** Clarify that acquisition is out of scope for the *software* but in scope for the *research process*, using documented third-party methods. Add a requirement to record acquisition method and tool provenance in dataset datasheets, and add RQ-011 on viable acquisition paths for each platform.

#### AUD-009 — The "no real phone numbers" rule can't be met with real test accounts · **High**
- **Affected:** FORENSIC_PRINCIPLES §7; TESTING_STRATEGY §4.2; RESEARCH_METHODOLOGY §4.2.
- **Issue:** Approach A uses the real application, and WhatsApp registration requires a working phone number. Datasets would therefore contain real (project-owned) numbers, which contradicts the absolute rule.
- **Recommendation:** Reword the rule along these lines: "No personal data of real people. Project-controlled test numbers are permitted only if registered to the project, documented in the datasheet, and released only after a redaction/retention decision." Add a decision on whether published datasets must have identifiers replaced, and note that replacing them changes hashes, so any replacement becomes a derived dataset. *Needs approval: D-06.*

#### AUD-010 — Decision ID collision when proposals are approved · **Medium**
- **Affected:** DECISIONS §1.
- **Issue:** The rule "DEC-P-002 → DEC-A-002" collides with the existing DEC-A-002 (the core stack).
- **Recommendation:** Use a single sequence (`DEC-NNN`) with a separate Status field. Renumber now, while nothing refers to the IDs outside this set.

#### AUD-011 — "Proposed rejections" are listed under Rejected · **Low**
- **Affected:** DECISIONS §5 (DEC-R-003, DEC-R-004).
- **Recommendation:** Move them under their proposals as "alternatives considered" until the proposals are decided.

#### AUD-012 — The classification subject is undefined · **Medium**
- **Affected:** VALIDATION_RULES §2, §5; DATA_MODEL §9; REQUIREMENTS FR-043.
- **Issue:** It is unclear whether a classification applies to a tool's *claim*, an evidence *record*, a *field* or a *count*. VR-MISS-01 (a record found in evidence that no tool reported) gets "Discrepancy Detected", but no source claim is being validated. Aggregate subjects such as whole conversations are TBD.
- **Recommendation:** Define the classification subject as a **claim** made by a named source about a field, record or count, and keep evidence-only observations as discrepancy objects. Add the subject types to DATA_MODEL.

#### AUD-013 — No classification defined for weak or offset matches · **Medium**
- **Affected:** VALIDATION_RULES VR-MATCH-04, VR-AMB-03, §8.
- **Issue:** Weak matches are "flagged for manual review" but have no defined classification, while ambiguous matches get *Unable to Validate*.
- **Recommendation:** Pending review, any non-identity match gets *Unable to Validate* and keeps its candidate pairing as a discrepancy. A reviewer's decision may then reclassify it, with the change recorded.

#### AUD-014 — The safe-open design is split across documents · **Medium**
- **Affected:** ARCHITECTURE §3, §4.2, §9; DECISIONS DEC-P-003; REQUIREMENTS FIR-014.
- **Issue:** It is ambiguous whether ingestion, schema detection or the plugin opens databases. Schema detection reads catalogues, but DEC-P-003 gives handles only to plugins.
- **Recommendation:** Name a single "Database access service" component as the only code that opens SQLite files. Implement AUD-001 inside it.

#### AUD-015 — Links will break when the documents move into the repository · **Low**
- **Affected:** ARCHITECTURE §8; CLAUDE.md; CONTRIBUTING.
- **Recommendation:** Settle DEC-O-004 early. Either keep all knowledge files together in `docs/` with small root stubs, or update the links when the files move.

#### AUD-016 — HTML report priority is inconsistent · **Low**
- **Affected:** REQUIREMENTS FR-052 ("Could (MVP) / Must (v1.0)"); ROADMAP (HTML in Phase 4, P2).
- **Recommendation:** Set FR-052 to "Should" with the target milestone M4.

#### AUD-042 — Acceptance criterion AC-04 rejects results the data model allows · **Medium**
- **Affected:** REQUIREMENTS AC-04; DATA_MODEL §9; VALIDATION_RULES §2.1.
- **Source:** Greptile review of PR #1, confirmed against the documents.
- **Issue:** AC-04 requires non-empty evidence for every classification. DATA_MODEL §9 and VALIDATION_RULES §2.1 both allow an empty evidence list for *Unable to Validate* when the explanation says what evidence was missing and why. A result the model allows would fail the acceptance test.
- **Recommendation:** Reword AC-04: "Every classification has non-empty evidence, explanation and limitations fields, except that *Unable to Validate* may have an empty evidence list when its explanation states what evidence was missing and why."

### C. Unsupported forensic assumptions

#### AUD-017 — Definitions of "Deleted" and "Historical" assume what recovery proves · **High**
- **Affected:** FORENSIC_PRINCIPLES §3.1; DATA_MODEL §3.
- **Issue:** "Deleted" is defined as recovered from free pages, freelists or WAL frames, with "evidence indicates the record was deleted". Data in free space or an older WAL frame shows only that a page or record version is no longer current. That can come from an update, an internal move, a vacuum, a migration or a user deletion. This is an unsupported forensic assumption.
- **Recommendation:**
  - Separate **recovery location** (where the data was found) from **interpreted state** (what it means).
  - Default the interpreted state for recovered data to "Not current (cause unknown)".
  - Allow "Deleted" only where a verified finding shows the application's deletion behaviour.
  - Note that application-level "deleted" placeholders may exist as active rows (a hypothesis to test), and that these are a different concept.

  *Needs approval: D-04.*

#### AUD-018 — "Validated" can be read as "accurate" · **High**
- **Affected:** VALIDATION_RULES §2; PROJECT_OVERVIEW; DATA_MODEL §9.
- **Issue:** "Validated" means consistent with the evidence *as interpreted by the plugin*. It does not mean true. In a legal setting the label can be overstated.
- **Recommendation:** Add a standard definition to every report and to the classification table along these lines: "consistent with the examined evidence under the stated interpretation and plugin version; does not establish that the underlying event occurred as described." Consider a reviewed wording such as "Corroborated by Evidence". *Needs approval: D-05.*

#### AUD-019 — "Independent validation" isn't independent of the framework's own interpretation · **High**
- **Affected:** FORENSIC_PRINCIPLES §4; ARCHITECTURE §3, §4.
- **Issue:** The same plugin supplies both the extraction logic and the validation queries. Both depend on one interpretation of the schema, so an interpretation error can make Corrobora Verify agree with a tool that shares it (correlated error).
- **Recommendation:**
  - Define "independent" as *independent of the tool under examination*.
  - Require validation queries to be written and reviewed separately from extraction logic.
  - Tie both to the verified findings that justify them.
  - Add a requirement to measure the framework's own error rate against ground truth (see AUD-031).

#### AUD-020 — Absence can still yield "Contradicted by Evidence" · **Medium**
- **Affected:** VALIDATION_RULES VR-MISS-02; FORENSIC_PRINCIPLES §4 (FIR-010).
- **Issue:** VR-MISS-02 allows *Contradicted* when evidence "demonstrates the record could not exist". That is a proof of a negative, and it sits uneasily with FIR-010.
- **Recommendation:** Limit *Contradicted* to positive conflicting evidence, such as the same identifier holding different values. Absence alone is capped at *Discrepancy Detected* or *Unable to Validate*.

#### AUD-043 — VR-DUP-01 labels separate identical messages as duplicates · **High**
- **Affected:** VALIDATION_RULES §5 (VR-DUP-01); TESTING_STRATEGY §4.1 (seeded identical messages).
- **Source:** Greptile review of PR #1, confirmed against the documents.
- **Issue:** VR-DUP-01 reports a `duplicate` whenever two records in the same source match at tiers 01–03. Two genuinely separate messages can share conversation, sender, direction, text and timestamp at the source's precision. The planned corpus deliberately includes identical messages sent within the same second. The rule would therefore turn real messages into "duplicates", which is an unsupported forensic conclusion.
- **Recommendation:**
  - Report a match at tier 02 or 03 as a **possible duplicate** that needs manual review.
  - Call something a `duplicate` only with stronger evidence, such as the same source record locator or a verified historical-version relationship.
  - Add a corpus test showing that seeded identical messages are *not* reported as duplicates.

  This changes a validation rule, so it needs your approval (CLAUDE.md §7). *Needs approval: D-13.*

### D. Missing requirements

#### AUD-021 — No threat model for adversarial evidence · **High**
- **Affected:** REQUIREMENTS; ARCHITECTURE; TESTING_STRATEGY.
- **Issue:** Evidence may be controlled by a suspect. Crafted SQLite files (malicious schemas, triggers, views, malformed pages) and crafted tool reports are untrusted input.
- **Recommendation:**
  - Add a security requirements section.
  - Treat all inputs as untrusted.
  - Harden SQLite (for example defensive mode and `trusted_schema=OFF`). Which options Python 3.11's `sqlite3` module can set is a research item; add RQ-012.
  - Add parser fuzzing to the testing strategy.
  - Add a SECURITY.md vulnerability disclosure process.

  *Needs approval: D-07.*

#### AUD-022 — No output sanitisation for reports · **High**
- **Affected:** REQUIREMENTS FR-050 to 052; ARCHITECTURE §3 (Reporting).
- **Issue:** Message text goes straight into the reports. In CSV it allows formula injection when an examiner opens the file in a spreadsheet; in HTML it allows script injection. The fix also has to avoid altering the forensic values themselves.
- **Recommendation:**
  - Keep JSON exact.
  - Escape or neutralise values in the CSV and HTML renderings by a documented rule, and record that rule in the report.
  - Add a Content Security Policy and no external resources to the HTML reports.
  - Add tests with hostile message content.

#### AUD-023 — Common input containers aren't covered · **High**
- **Affected:** REQUIREMENTS FR-001; ARCHITECTURE; RESEARCH_LOG.
- **Issue:** Real inputs arrive as ZIP/TAR file-system extractions or as iOS backup structures, where file names may be hashed and need a manifest to map them. "Files or folders" doesn't cover this, and it blocks realistic use of the MVP.
- **Recommendation:** Decide whether the MVP accepts container formats or only pre-extracted files (D-08). If containers are in scope, add container-handling requirements that hash both the container and each extracted member and record member paths in provenance. Add RQ-013.

#### AUD-024 — Provenance gap for decrypted or exported inputs · **Medium**
- **Affected:** REQUIREMENTS §7 (decryption out of scope); DATA_MODEL §7.
- **Issue:** Users may supply a database that a third-party tool decrypted or exported. The chain back to the original acquisition is then lost.
- **Recommendation:** Add manifest fields for upstream processing (tool, version, input hash, examiner statement). Reports should state that the framework can't verify steps taken before ingestion.

#### AUD-025 — No examiner or case metadata · **Medium**
- **Affected:** REQUIREMENTS FR-005, FR-053; DATA_MODEL.
- **Issue:** Reports don't record who ran the analysis, the case reference or the purpose. Reviewer identity appears only under manual review.
- **Recommendation:** Add optional examiner, case and agency fields, with privacy guidance. Record all run timestamps in UTC.

#### AUD-026 — No error and partial-failure handling · **Medium**
- **Affected:** REQUIREMENTS; VALIDATION_RULES.
- **Issue:** Nothing specifies behaviour for corrupt databases, unreadable pages, truncated reports or encoding errors.
- **Recommendation:** Require explicit failure records. Never skip silently. Affected subjects become *Unable to Validate* with the error recorded as the reason.

### E. Unverified technical claims

#### AUD-027 — Tool descriptions are uncited · **Low**
- **Affected:** SUPPORTED_TOOLS §3.1 to 3.3.
- **Issue:** The ALEAPP name expansion, the LEAPP family relationship and the statement that Autopsy is built on The Sleuth Kit are widely known but not referenced.
- **Recommendation:** Add REF entries pointing to the official repositories and documentation, with access dates.

#### AUD-028 — Rationale for the time-offset ranges is uncited · **Low**
- **Affected:** VALIDATION_RULES VR-TIME-02.
- **Issue:** The "≤ 14 h" limit is unjustified. Two different local-time renderings can differ by more than 14 h (UTC offsets range from about −12 to +14), and the 15-minute granularity isn't referenced.
- **Recommendation:** Derive the range from a cited time zone source and widen it to cover the difference between two local renderings. Keep this explicitly as hypothesis-generating, not evidence.

#### AUD-029 — Technical claims about SQLite and Python behaviour are uncited · **Medium**
- **Affected:** TESTING_STRATEGY §8 (SQLite version differences across platforms); ARCHITECTURE §7 ("Pydantic v2 assumed"); audit findings AUD-001 and AUD-021 (SQLite behaviours).
- **Recommendation:** Cite the SQLite and Python documentation in RESEARCH_LOG and confirm the behaviours in EXP-001. Pin the Pydantic major version through a decision.

### F. Missing research questions

#### AUD-030 — Several important research questions are missing · **High**
- **Affected:** RESEARCH_LOG §7.
- **Recommendation:** Add the following:

| Proposed ID | Question |
|---|---|
| RQ-010 | How can WAL/SHM consistency with the main database be detected (AUD-002)? |
| RQ-011 | What acquisition paths per platform are viable, lawful and repeatable for dataset creation (AUD-008)? |
| RQ-012 | Which SQLite hardening options can be applied from Python 3.11+ (AUD-021)? |
| RQ-013 | Which input container formats appear in practice, and how should file paths map to provenance (AUD-023)? |
| RQ-014 | How do tools transform message text (escaping, truncation, emoji, newlines), and what does that mean for content-hash matching? |
| RQ-015 | How can the application version be inferred from evidence, and how do schema fingerprints map to version ranges? |
| RQ-016 | How do multi-device use, linked devices and backup/restore affect duplicates and timestamps? |
| RQ-017 | How does each tool define a "message" (system events, calls, reactions, edits)? This is the testable form of HYP-001. |
| RQ-018 | What is the legal position on reverse-engineering and on studying application data, by contributor jurisdiction? |

#### AUD-031 — No research question on validating the validator · **Medium**
- **Affected:** RESEARCH_LOG; TESTING_STRATEGY.
- **Issue:** The documents don't plan to measure the framework's own error rates. Courts and accreditation bodies commonly expect known error rates for forensic methods.
- **Recommendation:** Add RQ-019, "How should Corrobora Verify's own matching and classification error rates be measured and reported?". Link it to RQ-009 so that error-rate reporting is not confused with confidence scores.

### G. Dependency and licensing

#### AUD-032 — Commercial tool terms may restrict benchmarking and publication · **High**
- **Affected:** SUPPORTED_TOOLS §5; RESEARCH_METHODOLOGY §6; TESTING_STRATEGY §4; ROADMAP risks.
- **Issue:** Some commercial software licences restrict publishing comparative results or redistributing outputs. This could block the corpus, golden reports and a DFIR Review publication involving those tools. This is a risk to review, not a legal conclusion.
- **Recommendation:** Make the licence review (RQ-008) a gate before any commercial-tool adapter work or publication. Start with ALEAPP and iLEAPP, whose open-source status makes them lower-risk (their licences are still to be verified). Seek legal advice where terms are unclear.

#### AUD-033 — No dependency pinning or software bill of materials · **Medium**
- **Affected:** REQUIREMENTS NFR-006; CONTRIBUTING §3–4; TESTING_STRATEGY.
- **Recommendation:** Require a lock file, a software bill of materials (SBOM) for releases, and recording of dependency versions in reports. Add licence scanning to CI. Choose a dataset licence (for example a Creative Commons variant) separately from the code licence.

#### AUD-034 — Python support lifecycle isn't planned · **Low**
- **Affected:** REQUIREMENTS NFR-001.
- **Issue:** Python 3.11 reaches end of life in October 2027, which falls inside the likely roadmap.
- **Recommendation:** Adopt a policy of supporting the oldest Python release that still receives security fixes. Keep the minimum version under review.

### H. Reproducibility

#### AUD-035 — Byte-identical cross-platform reports may not be achievable · **Medium**
- **Affected:** REQUIREMENTS NFR-005, AC-03; TESTING_STRATEGY §6.
- **Issue:** Several things can vary between runs or platforms:
  - the SQLite library version bundled with Python;
  - path separators in `original_path`;
  - ledger timestamps;
  - float serialisation;
  - SQL query results without `ORDER BY`;
  - the deterministic `artifact_id` derivation, which is still TBD.
- **Recommendation:**
  - Define a canonical JSON form (key order, number format, path normalisation).
  - Separate run metadata into its own block.
  - Require `ORDER BY` in every validation query.
  - Compare across platforms on the canonical *findings* block.
  - Decide the `artifact_id` derivation before Phase 1.

#### AUD-036 — Environment capture is incomplete · **Medium**
- **Affected:** REQUIREMENTS FR-053; DATA_MODEL §7.3.
- **Issue:** Reports don't record the SQLite library version, the Python version, the OS or dependency versions. Reproduction with commercial tools also depends on licence access.
- **Recommendation:** Add these fields. In the reproducibility statements, document that commercial-tool results can be reproduced only by licence holders.

### I. MVP feasibility

#### AUD-037 — The MVP depends on a dataset that doesn't exist yet, with no fallback · **High**
- **Affected:** REQUIREMENTS MVP-03, MVP-07; ROADMAP M2–M3; RESEARCH_METHODOLOGY §4.
- **Issue:** Everything downstream depends on DS-001 (Approach A: devices, accounts, acquisition). No timeline, owner or fallback exists. MVP-04 also counts the generic CSV adapter as a "validated" adapter, but validating a user mapping doesn't test tool behaviour.
- **Recommendation:**
  - Restrict the MVP to one platform with a free named tool (ALEAPP for Android or iLEAPP for iOS).
  - Restrict it to the **Active and Unknown** record states only.
  - Redefine MVP-04 as "one named-tool adapter validated, plus a generic adapter tested for mapping correctness".
  - Add a Phase 0 deliverable: a dataset production plan with owner and equipment.

  *Needs approval: D-09.*

#### AUD-038 — The independent-reproduction gate at M3 may stall the release · **High**
- **Affected:** ROADMAP M3; RESEARCH_METHODOLOGY §7.
- **Issue:** The release depends on external volunteers, while the project is not yet public and has no licence.
- **Recommendation:** Allow an MVP pre-release at M3 with the reproduction requirement moved to a v0.2 / M4 gate. Alternatively, line up named external reviewers during Phase 0.

### J. Community contribution readiness

#### AUD-039 — Foundational community files are missing · **Medium**
- **Affected:** CONTRIBUTING §1, §11; KNOWLEDGE_INDEX.
- **Issue:** The set has no licence, README, CODE_OF_CONDUCT, SECURITY.md, governance document or contributor agreement decision (DCO vs CLA). Issue templates are only listed. CONTRIBUTING invites Phase 0 research contributions but there is no public place to submit them.
- **Recommendation:** Before M0, decide the licence, governance and DCO/CLA question. Then add README, CODE_OF_CONDUCT, SECURITY and GOVERNANCE documents and the actual templates. *Needs approval: D-10.*

#### AUD-040 — CLAUDE.md has conflicting instructions · **Low**
- **Affected:** CLAUDE.md §5, §8.
- **Issue:** §5 requires running Ruff, Mypy and Pytest, while §8 forbids installing software without permission. Running tests also writes cache files.
- **Recommendation:** State that running the tools if they are already installed is allowed, that installing them needs permission, and that cache and build artefacts inside the repository are acceptable.

#### AUD-044 — Code-quality merge gates can't be met in Phase 0 · **Medium**
- **Affected:** TESTING_STRATEGY §10; CONTRIBUTING §8 (PR checklist: tests, CI on Windows and Linux); CLAUDE.md §5.
- **Source:** Greptile review of PR #1, confirmed against the documents. This extends AUD-040, which covered only the install conflict in CLAUDE.md.
- **Issue:** Every PR must pass Ruff, Mypy, Pytest and cross-platform CI. In Phase 0 there is no code, no test suite and no CI (ROADMAP places CI in Phase 1). Documentation and research PRs, which are exactly the contributions Phase 0 invites, can't meet these gates.
- **Recommendation:**
  - Apply the code-quality gates only to PRs that change code, and only once CI exists.
  - Define a documentation and research PR checklist: links resolve, version and date bumped, verified findings vs hypotheses labelled, no real data.
  - Align the wording in CLAUDE.md §5 and CONTRIBUTING §8.

  *Needs approval: D-14.*

### K. Duplication

#### AUD-041 — Forensic rules are restated in five places · **Low**
- **Affected:** FORENSIC_PRINCIPLES (owner), REQUIREMENTS §4, PROJECT_OVERVIEW §8, CLAUDE.md §4, FORENSIC_PRINCIPLES §9. Classification names and record states are also duplicated as literals in DATA_MODEL and DECISIONS.
- **Issue:** Edits will drift out of sync, as the record states already have: FIR-007 lists four states and FR-014 lists five.
- **Recommendation:** Keep the FIR table as the testable form and label the other copies "summary — see owner". Have DATA_MODEL refer to the VALIDATION_RULES and FORENSIC_PRINCIPLES definitions by name. Make FIR-007 consistent with FR-014.

## 5. Positive observations

- Verified findings and hypotheses are clearly separated, and no verified findings are claimed.
- No WhatsApp schema is fabricated, and the examples are explicitly fictional.
- Every tool integration is correctly shown as unvalidated, and WAInsight and Crush Forensics carry no capability claims.
- The "agreement ≠ accuracy" and "disagreement ≠ error" principles appear consistently.
- All relative links and section anchors resolve.

## 6. Recommended correction plan (partly applied)

Applied: AUD-001, AUD-003, AUD-007, AUD-009, AUD-017, AUD-018, AUD-030, AUD-031, AUD-037 and AUD-038. AUD-023 is settled by limiting the MVP to extracted files. AUD-039 is settled for the licence and sign-off only. AUD-013 is reflected as a proposed rule. Every other finding is still open, including those that need no separate decision, such as AUD-042. The findings below are kept as originally written and describe v0.1.0 of the set.

| Order | Action | Findings | Documents touched |
|---|---|---|---|
| 1 | Redesign the copy tiers and database access service; make EXP-001 a gate | AUD-001, 002, 004, 014 | REQUIREMENTS, FORENSIC_PRINCIPLES, ARCHITECTURE, TESTING_STRATEGY, DECISIONS |
| 2 | Revise matching, duplicate and classification logic | AUD-003, 012, 013, 020, 042, 043 | VALIDATION_RULES, DATA_MODEL, REQUIREMENTS, TESTING_STRATEGY |
| 3 | Fix approval labels and decision IDs | AUD-007, 010, 011 | REQUIREMENTS, DECISIONS, KNOWLEDGE_INDEX, all headers |
| 4 | Revise record-state model and classification wording | AUD-017, 018, 019 | FORENSIC_PRINCIPLES, DATA_MODEL, VALIDATION_RULES |
| 5 | Add security and threat-model requirements | AUD-021, 022 | REQUIREMENTS, ARCHITECTURE, TESTING_STRATEGY, CONTRIBUTING |
| 6 | Resolve dataset, acquisition and identifier contradictions | AUD-008, 009 | REQUIREMENTS, FORENSIC_PRINCIPLES, RESEARCH_METHODOLOGY, TESTING_STRATEGY |
| 7 | Add the missing requirements and research questions | AUD-023 to 026, 030, 031 | REQUIREMENTS, DATA_MODEL, RESEARCH_LOG |
| 8 | Rescope the MVP and roadmap gates | AUD-037, 038 | REQUIREMENTS, ROADMAP |
| 9 | Add reproducibility, dependency and licensing measures | AUD-032 to 036 | REQUIREMENTS, TESTING_STRATEGY, SUPPORTED_TOOLS, CONTRIBUTING |
| 10 | Scope merge gates to Phase; add a docs/research PR checklist | AUD-040, 044 | TESTING_STRATEGY, CONTRIBUTING, CLAUDE.md |
| 11 | Editorial clean-up | AUD-005, 006, 015, 016, 027 to 029, 039, 041 | Various |

Every changed document would move to v0.2.0 with an updated date. A change-history entry would reference these audit IDs.

## 7. Outstanding decisions requiring your approval

**Approved on 2026-12-16:** D-01 (DEC-A-008), D-02 (DEC-A-014), D-03 (DEC-A-009), D-04 (DEC-A-010), D-05 (DEC-A-015), D-06 (DEC-A-016), D-08 (DEC-A-017), D-09 (DEC-A-011), D-10 for the licence and DCO sign-off (DEC-A-012, DEC-A-018), D-11 (DEC-A-019), D-12 (DEC-A-020), D-07 (DEC-A-022), D-13 (DEC-A-023) and D-14 (DEC-A-024). **Pending:** the governance part of D-10.

| ID | Decision | Recommended option | Findings |
|---|---|---|---|
| D-01 | Adopt three-tier evidence copies (original / never-opened reference / disposable analysis copies) | Approve | AUD-001 |
| D-02 | Replace "Approved (PI)" with "Mandated (PI)"; confirm or amend DEC-A-001 to 007, including whether the GUI is barred until CLI v1.0 | Approve the relabel; confirm each DEC-A item | AUD-007 |
| D-03 | Separate identity matching from time comparison; add an offset-aware tier that always needs review | Approve | AUD-003 |
| D-04 | Split recovery location from interpreted record state; recovered data defaults to "Not current (cause unknown)" | Approve | AUD-017 |
| D-05 | Wording of the top classification: keep "Validated" with a mandatory definition, or rename it (for example "Corroborated by Evidence") | Keep the name and add the mandatory definition; revisit after peer review | AUD-018 |
| D-06 | Policy on project-owned test phone numbers in datasets, and whether published datasets must have identifiers replaced | Permit project-owned numbers; decide on replacement before the first publication | AUD-009 |
| D-07 | Add a security requirements section and SECURITY.md, treating all evidence as untrusted | Approve | AUD-021, 022 |
| D-08 | MVP input scope: pre-extracted files only, or also ZIP/TAR/backup containers | Pre-extracted files only for the MVP; containers in Phase 4 | AUD-023 |
| D-09 | Rescope the MVP: one platform with a free tool, Active/Unknown states only, revised MVP-04 | Approve; choose the platform after RQ-002 | AUD-037 |
| D-10 | Licence, governance model and DCO vs CLA | Decision needed from you; the audit makes no licence recommendation without legal input | AUD-039, DEC-O-001, DEC-O-007 |
| D-11 | Independent reproduction as a gate for M3 or for M4 | Move it to M4 and allow an M3 pre-release | AUD-038 |
| D-12 | Approve adding RQ-010 to RQ-019 to the research log | Approve | AUD-030, 031 |
| D-13 | Change VR-DUP-01 so tier 02/03 matches are "possible duplicates" needing review; require stronger evidence for `duplicate` | Approve | AUD-043 |
| D-14 | Limit Ruff/Mypy/Pytest/CI merge gates to code PRs once CI exists; add a docs/research PR checklist | Approve | AUD-044 |

Corrections for the pending decisions can be applied once they are approved. Software implementation stays on hold until M0 is met.
