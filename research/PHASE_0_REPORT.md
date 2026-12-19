# Phase 0 Report

| Field | Value |
|---|---|
| Document version | 0.10.0 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-19 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [KNOWLEDGE_INDEX.md](../docs/KNOWLEDGE_INDEX.md) · [ROADMAP.md](../docs/ROADMAP.md) · [DECISIONS.md](../docs/DECISIONS.md) |

## 1. Recommendation

**Revise, then proceed.** The idea addresses a real gap, but the scope should be narrower than the current documents describe.

Corrobora Verify should be a **reconciliation and explanation layer** that sits on top of existing tools. It should not become another parser, recovery tool or general tool-testing framework. Two conditions should be met before any code is written:

1. **A manual pilot** on one public image shows that record-level comparison works and reveals differences worth explaining.
2. **Examiners confirm** that they would use the result.

If either fails, the fallback is still useful: a public set of regression cases and contributions to existing tools.

## 2. Basis

| Done | Not done |
|---|---|
| Read literature, guidance and specifications | Systematic review |
| Read tool documentation and source code at recorded commits; ran two tools on one public image ([pilot](tools/T4_PILOT_RESULTS.md)) | Ran a commercial tool, or any tool on a second image |
| Collected reported WhatsApp structures; inventoried the WhatsApp databases of one public Android image ([DS-002](datasets/DS-002_INVENTORY.md)) | Examined an iOS WhatsApp database, or a second Android image |
| One exploratory check on a fabricated SQLite database; EXP-001 on Windows and Linux | Any independent reproduction |
| Reviewed open-source licences | Legal review; commercial licence agreements |

There are still **no verified findings**. In validation terms this is document and code review, one experiment on fabricated data, and unreproduced runs on one public image, including one pilot comparison of two tools.

## 3. Main conclusions

