# WhatsApp Android Artifact Research

| Field | Value |
|---|---|
| Document version | 0.2.0 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [iOS research](../ios/ARTIFACT_RESEARCH.md) · [DATASET_INVENTORY.md](../../datasets/DATASET_INVENTORY.md) · [RESEARCH_LOG.md](../../RESEARCH_LOG.md) |

**This project has examined the WhatsApp databases of one image, DS-002.** See the [schema inventory](../../datasets/DS-002_INVENTORY.md). Every structure below was reported by someone else and stays a hypothesis here until independently reproduced. Names must not be copied into a plugin from this document. Evidence labels are defined in the [literature review](../../literature/LITERATURE_REVIEW.md#1-evidence-labels).

## 1. Sources

| Ref | Source | Date | Versions covered |
|---|---|---|---|
| A1 | [ALEAPP `WhatsApp.py`](https://github.com/abrignoni/ALEAPP/blob/9d42df14f47c9dd8fe4c13998383f3e0859d1815/scripts/artifacts/WhatsApp.py) (Code) | 2026-12-08 | Version codes 204815003 to 262907320, Android 11–17 |
| A2 | [Belkasoft, Android WhatsApp analysis](https://belkasoft.com/android-whatsapp-forensics-analysis) | Undated | Modern schema |
| A3 | [Belkasoft, deleted messages](https://belkasoft.com/exploring-deleted-whatsapp-messages) | Undated | One test chat |
| A4 | [Group-IB, WhatsApp artifacts](https://www.group-ib.com/blog/whatsapp-forensic-artifacts/) | 2019-11-07 | Legacy schema |
| A5 | [gchem1se, reversing WhatsApp SQLite](https://gchem1se.github.io/reversing-whatsapp-sqlite-2024/) | 2024 | 2.23 to 2.24.19.86 |
| A6 | [Anglano 2014](https://arxiv.org/abs/1507.07739) | 2014 | 2.11 |
| A7 | [Azahari et al. 2026](https://s3.eurecom.fr/docs/azahari_dfrws26.pdf) | 2026 | 2021–2025, partial WhatsApp coverage |
| A8 | [WhatsApp-Chat-Exporter](https://github.com/KnugiHK/WhatsApp-Chat-Exporter) (Code) | 2026-12-16 | Not stated |

## 2. Reported files

| File | Reported content | Source |
|---|---|---|
| `msgstore.db` | Messages, chats, calls | A1, A2, A4, A6 |
| `wa.db` | Contacts | A4, A6 |
| `companion_devices.db` | Linked devices | A2 |
| `Media/` | Attachments | A4 |
| `-wal`, `-shm` beside each database | Recent changes not yet checkpointed | A3 |

## 3. Two reported schema generations

| Concept | Legacy | Modern |
|---|---|---|
| Message table | `messages` | `message` |
| Chat reference | `key_remote_jid` (text) | `chat_row_id` → `chat` → `jid` |
| Direction | `key_from_me` | `from_me` |
| Text | `data` | `text_data` |
| Sender in group | `remote_resource` | `sender_jid_row_id` → `jid` |
| Attachment | `media_*` columns | `message_media` |
| Observed in A1 | Version codes 204815003 and 212020004 | 231278007 and later |

A1's test images do not pin down when the change happened, because none falls between those versions. LIT-006 reports staged migration tied to the account, and says new tables can appear but stay empty. **A plugin must therefore detect the schema from the database content, not from the app version, and must handle a database holding both tables.**

Other tables reported in A1: `jid_map`, `message_location`, `message_quoted`, `message_add_on`, `message_add_on_reaction`, `message_system`, `message_call_log`, `call_log`, `newsletter`, `newsletter_message`. A1 also notes that the view `chat_view` lacks `jid_row_id` on 7 of 12 images, so views should not be relied on.

## 4. Identifiers

| Identifier | Reported role | Concern |
|---|---|---|
| `key_id` | "Unique message identifier" (A4) | Global uniqueness and stability across devices are unconfirmed. |
| Message row id | Local primary key | Local to one database; may change after migration or restore. |
| `jid` row and text | Chat or participant | Must be resolved by join. |
| LID (`…@lid`) | Newer identifier not based on a phone number | See below. |

On one public image, A1 reports 48 chats keyed by LID that each also had a chat keyed by phone number. One person may therefore appear as two conversations, and tools that merge them will count differently from tools that do not. The project should model "same person" as a recorded mapping with a source, not as a rewrite of the original value.

**Candidate match key (hypothesis):** chat identifier + `key_id` + direction. To be tested for uniqueness (RQ-006).

## 5. Timestamps

| Report | Source |
|---|---|
| Unix epoch, milliseconds | A1, A4, A6 |
| Separate sent and received values (`timestamp`, `received_timestamp`) | A1, A4 |
| Special values exist: `received_timestamp` of -1, `timestamp` of 0 | A4, A1 |

Autopsy's native module uses received time for incoming messages and sent time for outgoing ones, while ALEAPP outputs both. A report comparison must first establish **which** timestamp a column holds. This supports AUD-003 in the [knowledge audit](../../../docs/KNOWLEDGE_AUDIT.md): time should not decide whether two records are the same message.

## 6. Message types and attachments

A2 reports these `message_type` codes: 0 text, 1 image, 2 audio, 3 video, 4 contact, 5 location, 7 system, 9 document, 15 deleted, 16 live location. ALEAPP also treats 90 as a call. The list is not official and may change by version, so unknown codes must be reported as unknown.

`message_media` is reported to hold path, size and a file hash. If the hash can be recomputed from the media file, it gives a strong independent check. Its algorithm and encoding are untested.

## 7. WAL and SHM

A3's test recovered most deleted Android messages from a WAL that had not been checkpointed. A tool that ignores the WAL can therefore miss new messages **and** show deleted ones as current. The project's own exploratory check on a fabricated database showed the same mechanism; see [TECHNICAL_FEASIBILITY.md](../../feasibility/TECHNICAL_FEASIBILITY.md#3-safe-sqlite-access).

How the files were acquired also matters. If the app or an examiner's tool opened and closed the database before acquisition, the WAL may already be gone.

## 8. Deleted and reconstructed records

| Report | Source |
|---|---|
| "Deleted" type code 15 exists | A2 |
| Deletion clears the text but keeps time, sender and receiver | A7 |
| Deleted content recoverable from the WAL | A3 |

These probably describe different actions: "delete for everyone", "delete for me", chat clearing and disappearing messages. The sources do not always say which. Each needs its own scripted test. "Deleted" in a tool report should be treated as that tool's claim until the underlying state is seen.

## 9. Schema evolution

A7 reports tables and columns added in every WhatsApp interval it compared, and one dropped column (`optimised_delivery_info.msg_timestamp`). Its WhatsApp coverage is thin because forced updates blocked older versions. Forced updates also mean historical versions may be available only in existing public images.

## 10. Documented causes of tool differences

| Cause | Basis | Likely effect |
|---|---|---|
| Inner join to contacts drops messages from unknown senders | Code: former ALEAPP query and current Autopsy native module | Missing messages |
| Tool reads only the legacy table | Code: Autopsy native | No messages on modern databases (hypothesis) |
| WAL ignored | Code: WAInsight open mode | Missing new records, deleted ones shown as live (hypothesis) |
| System and call rows counted as messages | Code: ALEAPP | Higher counts |
| Milliseconds dropped | Code: ALEAPP, Autopsy | Small time differences |
| Different timestamp chosen | Code: Autopsy and ALEAPP | Time differences of any size |
| LID and phone-number chats merged or not | Code: ALEAPP notes | Different conversation counts |

None has been reproduced by this project. Each is a candidate regression case.

## 11. Conflicts

| Topic | Conflict | Handling |
|---|---|---|
| Table name | `message` and `messages` both described as current; A4-style queries still appear in a [July 2026 article](https://andreafortuna.org/2026/07/14/whatsapp-forensics-2026/) | Generation difference. Detect both. |
| Schema stability | A7 and LIT-006 disagree | See [literature review](../../literature/LITERATURE_REVIEW.md#9-conflicts-in-the-literature). |
| Key file format | 64 bytes or 64 hexadecimal digits | Out of scope; input must be decrypted already. |

## 12. Open questions

1. Is `key_id` unique within a chat, and equal on both devices of a conversation?
2. What exactly changes for each deletion type?
3. How do linked devices, edits, disappearing messages and backup restore alter records?
4. Which hash is stored in `message_media`?
5. Can the app version be determined from the database alone?

## 13. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Initial research from published sources and source code. |
| 2026-12-16 | v0.2.0: linked the first databases examined. |
