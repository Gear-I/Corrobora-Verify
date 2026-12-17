# DS-002 Schema Inventory

| Field | Value |
|---|---|
| Document version | 0.1.0 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [DATASET_INVENTORY.md](DATASET_INVENTORY.md#5-selected-image-ds-002) · [Android research](../whatsapp/android/ARTIFACT_RESEARCH.md) · [EXP-001 protocol](../experiments/EXP-001_PROTOCOL.md) · [RESEARCH_LOG.md](../RESEARCH_LOG.md) |

These are the first WhatsApp databases the project has examined: one public image, one phone, one app version, read once on one computer. These are **preliminary observations, not verified findings**. The document gives structure and counts only. It contains no message text, names, numbers or identifiers.

## 1. Main results

1. The image is authentic to its publisher: all published hashes match.
2. **Seven of the 17 WhatsApp databases have no tables at all unless their WAL is read.** In `msgstore.db` the WAL changed six supporting tables but no row of `message`.
3. ALEAPP's published counts are reproduced: 73 one-to-one and 156 group rows. **165 of the 230 rows in `message` are system entries (type 7)**, so "number of messages" depends on what is counted.
4. One row id is missing from `message`, on the day of the one deletion in the author's log. This is consistent with the deletion. It does not prove it.
5. Chat, key and direction together were unique for all 230 rows.

## 2. Provenance

| Item | Result |
|---|---|
| Archive `Android_14_Public_Image.tar.gz` | Size, MD5 and SHA-256 match the published values |
| `EXTRACTION_FFS.zip` inside it | SHA-256 `a9a2d881a81ab0cbb6ac8caa76457c2eb3ef00eeddec6892956cf21fa0a8464a`, matches the image notes |
| The `.ufd`, `.ufdx` and PDF report | SHA-256 match the image notes. The notes call the PDF `Summary Report.pdf`; the archive has `SummaryReport.pdf`. The unpacking script therefore reported a missing file and failed; the hash is identical. |
| Examined folder | `Dump/data/data/com.whatsapp/databases/`: 44 files, 8,571,504 bytes |
| Reference copy manifest | SHA-256 `67771ee98f0b859d61c6bd77cf32fcf98901dc9b35126a0bcf5aa3beefab5560` |
| Full structural output (`inventory.json`) | SHA-256 `795a0c997e60f9d078f8632ac39688d86f36ed47981e5eea46459387bec3948f` |
| Environment | Windows 11, Python 3.14.6, SQLite 3.50.4 |

All data stays outside the repository. Other WhatsApp folders were not copied, because they can hold keys and account settings.

Scripts, kept beside the data and not in the repository:

| Script | Purpose | SHA-256 |
|---|---|---|
| `unpack_outer.py` | Unpack and check inner hashes | `a646c308817e33ab652de3efd9b83ddde9bc6d1a1fdd05b65f911d1b98656a63` |
| `list_wa.py` | List WhatsApp files | `7241b6189ac69619bef36fb5b7a9e8c9075e72462de7344c01a79e803c27dc30` |
| `reference.py` | Make the reference copy and manifest | `7c4d3a9a79fc00275b5f6e48d818cb1a05b084997da9102b0e2c8bbdd8754dbe` |
| `inventory.py` | Procedure P on every database | `ffee67a0ef988f0306c5083fc028794e11db4a0d4924584526d32059e2df7802` |
| `msgstats.py` | Totals from `msgstore.db` | `bf662fd22750905b287b64a35f234453359f591e05865214c62c0ba2663d9964` |

The checks for the missing id and for repeated messages were short queries run by hand and are not in a script.

## 3. Method

[Procedure P](../experiments/EXP-001_PROTOCOL.md) was run on each database with `trusted_schema=OFF`. "Current" is the view with the WAL. "Main file only" ignores the WAL. Each view used its own disposable copy. The reference copy was hashed before and after and did not change.

The match between each WAL and its database was not established (DEC-A-021). They come from the same folder of one extraction, and the image notes do not say whether the phone was writing to them at the time.

## 4. Databases

Row totals cover all tables, including SQLite's own.

| Database | `user_version` | Tables, current | Rows, current | Tables, main file only | Rows, main file only | Usable WAL frames | Warnings | Schema SHA-256 (start) |
|---|---|---|---|---|---|---|---|---|
| `_jobqueue-WhatsAppJobManager` | 1 | 2 | 1 | 2 | 1 | no WAL | none | `7b2fdb2f7abc5898` |
| `account_switcher.db` | 4 | 2 | 1 | 0 | 0 | 9 of 9 | W2 | `c9cb2808b32ecec4` |
| `axolotl.db` | 20 | 12 | 2,973 | 12 | 2,955 | 58 of 118 | W2, W3 | `5e408c35eb9a5ad7` |
| `chatsettings.db` | 1 | 3 | 3 | 0 | 0 | 15 of 15 | W2 | `27c07e1908f2081b` |
| `com.google.android.datatransport.events` | 5 | 7 | 2 | 7 | 2 | no WAL | none | `fe0385e4cbc504c7` |
| `commerce.db` | 1 | 4 | 1 | 4 | 1 | no WAL | W1 | `da5c10bca71fcf89` |
| `companion_devices.db` | 15 | 3 | 1 | 0 | 0 | 10 of 10 | W2 | `d089d816d576a4aa` |
| `daily_metrics.db` | 6 | 5 | 1 | 4 | 1 | 12 of 104 | W2, W3 | `7180e37c24859c69` |
| `emojidictionary.db` | 1 | 3 | 9,312 | 3 | 9,312 | 121 of 121 | none | `fd7f1c6312a2049c` |
| `location.db` | 2 | 5 | 5 | 0 | 0 | 34 of 34 | W2 | `9cdf5d177b86b1af` |
| `media.db` | 28 | 6 | 1 | 0 | 0 | 84 of 84 | W2 | `4b9edf649a124928` |
| `msgstore.db` | 1 | 208 | 10,637 | 208 | 10,740 | 60 of 117 | W2, W3 | `d9c41c7a4cb783d2` |
| `payments.db` | 4 | 4 | 1 | 0 | 0 | 27 of 27 | W2 | `12e3df65dea6e77f` |
| `stickers.db` | 46 | 13 | 154 | 13 | 154 | no WAL | W1 | `a738a3d7e4aa2fd5` |
| `sync.db` | 49 | 12 | 1 | 0 | 0 | 32 of 32 | W2 | `9bac7971070fa0bb` |
| `ue3.db` | 1 | 3 | 1 | 3 | 1 | no WAL | none | `7d02912df7af78b7` |
| `wa.db` | 95 | 45 | 341 | 45 | 337 | 36 of 107 | W2, W3 | `12d8dff788c1b821` |

`quick_check` returned `ok` for every view.

- **Hidden without the WAL:** `account_switcher.db`, `chatsettings.db`, `companion_devices.db`, `location.db`, `media.db`, `payments.db`, `sync.db`. Each main file is a single 4,096-byte page with an empty schema. Most of their tables are empty, but a tool that ignores the WAL would not know they exist. The affected data on this phone includes live-location settings (`location.db`).
- **W3** appeared on four databases. The WAL holds frames after the last one SQLite can use. Leftovers from earlier use are the likely reason, but this was not tested. W3 may therefore be common on healthy phones, which would weaken it as a warning.
- **W1** appeared on two databases in WAL mode without a WAL file. Opening them with `mode=ro` created sidecar files in the analysis copy. This supports using disposable copies (DEC-A-008).

## 5. `msgstore.db`

208 tables, 154 indexes, 273 triggers and 4 views. Only 44 tables contain rows. It has the modern `message` table and no legacy `messages` table.

Columns of `message`: `_id`, `chat_row_id`, `from_me`, `key_id`, `sender_jid_row_id`, `status`, `broadcast`, `recipient_count`, `participant_hash`, `origination_flags`, `origin`, `timestamp`, `received_timestamp`, `receipt_server_timestamp`, `message_type`, `text_data`, `starred`, `lookup_tables`, `message_add_on_flags`, `view_mode`, `sort_id`.

| Table | Rows | Table | Rows |
|---|---|---|---|
| `message` | 230 | `message_quoted` | 1 |
| `message_system` | 165 | `message_add_on` | 1 |
| `message_system_group` | 117 | `message_add_on_reaction` | 1 |
| `message_call_log` | 4 | `message_link` | 36 |
| `call_log` | 4 | `chat` | 68 |
| `message_location` | 4 | `jid` | 5,315 |
| `message_media` | 2 | `jid_map` | 1,701 |

`message` rows by chat type and `message_type`. Type meanings are those [reported by others](../whatsapp/android/ARTIFACT_RESEARCH.md#6-message-types-and-attachments), not confirmed here.

| `message_type` | Reported meaning | One-to-one | Group | Total |
|---|---|---|---|---|
| 0 | Text | 17 | 36 | 53 |
| 1 | Image | 2 | 0 | 2 |
| 5 | Location | 2 | 0 | 2 |
| 7 | System | 45 | 120 | 165 |
| 16 | Live location | 2 | 0 | 2 |
| 27 | Not known | 1 | 0 | 1 |
| 90 | Call | 4 | 0 | 4 |
| Empty | Row 1, with no chat or timestamp | – | – | 1 |
| **Total** | | **73** | **156** | **230** |

Other observations:

- **Timestamps:** 229 rows have a 13-digit `timestamp`, consistent with Unix milliseconds. 177 rows have a `received_timestamp` of 0.
- **Identifiers:** `key_id` was unique across all 230 rows. This supports HYP-008 on one small database.
- **Repeated text:** four pairs of group messages share chat, sender and text. All have different keys; two pairs are less than a minute apart. Tier 03 matching would call all eight rows ambiguous. Each pair is at least one second apart.
- **Views:** `chat_view` lacks `jid_row_id`, as ALEAPP reports for other images.
- **LID:** `jid_map` has 1,701 rows, but no person has both a LID chat and a phone-number chat here. HYP-010 cannot be tested on this image.

## 6. Comparison with the author's log

Counts for the one-to-one chats, read by hand from the [image notes](DATASET_INVENTORY.md#5-selected-image-ds-002). The log's layout makes a few lines hard to align.

| Activity | Log | Database |
|---|---|---|
| Texts sent, 2024-01-30 | 8 | 8 |
| Texts received, 2024-01-30 | 9, one later deleted | 8 |
| Pictures sent and received | 1 and 1 | 1 and 1 |
| Calls | 4 | 4 |
| Reaction | 1 | 1 |
| Static and live locations, 2024-07-26 | 2 and 2 | 2 and 2 |
| Received text, 2024-03-26 | Not logged | 1 |
| Type 27 row, 2024-02-09 | Not logged | 1 |
| Received group texts, 2024-03-21 to 2024-03-24 | Not logged | 36 |

- The log is incomplete. This answers the open question about group rows: they are 36 received texts and 120 system entries that the log does not mention.
- `message` contains ids 1 to 231 except 22. The rows on either side are in the same chat, on 2024-01-30. No row has type 15, reported elsewhere as "deleted". How the deletion was made is not stated.

## 7. Link to ALEAPP's image

ALEAPP's list called the link between its key `pixel7a_a14` and this file inferred. The counts above equal its published 73 and 156 rows. Its version code 241481004 also fits the 2.24.14.81 in the image notes. The link is now well supported, though ALEAPP's copy was not compared directly.

## 8. What this means for the pilot (T4)

- There are 230 rows, of which 64 are neither system entries nor the empty first row. **The criterion "at least 100 messages, or every message if there are fewer" means comparing all of them.**
- The image can test system-row counting, calls, locations, one reaction and repeated texts.
- It cannot test WAL-only messages, edits, polls, disappearing messages or LID merging. Those need fabricated data or another image.

## 9. Limitations

- One image, one app version, one run on one computer. Not independently reproduced.
- App version and log details come from the author's notes.
- Only the `databases` folder was examined. Encrypted backups, media and free space were not.
- The time zone for day counts was taken from the image notes.

## 10. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Initial inventory. |
