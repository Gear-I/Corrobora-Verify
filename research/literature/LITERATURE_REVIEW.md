# Literature Review

| Field | Value |
|---|---|
| Document version | 0.1.0 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [PHASE_0_REPORT.md](../PHASE_0_REPORT.md) · [RESEARCH_GAP_ANALYSIS.md](../feasibility/RESEARCH_GAP_ANALYSIS.md) · [RESEARCH_LOG.md](../RESEARCH_LOG.md) |

This review addresses RQ-001: what prior work already covers cross-tool validation, and where does Corrobora Verify overlap? All sources were accessed on 2026-12-16.

## 1. Evidence labels

These labels are used in every document under `research/`.

| Label | Meaning |
|---|---|
| **Read** | The primary source itself was read, in full or in the part relied on. |
| **Abstract** | Only an abstract, catalogue page or search extract was read. |
| **Secondary** | Known only through another source that cites it. |
| **Code** | Established by reading source code at a recorded commit. The tool was not run. |
| **Preliminary** | Observed in an exploratory check by this project. Not a verified finding. |
| **Hypothesis** | Plausible, not established. |

None of these labels means "verified finding" (VF). The project still has no VF entries: those need a documented and reproduced experiment.

## 2. Method and limits

Web and repository searches covered cross-tool validation, report comparison, corroboration, reconciliation, tool accuracy, independent validation, testing methodology, NIST CFTT, SQLite recovery and WhatsApp forensics. References in the closest papers were then followed.

This was a scoping review, not a systematic one. Searches were in English, several publishers blocked access (section 8), and commercial products were assessed only from public material. A search that finds nothing does not prove that nothing exists.

## 3. Closest prior work

