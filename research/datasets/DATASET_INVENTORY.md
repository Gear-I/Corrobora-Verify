# Dataset Inventory

| Field | Value |
|---|---|
| Document version | 0.1.0 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [RESEARCH_METHODOLOGY.md](../../docs/RESEARCH_METHODOLOGY.md) · [LICENSING_ANALYSIS.md](../feasibility/LICENSING_ANALYSIS.md) · [RISK_REGISTER.md](../feasibility/RISK_REGISTER.md) |

**No dataset was downloaded.** Hashes and row counts are those published by others. This document addresses RQ-002.

## 1. Dataset classes

| Class | Ground truth | Use | Can enter the repository? |
|---|---|---|---|
| A. Fabricated SQLite databases | Exact, by construction | Unit and regression tests | Yes |
| B. Scripted real-app activity | Action log | Realistic validation | Generated content only, after legal review |
| C. Public device images | Partial or none | Schema research, tool comparison | No; reference by URL and hash |
| D. Real case data | None | Examiner's own use | **Never** |

## 2. Public Android images with WhatsApp data

Row counts come from ALEAPP's [corpus list](https://github.com/abrignoni/ALEAPP/blob/45e75fe13b6df89bfb60dcdb337f918ac5769bfa/admin/docs/public_corpus_images.md) and module notes. They are **one tool's output, not ground truth**.

| Image | Published MD5 | WhatsApp rows reported |
|---|---|---|
| pixel3_a11 (`android_11.zip`) | `9553729D10BC6CAE84916A506CB74D98` | 10, legacy schema |
| pixel3_a12 (`android_12.zip`) | `B9CB5E213B765D5D649A9634E119B3AA` | 23, legacy schema |
| russell_pixel6a_a13 | `DC5C077DBD2C2DF6C644473447DE092B` | 71 one-to-one |
| sharon_a13 | `C94AB827D5AF5ED22A394FD45D676DE3` | 435 one-to-one, 2,383 group |
| russell_a14 | `E182FC05A9B83FCACC9582DB92CEF6C8` | 491 one-to-one, 76 group |
| sharon_a14 | `514BF12C5862B20937F9F808932B1368` | 788 one-to-one, 4,730 group; LID chats |
| pixel7a_a14 | `2F9578715A315C0897E51EF9C1007F2D` | 73 one-to-one, 156 group |
| anne_a15 | `D2E42194B1B16E35FBB0F84EEF924FB5` | 31 one-to-one, 7 group |
| kevin_pocox7_a15 | `3DBE94D72CB6C76F03E0995F1F20E55E` | 154 one-to-one, 0 group |

## 3. Public iOS images with WhatsApp data

