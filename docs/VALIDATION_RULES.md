# Validation Rules

| Field | Value |
|---|---|
| Document version | 0.3.0 |
| Status | Draft — classification names **Mandated (PI)**; criteria and rules **Proposed** |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [FORENSIC_PRINCIPLES.md](FORENSIC_PRINCIPLES.md) · [DATA_MODEL.md](DATA_MODEL.md) · [REQUIREMENTS.md](REQUIREMENTS.md) · [TESTING_STRATEGY.md](TESTING_STRATEGY.md) |

## 1. Purpose

This document defines how Corrobora Verify compares sources, detects discrepancies and assigns classifications. It is the single source of truth for classification criteria. Rule IDs (`VR-…`) are cited in every validation result so reports are traceable to these rules.

All thresholds and tolerances below are **Proposed** and marked TBD where research is needed.

## 2. Validation classifications

The five classifications are fixed by the project instructions (Mandated, PI). The criteria are Proposed.

| Classification | Criteria (Proposed) | Typical example |
|---|---|---|
| **Validated** | Independent examination of the underlying evidence is consistent with the subject, and all compared fields agree within defined rules. See the mandatory definition in section 2.3. | Tool reports a message; an independent query finds the same record with matching content, participants and time. |
| **Partially Validated** | Some fields are confirmed by evidence; others could not be checked (not stored, not exported, or out of scope). No field is contradicted. | Content and sender confirmed; tool omits the received time, so it cannot be compared. |
| **Discrepancy Detected** | Evidence and/or sources differ on at least one field or count, and the cause is not established as an error by any party. | One-hour timestamp difference with no stated time zone in the tool report. |
| **Contradicted by Evidence** | The underlying evidence directly and unambiguously conflicts with a source's claim, and the evidence's interpretation rests on a verified finding. | Tool reports a message as outgoing; the verified direction field in the evidence shows incoming. |
| **Unable to Validate** | Evidence required to check the subject is unavailable, unreadable, outside the supported scope, or the match is unresolved. | Tool reports a record from a file that was not provided for examination. |

### 2.1 Mandatory content

Every classification includes (FR-044):

- **Evidence** — provenance references; for *Unable to Validate*, a statement of what evidence was missing and why.
- **Explanation** — plain language, describing what was compared and observed.
- **Limitations** — at least one, covering scope, version coverage, or assumptions.

### 2.2 Guardrails

- *Contradicted by Evidence* requires the interpretation of the evidence (e.g. what a column means) to rest on a **verified finding**. If it rests on a hypothesis, the maximum classification is *Discrepancy Detected*.
- Agreement among tools without evidence support can never yield *Validated*. It yields at most *Unable to Validate* with an explanation (FIR-008). The explanation states any shared lineage (FR-057).
- Absence of a record in evidence alone never yields *Contradicted by Evidence* (FIR-010).
- No numerical confidence scores (DEC-A-007).

### 2.3 Meaning of "Validated"

This definition is mandatory wherever the classification is explained, and in every report that uses it (DEC-A-015, FR-055):

> **Validated** means consistent with the examined evidence, under the stated interpretation and plugin version. It does not establish that the underlying event occurred as described.

## 3. Record matching methodology

Matching pairs records from two or more sources that represent the same real-world event.

### 3.1 Principles

- **Deterministic:** stable ordering, no randomness, documented tie-break behaviour (ties go to manual review, not to an arbitrary choice).
- **Tiered:** strongest identifiers first, weaker composite keys after.
- **One-to-one by default:** a record can be matched to at most one record in another source; anything else is ambiguous.
- **Explainable:** each match records which tier and which fields produced it.
- **Identity before time:** tiers 01–03 leave time out. Times are compared only after records are paired (DEC-A-009).

### 3.2 Match tiers (Proposed)

| Rule | Tier | Keys | Notes |
|---|---|---|---|
| VR-MATCH-01 | Source identifier | Same evidence file + same source record locator (e.g. row identifier) | Only when both sources expose the locator and it is verified as stable. |
| VR-MATCH-02 | Source message key | Same `source_message_key` within the same conversation | Requires verification that the key is unique and stable (TBD per app). |
| VR-MATCH-03 | Composite identity | conversation + direction + sender + `body_text_hash` | Matched only if there is exactly one candidate on each side. Otherwise ambiguous. Not usable when the text is empty or missing. |
| VR-MATCH-04 | Time-supported candidate | conversation + direction + message kind, plus time that agrees within tolerance T2 or after one systematic offset from VR-TIME-02 to 04 | Applies to records left unmatched or ambiguous by tiers 01–03. Yields a **candidate pairing**, never a match. Always sent to manual review. |

Tolerance T1 applies to time comparison (section 4), and T2 to VR-MATCH-04. Both must be justified by experiment before use (RQ-005).

Repeated identical messages, such as several "ok" replies in one chat, are expected to be ambiguous at tier 03. Time may be used to order the candidates shown to the reviewer, but not to choose between them.

### 3.3 Match outcomes

| Outcome | Meaning |
|---|---|
| Matched | Exactly one candidate in each source at the highest applicable tier. |
| Unmatched | No candidate found in a given source. |
| Ambiguous | More than one candidate at the same tier, or conflicting tiers. |
| Candidate | Paired only by VR-MATCH-04. Classified *Unable to Validate* until reviewed (Proposed). |