| ID | Source | What it establishes | What it leaves open | Basis |
|---|---|---|---|---|
| LIT-001 | Levine & Liberatore, *DEX: Digital evidence provenance supporting reproducibility and comparison*, Digital Investigation 6 (2009) S48–S56. [DOI](https://doi.org/10.1016/j.diin.2009.06.011) · [NIJ record](https://nij.ojp.gov/library/publications/dex-digital-evidence-provenance-supporting-reproducibility-and-comparison) | A tool-independent provenance format that allows two examinations of the same raw evidence to be compared. | Predates modern mobile messaging. The [code repository](https://github.com/umass-forensics/DEX-forensics) was last pushed in 2014. | Abstract |
| LIT-002 | Hargreaves, Nelson & Casey, *An abstract model for digital forensic analysis tools*, FSI: Digital Investigation 48 (2024) 301679. [DOI](https://doi.org/10.1016/j.fsidi.2023.301679) · [NIST copy](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=956646) | Dual-tool verification is weak where tools share knowledge or libraries. Comparing outputs and isolating the reason for a difference is hard. Standardized intermediate output would make structured comparison possible. | Presents a model, not a comparison tool. | Read |
| LIT-003 | Külper, Lambertz & Rybalka, *Do you dare to try Test-Driven Forensics?* (ADARE), arXiv [2605.28476](https://arxiv.org/abs/2605.28476), 27 May 2026; DFRWS USA 2026 | Automated, repeatable tool testing on virtual machines, with a 25-version Autopsy regression and a three-parser LNK case study. | Desktop focus. Output harmonization is still manual. **Names automated cross-tool normalization and semantic diffing as future work.** | Read |
| LIT-004 | Wickramasekara et al., *AutoDFBench 1.0*, arXiv [2512.16965](https://arxiv.org/abs/2512.16965), 18 Dec 2025; later FSI: Digital Investigation 56, 302055 | Automated benchmarking over five CFTT areas, including SQLite recovery: 63 test cases and 10,968 scenarios, scored by precision, recall and F1. | Scores tools against known data. Does not reconcile case reports or cover WhatsApp. | Read |
| LIT-005 | Bulla, *Failure Transparency in Android Forensic Parsing Under Schema and Representation Drift*, Research Square preprint, 7 Sep 2026. [DOI](https://doi.org/10.21203/rs.3.rs-10927741/v1) | Synthetic WhatsApp databases run through ALEAPP. Three drift conditions gave incomplete output and one gave wrong timestamps. The tool showed the examiner no diagnostic in any of the four. | **Not peer reviewed.** One tool, two artifacts, one run per condition. WAL and deleted records excluded. Suggests testing several parsers on the same evidence. | Read |
| LIT-006 | Claij-Swart, Oudsen, Timbermont, Hargreaves & Voigt, *Automatically generating digital forensic reference data triggered by mobile application updates*, FSI: Digital Investigation 54 (2025) 301985. [DOI](https://doi.org/10.1016/j.fsidi.2025.301985) · [FOSDEM 2026 slides](https://archive.fosdem.org/2026/events/attachments/ZKZ3NW-autogenerating-mobile-app-reference-data-puma/slides/267270/2026-02-0_ikarvqa.pdf) | Puma drives real phone apps and logs the actions as ground truth. NFI uses it for update-triggered validation and reports less than 24 hours from update to bug report. | Validates one organization's tool chain. Does not reconcile different tools' reports. | Paper: Abstract. Slides: Read |

**Reading of this group.** The problem is recognised and parts of the solution exist. The idea of comparing examinations in a tool-neutral form dates from 2009, and a current research group has announced plans close to this project's core. Corrobora Verify should not be described as "first" or "only".

## 4. Testing programmes and guidance

| ID | Source | Relevance | Basis |
|---|---|---|---|
| LIT-007 | [NIST CFTT programme](https://www.nist.gov/itl/ssd/software-quality-group/computer-forensics-tool-testing-program-cftt), page updated 1 May 2026 | Specifications, test assertions and test reports for individual tools, including mobile and SQLite areas. | Read |
| LIT-008 | [Mobile Device Forensic Tool Test Specification v3.3](https://www.nist.gov/document/mobile-device-forensic-tool-test-specification-v33), January 2025 | Active SQLite data is in scope, and deleted data has a separate specification. Includes a social media application data assertion (MDT-CA-08). | Read |
| LIT-009 | [SQLite Data Recovery Specification v1.0](https://www.nist.gov/document/cftt-document-sqlite-data-recovery-specification-test-assertions-and-test-cases-april-2021), April 2021 | Requires that files are not modified (SFT-CR-01) and that the source of recovered elements is reported (SFT-CR-05). Covers WAL sequencing (SFT-RO-04). Directly reusable as test requirements. | Read |
| LIT-010 | SWGDE 18-Q-001, *Minimum Requirements for Testing Tools*: [v1.0, 20 Nov 2018](https://www.aafs.org/sites/default/files/media/documents/DigitalEvidence%20SWGDE%2018-Q-001-1.0%20.pdf) | Baseline for tool testing. LIT-005 cites a newer v2.1 (2024), which was **not** obtained. | v1.0: Read; v2.1: Secondary |
| LIT-011 | SWGDE 12-Q-001, *Error Mitigation Analysis* v2.0, [20 Nov 2018](https://www.swgde.org/wp-content/uploads/2023/11/2018-11-20-SWGDE-Establishing-Confidence-in-DME.pdf); related to ASTM E3016-18 | Frames confidence as error mitigation, which fits the project's no-numeric-score position. ASTM text not obtained. | Abstract |
| LIT-012 | UK Forensic Science Regulator, *Method validation in digital forensics*, [FSR-G-218 Issue 2, updated 22 July 2024](https://gov.uk/government/publications/method-validation-in-digital-forensics/method-validation-in-digital-forensics-accessible) | Validation applies to the whole method, not only the tool. Software updates call for risk assessment and possibly re-validation. | First half: Read; rest: summary only |
| LIT-013 | Mahalik et al., [*Six Steps to Successful Mobile Validation*](https://www.sans.org/blog/six-steps-to-successful-mobile-validation-paper), SANS, 2021 | Practitioner guidance: use more than one tool, compare results, record versions, understand deduplication and timestamps. | Read (summary pages) |

CFTT tests a tool against known data. It does not explain why two reports in a live case differ. The project complements CFTT and must not be presented as a replacement or as CFTT-endorsed.

## 5. Accuracy, error and comparison studies

| ID | Source | Relevance | Basis |
|---|---|---|---|
| LIT-014 | Horsman, *Tool testing and reliability issues in the field of digital forensics*, Digital Investigation 28 (2019) 163–175. [DOI](https://doi.org/10.1016/j.diin.2019.01.009) | Describes the difficulty and limited uptake of tool testing. | Abstract |
| LIT-015 | Gandhi & Rogers, [AAFS 2021 abstract C25](https://www.aafs.org/sites/default/files/media/documents/AAFS-2021-C25.pdf) | Compares XRY, UFED and AXIOM on iOS 13 Notes. The abstract gives no results. | Read (abstract only exists) |
| LIT-016 | Craiger et al., [NIJ report 311530](https://www.ojp.gov/pdffiles1/nij/grants/311530.pdf) | Experimental study of validity and reliability of forensic tools. Not mobile messaging. | Abstract |
| LIT-017 | Umar, Riadi et al., [comparative study of tools for WhatsApp analysis using NIST measurements](https://www.researchgate.net/publication/322250502_A_Comparative_Study_of_Forensic_Tools_for_WhatsApp_Analysis_using_NIST_Measurements) | Shows earlier WhatsApp tool comparisons exist. These score capability rather than explain record differences. | Abstract |

## 6. SQLite and schema drift

| ID | Source | Relevance | Basis |
|---|---|---|---|
| LIT-018 | Azahari, Oliveri & Balzarotti, *Resilience of Forensic Evidence Acquisition Under Database Schema Drift*, FSI: Digital Investigation 56 (2026) 302059. [DOI](https://doi.org/10.1016/j.fsidi.2026.302059) · [author copy](https://s3.eurecom.fr/docs/azahari_dfrws26.pdf) | 320 versions of 20 Android apps. Lists WhatsApp among "high-drift" apps. Old queries may still run and return partial data. Reports that WhatsApp deletion cleared the text but kept the row's metadata. | Read in part |
| LIT-019 | Nemetz, Schmitt & Freiling, *A standardized corpus for SQLite database forensics*, Digital Investigation 24 (2018) S121–S130. [DOI](https://doi.org/10.1016/j.diin.2018.01.015) | 77 databases with ground truth. None of the six tools tested handled every corner case. | Abstract |
| LIT-020 | Lee, Park, Lee & Choi, SQLite deleted-record recovery survey, FSI: Digital Investigation 55 (2025) 302031. [DOI](https://doi.org/10.1016/j.fsidi.2025.302031) | Reports substantial variation and false positives between recovery techniques. | Secondary |
| LIT-021 | bring2lite, DFRWS ([presentation page](https://dfrws.org/presentation/a-structural-concept-and-tool-for-forensic-data-analysis-and-recovery-of-deleted-sqlite-records/)) | Structural recovery of deleted SQLite records. A recovery rate of about 53% appears in a search extract and was not confirmed in the paper. | Abstract |

## 7. WhatsApp research

| ID | Source | Relevance | Basis |
|---|---|---|---|
| LIT-022 | Anglano, *Forensic Analysis of WhatsApp Messenger on Android Smartphones*, Digital Investigation 11(3) (2014) 201–213. [DOI](https://doi.org/10.1016/j.diin.2014.04.003) · [arXiv](https://arxiv.org/abs/1507.07739) | Foundational controlled experiments on WhatsApp 2.11. The schema it documents is obsolete, but the method is still useful. | Read in part |
| LIT-023 | Shin & Seo, Sustainability 14(20) 13281, 15 Oct 2022. [Article](https://mdpi.com/2071-1050/14/20/13281) | iOS backup study. Deleted messages kept a row with empty text and could not be recovered. | Read |

Practitioner sources for WhatsApp structures are listed in the [Android](../whatsapp/android/ARTIFACT_RESEARCH.md) and [iOS](../whatsapp/ios/ARTIFACT_RESEARCH.md) documents.

## 8. Sources not accessed or not fully read

| Source | Reason | Effect |
|---|---|---|
| DEX full paper (LIT-001) | HTTP 403 | Details of its comparison method are unconfirmed. Obtain before designing a provenance format. |
| Puma full paper (LIT-006) | HTTP 403 | Relied on abstract, slides and repository. |
| Horsman 2019, corpus paper, bring2lite paper | HTTP 403 or paywall | Abstract-level claims only. |
| Lee et al. 2025 (LIT-020) | Not obtained | Secondary claim only. |
| Stoykova & Franke 2023, [RVEF](https://doi.org/10.1016/j.fsidi.2023.301554); Horsman 2024, [Sources of error](https://doi.org/10.1016/j.fsidi.2024.301693); Chae et al. 2026, [validation protocol](https://doi.org/10.65879/3070-5789.2026.02.03) | Found late, through LIT-005 | **Should be read before M0 closes.** RVEF and the Chae protocol may overlap with the project's method. |
| Boztas et al. 2025, [Argus](https://doi.org/10.1016/j.fsidi.2025.301938) | Cited by LIT-003, not read | Possible overlap unknown. |
| SWGDE 18-Q-001 v2.1 and 20-F-005 | Not obtained | Use current versions before citing requirements. |
| [DFIR Review](https://dfir.pubpub.org/) | HTTP 403 | Submission scope and status unconfirmed. |

## 9. Conflicts in the literature

| Topic | Position A | Position B | Assessment |
|---|---|---|---|
| WhatsApp Android schema stability | LIT-018 places WhatsApp among high-drift apps. | LIT-006 slides call the schema "very stable", with two changes in three years. | Probably different measures. LIT-018 counts every added table and column, while NFI describes changes that mattered to its parser. Not tested. LIT-018 also obtained databases for only a minority of WhatsApp versions (its table gives 5/16) because of forced updates. |
| When migration happens | Tools commonly associate schema with app version. | LIT-006 slides report staged rollout, with migration tied to the account rather than the version. | Supports identifying the schema by inspecting the database, not by app version alone. |
| Dual-tool agreement | LIT-013 recommends comparing tools. | LIT-002 warns that shared knowledge makes agreement weak evidence. | Compatible. Compare tools, but record whether they are independent. |
| Fate of deleted WhatsApp messages | Sources differ on whether content can be recovered. | | See the platform documents. Treat as dependent on version, platform and acquisition. |

## 10. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Initial scoping review. |
