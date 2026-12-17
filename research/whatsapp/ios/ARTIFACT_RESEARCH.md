# WhatsApp iOS Artifact Research

| Field | Value |
|---|---|
| Document version | 0.2.1 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [Android research](../android/ARTIFACT_RESEARCH.md) · [DATASET_INVENTORY.md](../../datasets/DATASET_INVENTORY.md) · [RESEARCH_LOG.md](../../RESEARCH_LOG.md) |

**This project has not examined an iOS WhatsApp database.** Every structure below was reported by someone else and is a hypothesis here until reproduced. Evidence labels are defined in the [literature review](../../literature/LITERATURE_REVIEW.md#1-evidence-labels).

## 1. Sources

| Ref | Source | Date | Versions covered |
|---|---|---|---|
| I1 | [iLEAPP `whatsApp.py`](https://github.com/abrignoni/iLEAPP/blob/3ccbbba71a20be398d6b47daab4e209cda3442e3/scripts/artifacts/whatsApp.py) (Code) | 2026-12-16 | WhatsApp 2.20.31 to 26.39.75, iOS 12.4–26.5.2 |
| I2 | [Shin & Seo](https://mdpi.com/2071-1050/14/20/13281) | 2022-10-15 | iOS backups |
| I3 | [Belkasoft, deleted messages](https://belkasoft.com/exploring-deleted-whatsapp-messages) | Undated | One test chat |
| I4 | [Group-IB](https://www.group-ib.com/blog/whatsapp-forensic-artifacts/) | 2019-11-07 | Not stated per table |
| I5 | [WhatsApp-Chat-Exporter](https://github.com/KnugiHK/WhatsApp-Chat-Exporter) (Code) | 2026-12-16 | Not stated |

iLEAPP's comments are unusually careful: they state how many images each observation holds on and which meanings are unsourced. They are the best starting point found, but remain one project's reading.

## 2. Reported files

| File | Reported content |
|---|---|
| `ChatStorage.sqlite` (shared app-group container) | Messages, chats, media records |
| `ContactsV2.sqlite` | Contacts |
| `CallHistory.sqlite` | Calls |
| `LID.sqlite` | Phone number to LID pairs |

`LID.sqlite` is not present in every image (I1). An examiner who supplies only `ChatStorage.sqlite` therefore loses the mapping, and the tool should say so.

## 3. Reported tables

| Table | Reported role | Columns reported |
|---|---|---|
| `ZWAMESSAGE` | Messages | `Z_PK`, `ZMESSAGEDATE`, `ZISFROMME`, `ZFROMJID`, `ZTEXT`, `ZSTANZAID`, `ZMESSAGETYPE`, `ZGROUPEVENTTYPE`, `ZCHATSESSION`, `ZGROUPMEMBER` |
| `ZWACHATSESSION` | Chats | `ZPARTNERNAME` |
| `ZWAMEDIAITEM` | Attachments | `ZMESSAGE`, `ZMEDIALOCALPATH`, `ZMETADATA` |
| `ZWAGROUPMEMBER` | Group participants | |
| `ZWAMESSAGEINFO` | Receipts | `ZRECEIPTINFO` |
| `ZWAPROFILEPUSHNAME` | Display names | `ZPUSHNAME` |

I1 states that the join meanings were not read from the app's Core Data model. Joins that run without error can still be wrong.

## 4. Identifiers

| Identifier | Reported role | Concern |
|---|---|---|
| `ZSTANZAID` | Message identifier. I4 spells it `ZSTANZID`. | Whether it equals Android `key_id` for the same message is untested. If so, both phones in a conversation could corroborate each other. |
| `Z_PK` | Local row id | Local only. Gaps suggest removed rows but do not prove message deletion. |
| `ZFROMJID` | Sender | In group chats, I1 reports this is the group, not the person. |
| `ZGROUPMEMBER` | Group sender | Null on many images (I1). |

**Attribution risk:** a tool that shows `ZFROMJID` as the sender of a group message names the group. The project must distinguish "chat" from "author" and must never fill a missing author by inference.

## 5. Timestamps

`ZMESSAGEDATE` is converted from the Apple epoch, 2001-01-01 UTC (I1). Reading such a value as Unix time gives a date 31 years too early, which makes the error easy to detect. Precision and special values are untested (RQ-004).

## 6. Message types and attachments

I1 notes that its message-type mapping is not sourced. Unknown types should be reported with their raw code. `ZMEDIALOCALPATH` links to a file that may be absent from the acquisition. **A missing file is not proof that it never existed.**

## 7. WAL and SHM

iLEAPP's open logic reads WAL content when the file is present (Code). Backups, full file-system extractions and logical extractions may differ in whether they contain the sidecar files. That has not been tested and belongs in the dataset plan.

## 8. Deleted records

| Report | Source |
|---|---|
| Partial deletion kept the row with empty text; content not recoverable from the backup | I2 |
| Deleted messages not recovered from iOS; gaps in `Z_PK` seen | I3 |
| Deleted records remained in free space (2016 claim by Zdziarski) | Secondary; original not read |

The conflict may come from version, vacuuming, deletion type or acquisition method. Until tested, the project should say "not found in the supplied files", never "never existed".

## 9. Schema evolution

I1 found `ZCALLIDSTRING` on only 14 of the 20 images it checked. Column presence must be tested at run time. LIT-018's drift study covers Android only, and no equivalent iOS WhatsApp study was found.

## 10. Documented causes of tool differences

| Cause | Basis | Likely effect |
|---|---|---|
| Group identifier shown as sender | Code comments in I1 | Wrong attribution |
| Group member null | Code comments in I1 | Missing sender |
| `LID.sqlite` not supplied or not read | Code comments in I1 | Unresolved identities |
| Group event rows included or not | Hypothesis | Different counts |
| Epoch or time zone handling | Hypothesis | Shifted times |

## 11. Android or iOS first?

| Factor | Android | iOS |
|---|---|---|
| Public images with WhatsApp rows | Yes, up to thousands of rows | Yes, up to about 1,800 rows |
| Tools that keep message ids | WAInsight, WhatsApp-Chat-Exporter | WhatsApp-Chat-Exporter; ForensicWace not checked |
| Schema generations | Two known, with staged migration | Apparently one table family |
| Scripted generation with Puma | Emulator or device | Real devices only, from macOS |
| Documented tool differences | More | Fewer |

**Decided: Android first** (DEC-A-013, 2026-12-16). It has more tools to compare, more documented differences and cheaper data generation. The simpler iOS schema was the main argument for the alternative.

## 12. Open questions

1. Does `ZSTANZAID` equal Android `key_id` for the same message?
2. Which acquisitions include `-wal` files and `LID.sqlite`?
3. What does each deletion type leave behind?
4. What do the message and group event codes mean?

## 13. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Initial research from published sources and source code. |
| 2026-12-16 | v0.2.0: platform decision recorded. |
| 2026-12-16 | v0.2.1: clarified that no iOS database has been examined. |
