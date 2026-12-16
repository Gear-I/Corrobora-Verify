# Research Gap Analysis

| Field | Value |
|---|---|
| Document version | 0.1.0 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [LITERATURE_REVIEW.md](../literature/LITERATURE_REVIEW.md) · [FEATURE_COMPARISON.md](../tools/FEATURE_COMPARISON.md) · [PHASE_0_REPORT.md](../PHASE_0_REPORT.md) |

## 1. Question

Does Corrobora Verify address a meaningful gap in digital forensics?

**Answer: probably yes, but a narrower one than the current documents describe.** No open project was found that takes several tools' reports on the same mobile messaging evidence, matches them record by record, checks disputed records against the source database and explains the difference reproducibly. Most of the parts exist separately.

This rests on a scoping review with the limits listed in the [literature review](../literature/LITERATURE_REVIEW.md#2-method-and-limits).

## 2. What already exists

| Need | Already served by | Consequence |
|---|---|---|
| Parsing WhatsApp | ALEAPP, iLEAPP, WAInsight, chat4n6, WhatsApp-Chat-Exporter | **Do not build another general parser.** |
| Testing tools against known data | CFTT, AutoDFBench, ADARE | Reuse cases and concepts. |
| Generating reference data | Puma | Use if legally cleared. |
| Recovering deleted SQLite records | FQLite, sqlite-dissect, chat4n6, commercial tools | Do not build recovery. Import results. |
| Describing provenance | CASE, DEX | Adopt vocabulary. |
| Warning when a parser meets an unknown schema | Guard prototype in LIT-005 | Reuse the idea. |

## 3. What appears to be missing

| ID | Gap | Support | Strength |
|---|---|---|---|
| G-1 | Record-level reconciliation of several tools' messaging reports | None found in the projects examined. LIT-002 describes the need; LIT-003 lists automated normalization and diffing as future work. | Moderate |
| G-2 | Explaining **why** records differ, with evidence | Causes are documented only piecemeal, in code comments and blogs. | Moderate |
| G-3 | Recording whether tools are independent | LIT-002 states the problem. Autopsy and Crush both reuse LEAPP. | Strong for the problem; moderate for lack of a solution |
| G-4 | Public messaging data with ground truth and preserved WAL | None found. | Moderate |
| G-5 | Message identifiers in LEAPP WhatsApp reports | Read directly in source code. | Strong |

## 4. Overlap with closest projects

| Project | Overlap | Difference today | Could the gap close? |
|---|---|---|---|
| ADARE | High, in planned direction | Tests tools on desktop artifacts with known data; not casework on phones | **Yes.** Plans are published. |
| chat4n6 | Medium | Analyses evidence itself; does not import other tools' reports | Possibly |
| LIT-005 microbenchmark | Medium | One tool, research scripts | Author proposes multi-parser work |
| DEX | High in concept | Not maintained | Unlikely |
| AutoDFBench | Medium | Scores tools; no case reports | Possibly |
| Commercial suites | Unknown | No cross-vendor reconciliation found in public material | Unknown |

## 5. Is there demand?

Evidence for the problem is reasonable. Evidence for demand for **this solution** is weak.

| Evidence | Weight |
|---|---|
| Guidance tells examiners to compare tools (SANS, SWGDE, UK regulator) | Moderate |
| A survey cited in LIT-002 found 55% regularly use several tools | Moderate; original survey not read |
| Published work shows silent parser failure (LIT-005) and schema drift (LIT-018) | Moderate; LIT-005 is not peer reviewed |
| The community discussion that prompted the project | Not located; should be linked in the research log |
| Direct statements from examiners that they would use it | **None collected** |

A short practitioner survey is the cheapest way to reduce this uncertainty.

## 6. Where the project could be distinctive

1. **Explained differences.** "Message 42 is absent from tool B because it exists only in the WAL", with the check that supports it.
2. **Independence-aware corroboration.** Agreement between tools with shared code is labelled as such.
3. **Honest limits.** Ambiguous and unexplained results remain visible.
4. **Shared regression cases.** Every confirmed difference becomes a small fabricated database that any project can use.

The fourth point has value even if the software is never widely adopted.

## 7. Claims to avoid

- "First", "only" or "unique".
- "Validates forensic tools". It compares specific reports on specific evidence.
- "NIST-compliant" or similar.
- Support for any application, schema or tool before it has been tested.

## 8. What would change this conclusion

| Finding | Effect |
|---|---|
| ADARE or another project ships mobile cross-tool comparison | Contribute there instead |
| Pilot shows most LEAPP records cannot be matched unambiguously | Work on identifiers upstream first |
| Examiners report that differences are rare or already easy to explain | Reduce to a regression dataset and methodology |
| RVEF, the Chae protocol or Argus already covers the method | Adopt that method; keep only the tooling |

## 9. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Initial analysis. |
