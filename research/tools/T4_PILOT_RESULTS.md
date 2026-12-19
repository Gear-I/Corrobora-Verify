# T4 Pilot Results

| Field | Value |
|---|---|
| Document version | 0.2.0 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-19 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [Tool proposal](T4_TOOL_PROPOSAL.md) · [DS-002 inventory](../datasets/DS-002_INVENTORY.md) · [VALIDATION_RULES.md](../../docs/VALIDATION_RULES.md#32-match-tiers-proposed) · [Phase 0 report](../PHASE_0_REPORT.md#t4--manual-pilot-comparison) |

ALEAPP v2026.5.0 and WhatsApp-Chat-Exporter (WCE) 0.14.0 were run on separate copies of the same WhatsApp databases, and their output was compared with each other and with the database. These are **preliminary observations, not verified findings**: one public image, one computer, not independently reproduced. This document gives structure and counts only.

## 1. Did the core idea work?

**Partly.**

- **Explaining differences worked.** Both tools reported the same 229 messages. Every difference found in those messages was traced to a checked cause.
- **Matching with identifiers worked.** All 229 WCE messages matched the database one to one.
- **Matching the two reports to each other mostly did not.** ALEAPP's message reports contain no message identifier. Under the proposed rules only **45 of 229 messages (20%)** could be matched. The other 184 need manual review.

The weak point is missing identifiers, not disagreement between the tools. System entries make it worse: 165 of the 229 rows have no text that both tools report.

## 2. Runs

| | Run 1 | Run 2 |
|---|---|---|
| ALEAPP | Completed | Completed; all eight WhatsApp TSV files byte-identical to run 1 |
| WCE | **Crashed** reading contacts; no output | Completed without the contacts database |

- **Order:** the maintainer chose to run the pilot before the independent reproduction of EXP-001 (issue #6).
- **Network:** not blocked and not monitored. No update check was requested.
- **Evidence:** the reference copy matched its manifest before and after both runs. Each run used fresh copies.
- **Tools:** installed files were unchanged after both runs.

Commands, with paths shortened:

```text
aleapp.exe -t fs -i <copy> -o <output> --custom_output_folder report --hash
wtsexporter.exe -a -d msgstore.db -w <wa.db> -m <no media> -o <output> -j result.json --no-html --dont-filter-empty --time-offset 0 --no-banner
```

In run 2, `-w` named a file that does not exist. WCE then skips contacts. Neither tool was changed.

### 2.1 Why WCE crashed

`wa_contacts` has 92 rows but 91 distinct addresses: one contact has two rows. WCE stops with an error when it meets the same address twice. One repeated contact therefore prevented any message from being exported. Contact names could not be compared as a result.

### 2.2 Effect on the copies

| | ALEAPP | WCE |
|---|---|---|
| Files changed in its copy | None | `wa.db` in run 1, `msgstore.db` in run 2 |
| Sidecar files | Kept | `-wal` and `-shm` removed for the database it opened |

WCE folded the WAL into the database file. A comparison of 202 tables in `msgstore.db` (full-text search tables left out) found the same content as before. The file's hash and the WAL evidence were still lost. This confirms that WCE must only run on a disposable copy (DEC-A-008).

**WAL warning (DEC-A-021):** the match between each WAL and its database was not established. Every database figure in this report was read with the WAL, so it carries this limit. In `msgstore.db` the WAL [changed no row of `message`](../datasets/DS-002_INVENTORY.md#1-main-results).

## 3. Totals

| Source | Message rows | System entries | Other messages |
|---|---|---|---|
| Database | 230 | 165 | 64, plus the empty row 1 |
| ALEAPP | 229 (73 one-to-one, 156 group) | 165 | 64 |
| WCE | 229 (73 one-to-one, 156 group) | 165 | 64 |

- Both tools leave out row 1, which has no chat and no timestamp. Neither mentions it.
- On chat, direction, sender, type, whole-second time and text, ALEAPP's 229 rows are the same set as the database's 229 rows with a chat. Seven of them, all system entries, are identical to another row on all six fields.
- WCE's 229 rows agree with the database on chat, direction, identifier, sender, type and millisecond time.

## 4. Matching

The tiers are those [proposed in the validation rules](../../docs/VALIDATION_RULES.md#32-match-tiers-proposed).

| Comparison | Matched | Ambiguous | Cannot be used | No candidate |
|---|---|---|---|---|
| WCE to database, row id or message identifier (tiers 01, 02) | 229 | 0 | 0 | 0 |
| WCE to database, identifiers hidden (tier 03) | 45 | 8 | 172 | 4 |
| ALEAPP to database (tier 03) | 45 | 8 | 176 | 0 |
| **ALEAPP to WCE (tier 03)** | **45** | **8** | **176** | **0** |

Counts are for the first source named. "Cannot be used" means there is no text to match on. System entries are included there because WCE replaces their text with its own sentence. WCE's four without a candidate are two pictures and two locations, where it also writes its own text.

**Ambiguous rate:** 0% with identifiers. Without them, 8 of 229 messages (3%), or 8 of the 53 text messages (15%). The eight are the four repeated pairs found in the [inventory](../datasets/DS-002_INVENTORY.md#5-msgstoredb). This rate understates the problem, because 176 messages had nothing to match on.

### 4.1 Time settings for tier 04

A candidate pair has the same chat, direction, message type and whole second, with exactly one such message on each side. More than one makes it ambiguous.

| Source | Field used | Conversion |
|---|---|---|
| ALEAPP | `Message Timestamp` | Read as UTC; already whole seconds |
| WCE | `timestamp`, not the displayed `time` | Unix seconds with a fraction; fraction cut off, not rounded |
| Database | `message.timestamp` | Unix milliseconds, divided by 1000 and cut off |

**Tolerance: zero.** The whole seconds had to be equal, and no time zone offset was applied. This was chosen for the pilot only. The project's tolerance T2 is still undecided (RQ-005), and a wider one could change the split between candidate and ambiguous.

### 4.2 Final status of every message, ALEAPP against WCE

| Status | Messages | Of which system entries |
|---|---|---|
| Matched (tier 03) | 45 | 0 |
| Candidate pair by time (tier 04); needs review | 177 | 158 |
| Ambiguous even with time | 7 | 7 |
| Unmatched | 0 | 0 |
| **Total** | **229** | **165** |

The database's remaining row, row 1, is in neither report. When identifiers were hidden, all 45 tier 03 pairs between WCE and the database were the correct ones.

## 5. Differences and their causes

| # | Difference | Rows | Cause | Checked by |
|---|---|---|---|---|
| 1 | WCE shows a sentence where the database has none or other text | 113 system | WCE writes its own sentence from the action type | Output and source |
| 2 | WCE shows a system entry with no explanation | 52 | It has no sentence for action types 13, 67, 92 and 129 | Output and source |
| 3 | Received time is empty in ALEAPP but filled in WCE | 177 | The stored value is 0. WCE falls back to the receipt time (8) or the message time (169) without saying so | Output, database and source |
| 4 | Received time differs from the stored value in WCE | 3 | WCE prefers the time in `receipt_user` | Output, database and source |
| 5 | WCE's displayed times are in the computer's local zone | 229 | `--time-offset 0` is treated as "not set". The output does not name the zone | Output and source |
| 6 | ALEAPP drops milliseconds | 62 | Times are output in whole seconds | Output and source |
| 7 | WCE gives no coordinates for live locations | 2 | It writes coordinates only for type 5 | Output and source |
| 8 | Pictures show WCE's own text | 2 | No media folder was supplied | Output |
| 9 | Type 27 has no content in either tool | 1 | Meaning of type 27: **unknown** | Output |
| 10 | Quoted message linked in WCE, not shown in ALEAPP | 1 | ALEAPP's message report has no such column | Output |

WCE keeps the full millisecond time in a separate field, so differences 5 and 6 do not affect matching on it.

Differences 3 and 5 matter most to an examiner. WCE shows a received time that the database does not hold, and a local time that looks like any other.

## 6. Other records

| Record | Database | ALEAPP | WCE | Result |
|---|---|---|---|---|
| Calls | 4 | 4 | 4 | Start and direction agree in all three. ALEAPP's durations match the database; WCE's were not compared |
| Reactions | 1 | 1 | 1 | Same count; content not compared |
| Receipts | 11 messages | 11 | Not listed; used as received times | Not comparable |
| Contacts | 92 | 72; its log reports the other 20 as channels | None (crash) | Not comparable |
| Group details | Not counted | 3 | Not listed | Not comparable |

- **Calls are counted twice.** Four messages of type 90 appear among the messages of both tools, and the four calls appear again in the call lists.
- **WCE's row ids are not unique across its file.** Three call entries reuse ids that also belong to messages, because they come from a different table.
- **ALEAPP does export some identifiers.** Its receipts report gives the message identifier for 11 messages. Its message reports do not.

## 7. Hypotheses from the tool proposal

| Expected | Result |
|---|---|
| ALEAPP outputs no message identifier | Held for message reports; its receipts report has one |
| ALEAPP outputs whole seconds, WCE milliseconds | Held |
| Both leave out row 1 | Held |
| ALEAPP includes system entries among messages | Held; it also lists them in a separate report |
| WCE's handling of system entries (unknown) | Includes all 165; 52 have no explanation |
| WCE opens the database writable and may change it | Held |

**Lineage (DEC-A-027):** none found. The two tools agreeing on 229 rows does not show that 229 is every message that existed.

## 8. What this suggests

These are proposals for the maintainer, not decisions.

1. **Use the database as the hub.** Compare each report with the evidence, not only with the other report. This explained every difference that a report-to-report comparison left open.
2. **Compare totals as well as records.** Checking whole sets of rows accounted for all of ALEAPP's output where one-to-one matching could not.
3. **Treat system entries separately.** They are 72% of the messages here and carry almost no text.
4. **Ask ALEAPP to export the message identifier.** It already does so in another report.
5. **Record source table with row id.** A row id alone is not a safe key.
6. **Report WCE's crash and time-offset behaviour** to its maintainers, using fabricated data.

The pilot meets the first condition in the [Phase 0 report](../PHASE_0_REPORT.md#1-recommendation) only in part. Whether that is enough is for the go or no-go decision (issue #19).

## 9. Method and checks

Scripts compared all 230 rows. They were not compared one by one by eye. To test the comparison, four errors were planted in a copy of WCE's output: one changed time, one changed direction, one changed text and one removed message. All four were detected.

The scripts and a ledger with the status of every row are kept beside the data, not in the repository.

| File | Purpose | SHA-256 |
|---|---|---|
| `setup_copies.py` | Check the reference and make copies | `25d61ec0526d6b396823aa1bb8de432b068b0d75c4a14bd07dd17eb1e84faec5` |
| `check_copies.py` | Compare files with the manifest after a run | `001774d334240d27527644e57b3e22232542622e1fefd694f4aa0cdfb0d0a805` |
| `compare.py` | Matching and field comparison | `80d93418bc3605adaf45dcb99e807e1bc86c055580f84bc6574488025a0cd920` |
| `details.py` | System entries, calls, reactions, copies | `62a052497171e9d4288f2c7dfe99e46c8c00f661017d5bc3a2cb2a35ca1cca8d` |
| `received.py` | Received and displayed times | `b05da7a4e64d2f33ae915e00853d383a312119a5dd5bffbc16ad734fb4136090` |
| `dup_contacts.py` | Cause of the crash | `b9e4d6fa0fcd2c9251fd91bb1005fa59367687dbb58503253eb12d234a3650d1` |
| `planted.py` | Plant known errors | `a3bb9b23f1d2b1b490cdf94c05a7ed7982acd6990cbf1450f4e5e569c935da55` |
| WCE `result.json` (run 2) | Compared output | `e0cfc3b64741583be283e48d5067522be4ea6084d49455796b8a50c99659f33c` |
| ALEAPP one-to-one TSV | Compared output | `7c175abf83b7436f729ae57329b4f54543b3c8f119a4f732efeff5b1cb88d194` |
| ALEAPP group TSV | Compared output | `7fb84ae60bf2f1f42fa267a0f67e1d1b8bc18c1337ae83b2f0b0f0c195f26432` |
| Row ledger | Status of each database row | `5597eaef95b5bc1fe6f7df5be65c49b3f805025e5fec1ab968218bccafa3f67f` |

Environment: Windows 11, Python 3.14.6, SQLite 3.50.4.

## 10. Limitations

- One small image with 64 non-system messages. The rates should not be generalised.
- It has no WAL-only messages, edits, polls, disappearing messages or merged LID chats, so none were tested.
- The same person wrote the scripts and read the results.
- The database comparison uses the project's own reading of the schema. A shared misreading would not show.
- ALEAPP's TSV files were compared. Its HTML and LAVA outputs were not.
- WCE ran without contacts or media, which is not its normal use.
- Whether WCE's system sentences are correct was not checked.

## 11. Change history

| Date | Change |
|---|---|
| 2026-12-19 | Initial results. |
| 2026-12-19 | v0.2.0: added the time settings for tier 04 and the WAL warning (DEC-A-021). |