## 4. Timestamp discrepancy detection

These rules run on pairs already matched by tiers 01–03. VR-MATCH-04 also uses VR-TIME-02 to 04 to propose candidates.

| Rule | Check | Output |
|---|---|---|
| VR-TIME-00 | Before comparing pairs one by one, test whether a single offset explains most differences between two sources. | One source-level observation that lists the affected pairs. The cause is a hypothesis unless verified. |
| VR-TIME-01 | Both values normalized to UTC using recorded conversion rules. If either cannot be normalized → *Unable to Validate* for that field. | |
| VR-TIME-02 | Difference is a whole multiple of 15 minutes (≤ 14 h). | `timestamp_mismatch` with candidate explanation "time zone or DST display difference" — **hypothesis** unless the tool's zone handling is verified. |
| VR-TIME-03 | Difference equals a factor-of-1000 scale (s vs ms, ms vs µs). | Candidate explanation "precision/unit misinterpretation" — hypothesis unless verified. |
| VR-TIME-04 | Difference equals a known epoch offset (e.g. Unix vs Apple absolute time: 978,307,200 s). | Candidate explanation "epoch misinterpretation" — hypothesis unless verified. |
| VR-TIME-05 | Difference is sub-second and one source has lower precision. | Treated as precision truncation, not a discrepancy, **only** if the lower-precision value is the truncation or rounding of the higher (rule recorded). |
| VR-TIME-06 | Any other difference greater than T1. | `timestamp_mismatch`, cause unknown. |

Original raw values are always reported next to normalized values.

## 5. Missing and duplicate record detection

| Rule | Check | Classification guidance |
|---|---|---|
| VR-MISS-01 | Record in evidence, absent from tool report. | *Discrepancy Detected*. Candidate causes (hypotheses): tool scope (e.g. excludes deleted/system records), filtering, unsupported version. |
| VR-MISS-02 | Record in tool report, absent from evidence examined. | *Unable to Validate* unless evidence demonstrates the record could not exist there (requires verified finding), in which case *Contradicted by Evidence*. |
| VR-MISS-03 | Count mismatch between sources. | `count_mismatch` discrepancy, always broken down into the record-level results that explain it. A count difference is never reported without the breakdown. |
| VR-DUP-01 | Same source contains two records with the same source record locator (tier 01), or two records with a verified historical-version relationship. | `duplicate` discrepancy. Distinguish duplicates in evidence from duplicates introduced by a report. |
| VR-DUP-02 | Record appears both in live content and in a recovery location. | Not a duplicate by default; reported as related records with states shown. |
| VR-DUP-03 | Same source contains two records that match each other only at tier 02, or at tier 03 with identical raw timestamps (DEC-A-023). | `possible_duplicate` discrepancy, always sent to manual review. They may be separate messages. Never reported or counted as a `duplicate`. |

## 6. Ambiguous match handling

- VR-AMB-01: Any ambiguous outcome produces an `ambiguous_match` discrepancy and sets `manual_review.required = true`.
- VR-AMB-02: All candidates are listed with the fields that matched and those that differed.
- VR-AMB-03: Ambiguous subjects are classified *Unable to Validate* until a reviewer resolves them.
- VR-AMB-04: Reviewer resolutions are recorded in provenance with reviewer identity (pseudonymous ID acceptable), time and rationale. The automated result is retained, not overwritten.

## 7. Evidence-based explanations

Explanations must:

1. State what was compared (sources, fields, rule IDs).
2. State what was observed, with values.
3. State causes **only** if demonstrated by evidence; label as `verified` with a `VF-` reference.
4. List other plausible causes as `hypothesis`, never as conclusions.
5. Avoid language that assigns fault (prefer "differs from" over "is wrong").
6. State what additional evidence could resolve the question, where known.

Template:

> *Compared* {sources} on {fields} using {rules}. *Observed* {values}. *Established cause:* {cause with VF ref | "not established"}. *Possible causes (unverified):* {list}. *Would be resolved by:* {evidence}.

## 8. Manual review requirements

Manual review is **required** when:

- a match is ambiguous (VR-AMB-01) or a pairing is only a candidate (VR-MATCH-04);
- two records are possible duplicates (VR-DUP-03);
- a classification of *Contradicted by Evidence* is produced (second-person check recommended; mandatory policy TBD);
- an adapter marked "unvalidated" contributed to the result;
- a record state other than Active was assigned using a method not yet verified;
- a timestamp could only be normalized using an assumption.

Review records: reviewer ID, date, decision, rationale, and any additional evidence consulted. Reports show both the automated result and the review outcome.

## 9. Open questions

- TBD: Tolerances T1/T2 (RQ-005).
- TBD: How often tier 03 is ambiguous on realistic data, and whether the order of messages could safely reduce it.
- TBD: Whether to rename *Validated* after peer review (DEC-A-015).
- TBD: Whether *Contradicted by Evidence* always requires second-person review.
- TBD: How to classify aggregate subjects (e.g. a whole conversation) from record-level results.
- TBD: Handling of edited messages and multiple versions.