Source: the equivalent [iLEAPP list](https://github.com/abrignoni/iLEAPP/blob/8593eb73e216ff697879341064bf10b8d9b25bab/admin/docs/testing/public_corpus_images.md), with the same caution.

| Image | Published MD5 | WhatsApp rows reported |
|---|---|---|
| hickman_ios13 | `6641CE1395D392661921CB0CA321E4B7` | 12 |
| hickman_ios14 | `7E7CB4D7E6204089758BF41D5D2C5EFC` | 17 |
| hickman_ios15 | `B1EC40D5CD835621326B821D6FA12FF5` | 32 |
| abe_ios16 | `E6AACE42D05F400889BC9B9BE31CEB46` | 63 |
| felix23_ios16 | `996A913B1301AB011CA7DD8CA93A9400` | 10 |
| iphone11_ios17 | `E115F051D15178FA1334489E24C9F0FD` | 60 |
| otto_ios17 | `54E581D2209A62EB431B06CEFD786B1A` | 1,803 |
| felix_ios17 | `986FB9022E9AF1BF143126BE4E65AAAF` | 4 |
| dexter_ios18 | `4D455F968C61EC43960AB6B66B55AC4A` | 77 |

The LEAPP lists say the link between a name and a download is not equally strong for every image. Some published hashes cover the outer archive rather than the extraction inside it, and some links are inferred (for example pixel7a_a14). Check the list's own notes before relying on an identification.

MD5 is recorded only because that is what is published. On receipt, check the MD5 and then record SHA-256 (DEC-A-004).

## 4. Where they are hosted

| Source | Terms found | Open issue |
|---|---|---|
| [Digital Corpora, cell phones](https://digitalcorpora.org/corpora/cell-phones/) | [Terms](https://digitalcorpora.org/about-digitalcorpora/terms-of-use/): original content CC0, excluding material that claims copyright | Check each image's own notice. |
| [The Binary Hick](https://thebinaryhick.blog/public_images/) | None stated | Ask the author. |
| [The Evidence Locker](https://theevidencelocker.github.io/) | None shown | An index only; check each original source. |
| [NIST CFReDS](https://cfreds.nist.gov/) | Not read; page did not render for automated access | Check in a browser. |

Public images may contain details of people other than the creator, such as group participants. Keep them outside the repository, do not publish extracted content, and quote only structure and counts.

## 5. Other datasets

| Dataset | Content | Concern |
|---|---|---|
| [SQLite Forensic Corpus](https://digitalcorpora.org/?p=1456) | 77 databases with SQL and XML ground truth | Not WhatsApp. **Good first test of the SQLite layer.** Described as public domain. |
| NIST CFTT SQLite test material | Built for the [2021 specification](https://www.nist.gov/document/cftt-document-sqlite-data-recovery-specification-test-assertions-and-test-cases-april-2021) | Confirm what can be downloaded. |
| [Thesis_Synthetic_Corpus_2026](https://github.com/GerhardNat/Thesis_Synthetic_Corpus_2026) | 258 marked items with a ground-truth manifest | No licence. Ask before use. |
| [android-instant-messaging-apps-forensic](https://github.com/cle15102005/android-instant-messaging-apps-forensic) | WhatsApp 2.26.44.71 on an Android 11 emulator | No licence. |
| [resilience-dataset](https://github.com/eurecom-s3/resilience-dataset) | Named as the dataset for LIT-018 | **Contains only a README** at commit `6f90dda`. Ask the authors for the WhatsApp schemas. |
| [mobile-forensics-sql](https://huggingface.co/datasets/pawlaszc/mobile-forensics-sql) | Forensic SQL queries | Not evidence data; licence to check. |

## 6. Generating data

| Method | Advantage | Problem |
|---|---|---|
| Python script building a WhatsApp-like database | Exact ground truth, no account, safe to publish | Only reproduces what the project already knows about the schema. |
| Manual actions on owned test devices | Real app behaviour | Slow. Needs phone numbers and a careful action log. |
| [Puma](https://github.com/NetherlandsForensicInstitute/puma) | Repeatable; writes a ground-truth action log | WhatsApp terms restrict automated use; legal review needed. Accounts must be created by hand. |

An action log records what was **done**, not what the app **stored**. A failed send or a late delivery can make them differ, so the log needs confirming against the device screen.

## 7. Recommended path

1. **Class A** fabricated databases for all automated tests. Available immediately.
2. **SQLite Forensic Corpus** for the general SQLite layer.
3. **Class C**, one Android image, for schema inventory and a manual pilot comparison. Suggested: `sharon_a14`, the richest, after its terms are confirmed; a smaller image such as `russell_a14` is easier to reconcile by hand.
4. **Class B** only after legal review, with consenting participants and dedicated devices.

This meets the M0 criterion "at least one viable path documented" for schema research and tool comparison. **It does not yet provide realistic data with message-level ground truth.** That needs class B.

## 8. Gaps and contribution opportunities

- No public WhatsApp dataset with message-level ground truth and preserved WAL files was found.
- No public set of the same conversation acquired from both phones was found.
- A small, openly licensed dataset of this kind would be useful to the whole community, whatever happens to the rest of the project.

## 9. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Initial inventory. |
