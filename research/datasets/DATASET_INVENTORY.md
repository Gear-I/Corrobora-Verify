# Dataset Inventory

| Field | Value |
|---|---|
| Document version | 0.2.0 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [RESEARCH_METHODOLOGY.md](../../docs/RESEARCH_METHODOLOGY.md) · [LICENSING_ANALYSIS.md](../feasibility/LICENSING_ANALYSIS.md) · [RISK_REGISTER.md](../feasibility/RISK_REGISTER.md) |

**One dataset was downloaded: DS-002** (section 5). All other hashes and row counts are those published by others. This document addresses RQ-002.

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
| [The Binary Hick](https://thebinaryhick.blog/public_images/) | None on the index page. The release posts for [Android 11](https://thebinaryhick.blog/2020/10/07/new-android-image-available-this-one-goes-to-11/), [12](https://thebinaryhick.blog/2021/12/17/android-12-image-now-available/) and [14](https://thebinaryhick.blog/2024/09/14/triple-trouble-ios-16-android-14-and-ios-17-images-now-available/) say the images are freely available for training, education, testing or research | No formal licence, and nothing said about republishing. Link, do not copy. |
| Cellebrite CTF images (Google Drive links in The Evidence Locker) | None specific to the images found | Ask Cellebrite. |
| [The Evidence Locker](https://theevidencelocker.github.io/) | None shown | An index only; check each original source. |
| [NIST CFReDS](https://cfreds.nist.gov/) | Not read; page did not render for automated access | Check in a browser. |

Public images may contain details of people other than the creator, such as group participants. Keep them outside the repository, do not publish extracted content, and quote only structure and counts.

## 5. Selected image: DS-002

**`pixel7a_a14`, Josh Hickman's Android 14 image.** Downloaded on 2026-12-16 with maintainer approval. Results are in the [DS-002 schema inventory](DS-002_INVENTORY.md).

| Item | Value |
|---|---|
| File | `Android_14_Public_Image.tar.gz` |
| Source | `https://digitalcorpora.s3.amazonaws.com/corpora/mobile/android_14/Android_14_Public_Image.tar.gz`, linked from the [author's release post](https://thebinaryhick.blog/2024/09/14/triple-trouble-ios-16-android-14-and-ios-17-images-now-available/) |
| Size | 18,411,199,735 bytes (17.1 GiB), from the server on 2026-12-16. The author says 30–35 GB uncompressed. |
| Published SHA-256 | `4E1698460550E20F3B334AE9DF96EE1CD78314BDC0FE5DE5183FD5D7E1C8967E` |
| Published MD5 | `2F9578715A315C0897E51EF9C1007F2D` (same as in section 2) |
| Contents | Google Pixel 7a, Android 14, security patch of January 2024. Full file system extraction dated 2024-07-28, made with Cellebrite Inseyets UFED 10.2.0.359. |
| WhatsApp | 2.24.1.78, installed 2024-01-27; updated to 2.24.14.81 on 2024-07-26 |
| Terms | The author states the images are freely available for "training, education, testing, or research" |
| Condition | The author asks users not to download cloud data from any app in the image. All work on it stays offline. |

Hashes, device and WhatsApp details come from the release post and the [image notes](https://thebinaryhick.blog/wp-content/uploads/2024/09/Android14-ImageCreation.pdf) (PDF, SHA-256 `49dc2cb39f8900da9b7167455183a01cbf07e3db8b211798fd1922ab01a2283a`). The notes also give hashes for the extraction inside the archive, so the inner file can be checked too. All of them match; see the [inventory](DS-002_INVENTORY.md).

**Why this one:**

- It is the only Android candidate reviewed here with a stated permission for research, a published SHA-256 and a log of WhatsApp activity on a recent version. The author's Android 11 and 12 images carry the same permission but use the legacy schema.
- The notes state the device model, which ALEAPP's list says it could not source. The row counts found match ALEAPP's, so the link between its key and this file is now well supported.
- The Cellebrite images (`sharon_a14` and others) hold more messages, but no terms specific to them were found. Cellebrite's general [website terms](https://cellebrite.com/en/terms-of-use/) allow non-commercial use only and restrict copying; whether they cover the images is unknown. Ask Cellebrite before using them.

**Limits of the activity log:**

- It has about 35 timed WhatsApp entries on two days, 2024-01-30 and 2024-07-26: text, pictures, a reaction, a reply, audio and video calls, one deleted message, and locations.
- Times are to the minute, in UTC-5 and later UTC-4. Some entries give a different time for the message itself.
- It records no group activity, while ALEAPP reports 156 group rows for the image it calls `pixel7a_a14`. The [inventory](DS-002_INVENTORY.md) shows the log is incomplete: these are 36 received texts and 120 system entries.
- No edits, polls or disappearing messages are logged, so those cannot be tested here.
- It is therefore **partial ground truth**. A row missing from the log is not an error in a tool.

**Handling:** the archive is stored outside every repository, read-only, and was hashed before anything opened it. Only WhatsApp's `databases` folder was copied to a reference copy, and SQLite opened only analysis copies (DEC-A-008). Commit only structure and counts, with no message text, names, numbers or account details. The archive and its unpacked contents need about 50 GB.

## 6. Other datasets

| Dataset | Content | Concern |
|---|---|---|
| [SQLite Forensic Corpus](https://digitalcorpora.org/?p=1456) | 77 databases with SQL and XML ground truth | Not WhatsApp. **Good first test of the SQLite layer.** Described as public domain. |
| NIST CFTT SQLite test material | Built for the [2021 specification](https://www.nist.gov/document/cftt-document-sqlite-data-recovery-specification-test-assertions-and-test-cases-april-2021) | Confirm what can be downloaded. |
| [Thesis_Synthetic_Corpus_2026](https://github.com/GerhardNat/Thesis_Synthetic_Corpus_2026) | 258 marked items with a ground-truth manifest | No licence. Ask before use. |
| [android-instant-messaging-apps-forensic](https://github.com/cle15102005/android-instant-messaging-apps-forensic) | WhatsApp 2.26.44.71 on an Android 11 emulator | No licence. |
| [resilience-dataset](https://github.com/eurecom-s3/resilience-dataset) | Named as the dataset for LIT-018 | **Contains only a README** at commit `6f90dda`. Ask the authors for the WhatsApp schemas. |
| [mobile-forensics-sql](https://huggingface.co/datasets/pawlaszc/mobile-forensics-sql) | Forensic SQL queries | Not evidence data; licence to check. |

## 7. Generating data

| Method | Advantage | Problem |
|---|---|---|
| Python script building a WhatsApp-like database | Exact ground truth, no account, safe to publish | Only reproduces what the project already knows about the schema. |
| Manual actions on owned test devices | Real app behaviour | Slow. Needs phone numbers and a careful action log. |
| [Puma](https://github.com/NetherlandsForensicInstitute/puma) | Repeatable; writes a ground-truth action log | WhatsApp terms restrict automated use; legal review needed. Accounts must be created by hand. |

An action log records what was **done**, not what the app **stored**. A failed send or a late delivery can make them differ, so the log needs confirming against the device screen.

## 8. Recommended path

1. **Class A** fabricated databases for all automated tests. Available immediately.
2. **SQLite Forensic Corpus** for the general SQLite layer.
3. **Class C**, one Android image, for schema inventory and a manual pilot comparison. Chosen: [DS-002](#5-selected-image-ds-002), whose terms are stated and which is small enough to reconcile by hand. `sharon_a14` is the richest, if Cellebrite confirms its terms.
4. **Class B** only after legal review, with consenting participants and dedicated devices.

This meets the M0 criterion "at least one viable path documented" for schema research and tool comparison. **It does not yet provide realistic data with message-level ground truth.** That needs class B.

## 9. Gaps and contribution opportunities

- No public WhatsApp dataset with message-level ground truth and preserved WAL files was found.
- No public set of the same conversation acquired from both phones was found.
- A small, openly licensed dataset of this kind would be useful to the whole community, whatever happens to the rest of the project.

## 10. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Initial inventory. |
| 2026-12-16 | v0.2.0: terms checked; DS-002 chosen, downloaded and verified. |