| # | Conclusion | Confidence basis |
|---|---|---|
| 1 | No open project found reconciles several tools' mobile messaging reports record by record and explains the differences. | Scoping search; absence is not proof |
| 2 | The concept is not new. DEX proposed comparable examinations in 2009, and [ADARE](https://arxiv.org/abs/2605.28476) lists cross-tool normalization and diffing as future work. | Abstract; paper read |
| 3 | Agreement between tools can be misleading. Autopsy and Crush can both run LEAPP-derived code. | Source and documentation |
| 4 | ALEAPP and iLEAPP do not export WhatsApp message identifiers, which limits exact matching. | Source code |
| 5 | Common ways of opening SQLite either alter sidecar files or ignore the WAL. | Documentation and preliminary check |
| 6 | Existing source code already documents real causes of difference, such as messages dropped by a join to contacts. | Source code |
| 7 | Public images make schema research possible now. Realistic data with message-level ground truth is still missing. | Published lists |
| 8 | Evidence that examiners want this particular solution is weak. | None collected |

Details: [gap analysis](feasibility/RESEARCH_GAP_ANALYSIS.md), [technical feasibility](feasibility/TECHNICAL_FEASIBILITY.md), [tools](tools/EXISTING_TOOLS_ANALYSIS.md), [literature](literature/LITERATURE_REVIEW.md).

## 4. Proposed revisions

| Topic | Current | Proposed | Related |
|---|---|---|---|
| Purpose | Validation and reconciliation framework | Reconcile reports and explain differences | PROJECT_OVERVIEW |
| First platform | Undecided | Android | DEC-O-005 |
| First tools | Several | ALEAPP (LAVA output) plus one tool that keeps message ids | SUPPORTED_TOOLS |
| Record states | Includes deleted | Active and WAL-resident; everything else "unknown" | D-04, D-09 |
| Evidence copies | Working copy | Original, reference copy, disposable analysis copy | D-01 |
| Matching | Time is part of the key | Time is supporting evidence only | D-03 |
| Corroboration | Number of agreeing tools | Agreement plus recorded lineage | New |
| Plugin API | Public from Phase 1 | Internal until a second schema uses it | DEC-P-001, DEC-P-002 |
| Deleted-record recovery | Phase 4 feature | Import from tools such as FQLite; do not build | ROADMAP |

**Approved on 2026-12-16:** first platform (DEC-A-013), record states (DEC-A-010, DEC-A-011), evidence copies (DEC-A-008), matching (DEC-A-009), purpose (DEC-A-026), corroboration (DEC-A-027), plugin API (DEC-A-028) and deleted-record recovery (DEC-A-029). ALEAPP is approved as the named tool. **Approved on 2026-12-17:** WhatsApp-Chat-Exporter as the second tool for the pilot (DEC-A-030).

## 5. Consistency of the project documents

The [knowledge audit](../docs/KNOWLEDGE_AUDIT.md) lists 44 issues, 3 of them critical. Only the governance part of D-10 is still pending; the other decisions were approved on 2026-12-16 and applied to the documents. Further points found:

| # | Issue | Suggested fix |
|---|---|---|
| 1 | The repository has an MIT licence, but DEC-O-001 and CONTRIBUTING say none is chosen. | Fixed: MIT confirmed (DEC-A-012). |
| 2 | Local documents were in `Corrobora-Verify-Project-Knowledge/`, while plans refer to `docs/` and `research/`. | Fixed: PR #1 set up `docs/`, and this work now follows it. DEC-O-004 is closed (DEC-A-025). |
| 3 | Every document is still a draft. | Maintainer approval. |
| 4 | The phase is called "Phase 0B" in the request, but ROADMAP defines only Phase 0. | Define or drop the sub-phase. |
| 5 | ARCHITECTURE places experiments in `docs/research/`; this work is in `research/`. | Fixed: research documents live in `research/` (DEC-A-025). |
| 6 | KNOWLEDGE_AUDIT was missing from the index. | Added in index v0.2.0. |

## 6. M0 status

| Criterion | Status |
|---|---|
| Knowledge documents approved | Not met; maintainer decision |
| Literature review logged | Met as a scoping review; three close sources still to read |
| Overlap analysis and go/no-go recorded | Analysis done; go/no-go not yet recorded |
| Viable dataset path documented | Met for schema research ([DS-002](datasets/DS-002_INVENTORY.md)) |
| Licence decision | Met (DEC-A-012) |
| Dataset production plan | Not met; no owner or equipment list |
| Safe read-only SQLite procedure verified | Not met; EXP-001 run on Windows and Linux, not reproduced ([results](experiments/EXP-001_RESULTS.md)) |

**M0 is not complete, so Phase 1 should not start.**

## 7. Community contributions

1. Propose message identifiers for LEAPP WhatsApp reports.
2. Publish small fabricated databases that each reproduce one cause of difference.
3. Contact the ADARE and Puma authors about shared work on mobile data.
4. Ask the authors of the schema-drift study to publish the WhatsApp schemas; their repository currently holds only a README.

Nothing has been sent to anyone.

## 8. Proposed next tasks

None may start without maintainer approval.

### T1 — Settle the open decisions
D-01 to D-14, DEC-O-001, DEC-O-004, DEC-O-005 and the revisions in section 4.

*Done except for governance (D-10, DEC-O-007), which the maintainer left open.*
- [ ] Each has a recorded outcome, date and decider in DECISIONS.
- [ ] Knowledge set updated accordingly, with no contradiction left on licence, matching or evidence copies.

### T2 — Run EXP-001, safe SQLite access
*[Protocol](experiments/EXP-001_PROTOCOL.md) approved. Run on Windows and Linux. Supported with limits (DEC-A-021). Open: independent reproduction ([results](experiments/EXP-001_RESULTS.md)).*
- [ ] Written protocol exists before the run.
- [ ] Fabricated databases cover: WAL with and without `-shm`, rollback journal, empty WAL, damaged WAL, read-only folder, path with spaces.
- [ ] Run on Windows and Linux, at least three times each, with Python and SQLite versions recorded.
- [ ] Reference copies have identical SHA-256 values before and after every run.
- [ ] WAL-only rows and WAL deletions are reported correctly, and failures are listed.
- [ ] One other person repeats it before it becomes a verified finding.

### T3 — Prepare one public Android image
- [x] Terms confirmed and recorded.
- [x] Published MD5 matched, and SHA-256 recorded on receipt.
- [x] Image stored outside the repository, read-only.
- [x] Schema inventory contains structure and counts only, with no message content.

**Status:** done. See the [DS-002 schema inventory](datasets/DS-002_INVENTORY.md). It holds 230 message rows, so T4 compares all of them.

### T4 — Manual pilot comparison
Run pinned versions of ALEAPP and one tool that keeps message ids on the same copy from T3. Depends on T2 and T3.

**Status:** run on 2026-12-19 with ALEAPP v2026.5.0 and WhatsApp-Chat-Exporter 0.14.0 (DEC-A-030), before the independent reproduction in T2, by the maintainer's choice. See the [pilot results](tools/T4_PILOT_RESULTS.md). **The core idea worked in part:** differences could be explained, but only 45 of 229 messages could be matched between the two reports, because ALEAPP's message reports have no identifier.

- [x] At least 100 messages compared by hand, or every message if there are fewer. *All 230 rows, by script rather than by eye.*
- [x] Every record in either report is matched, ambiguous or unmatched; totals add up. *For messages. Contacts could not be compared.*
- [x] Rate of ambiguous matches reported, with and without identifiers.
- [x] Each difference has a cause backed by a check, or is marked "unknown".
- [x] Result states plainly whether the project's core idea worked.

### T5 — Practitioner survey
- [ ] No more than ten questions, with no case details requested.
- [ ] Maintainer approves text and channel before it is posted.
- [ ] Target of 15 responses; result reported even if unfavourable.

### T6 — Finish the close reading
- [ ] RVEF, the Chae protocol, Argus and the full DEX paper read, or recorded as unobtainable.
- [ ] Gap analysis updated if any of them covers the same ground.

### T7 — Threat model and legal questions
- [ ] Threat model covers hostile databases, reports, paths and HTML output.
- [ ] Legal question on scripted WhatsApp use written down and sent to an adviser, or class B data postponed.

**Suggested order:** T1 and T2 first; T3, T5, T6 and T7 alongside; T4 last. T4 and T5 together decide go or no-go.

Running the experiment scripts in T2, installing the tools for T4 in an isolated environment and downloading an image for T3 each need approval.

## 9. Limitations

- Searches were in English and partly blocked; see [sources not accessed](literature/LITERATURE_REVIEW.md#8-sources-not-accessed-or-not-fully-read).
- Reading source code shows intent, not behaviour. Tool behaviour must be confirmed by running the tools.
- Several repositories changed on the day they were read. Findings apply to the recorded commits.
- Image row counts come from the LEAPP projects, not from independent ground truth.
- The community discussion that prompted the project was not located.

## 10. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Initial report. |
| 2026-12-16 | v0.2.0: recorded approved decisions and the EXP-001 draft. |
| 2026-12-16 | v0.3.0: EXP-001 protocol approved and scripts written. |
| 2026-12-16 | v0.4.0: updated decision status and file locations. |
| 2026-12-16 | v0.5.0: recorded the EXP-001 runs on Windows and Linux. |
| 2026-12-16 | v0.6.0: S07 accepted as a documented limit. |
| 2026-12-16 | v0.7.0: recorded DEC-A-022 to DEC-A-029. |
| 2026-12-16 | v0.8.0: T3 completed. |
| 2026-12-16 | v0.8.1: section 2 updated for DS-002. |
| 2026-12-17 | v0.9.0: T4 tools chosen and installed. |
| 2026-12-19 | v0.10.0: T4 pilot run and results recorded. |
