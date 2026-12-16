# Existing Tools Analysis

| Field | Value |
|---|---|
| Document version | 0.1.0 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [FEATURE_COMPARISON.md](FEATURE_COMPARISON.md) · [LICENSING_ANALYSIS.md](../feasibility/LICENSING_ANALYSIS.md) · [SUPPORTED_TOOLS.md](../../docs/SUPPORTED_TOOLS.md) |

**No tool was installed or run.** Everything here comes from repositories, documentation and source code at the commits listed, accessed 2026-12-16. Statements about what a tool will output are therefore hypotheses until tested. Evidence labels are defined in the [literature review](../literature/LITERATURE_REVIEW.md#1-evidence-labels).

## 1. Versions examined

| Tool | Commit (date) | Latest release |
|---|---|---|
| [ALEAPP](https://github.com/abrignoni/ALEAPP) | `45e75fe13b6df89bfb60dcdb337f918ac5769bfa` (2026-12-16) | v2026.5.0 (2026-11-27) |
| [iLEAPP](https://github.com/abrignoni/iLEAPP) | `8593eb73e216ff697879341064bf10b8d9b25bab` (2026-12-16) | v2026.5.0 (2026-11-27) |
| [Autopsy](https://github.com/sleuthkit/autopsy) | `cb3dacdcad67abe7cf863c74f10dcdb8e25a5c21` (2026-05-04) | 4.23.1 (2026-05-07) |
| [WAInsight](https://github.com/akhil-dara/WAInsight) | `12b63b7129f449f60677ee8485f32d4d8e7e61fc` (2026-05-09) | V2.3.4 (2026-05-05) |
| [Crush Forensics](https://github.com/kalink0/crush-forensics) | `b3c7520892db2cbb6fbe23f09fa1e9e1a99a9048` (2026-12-14) | v0.27.0 (2026-12-05) |
| [WhatsApp Viewer](https://github.com/andreas-mausch/whatsapp-viewer) | `f857da400a8b4a7e02138daf1c7f0947860fad17` (2022-11-29) | v1.15 (2021-08-24) |
| [sqlite-dissect](https://github.com/dod-cyber-crime-center/sqlite-dissect) | `6c0a742d70c27c3b48fd0bd275eac6bf21f96737` (2024-11-04) | v1.0.0 (2024-10-08) |
| [bring2lite](https://github.com/bring2lite/bring2lite) | `e876bf28c1ba03fc598d92832374f72794760ca1` (2019-08-05) | None |
| [DB Browser for SQLite](https://github.com/sqlitebrowser/sqlitebrowser) | `b2516608e3e3754c4eab9952b9e978ba1a57b7e8` (2026-12-16) | v3.13.1 (2024-10-16) |
| [WhatsApp-Chat-Exporter](https://github.com/KnugiHK/WhatsApp-Chat-Exporter) | `1e9896371442ed8aef007411bd100181cbb0c093` (2026-12-16) | 0.14.0 (2026-12-16) |
| [chat4n6](https://github.com/SecurityRonin/chat4n6) | `d8de899ff8eb1293fd992e8d889e6735b0a16ef8` (2026-09-03) | None |
| [whapa](https://github.com/B16f00t/whapa) | `c17ca34e570411280fa2ccd3db0b08394da246b3` (2026-08-02) | v1.59 |
| [FQLite](https://github.com/pawlaszczyk/fqlite) | `487b43e25f661ac0bf8f8da5c7c9273859715aae` (2026-12-06) | 5.41 (2026-12-05) |
| [ADARE](https://github.com/fkie-cad/adare) | `4e1970f7c71c27664a4ed9c8ba33c76cedd44621` (2026-11-23) | None |
| [AutoDFBench](https://github.com/akila-UCD/AutoDFBench) | `332d3f0ae540fbbffcfa26f48027f7e98d8847d7` (2026-10-13) | v1.1.1 (2026-10-06) |
| [Puma](https://github.com/NetherlandsForensicInstitute/puma) | `d35fb31fbb258871af06dbbaa6c4073057458e3c` (2026-12-14) | 7.1.0 (2026-11-23) |
| [ForensicWace](https://github.com/Alessiop01/ForensicWace) | `7d8a887473dd581b7a7c50c9223eae1f63ae67ee` (2023-12-12) | None |

## 2. Requested tools

### 2.1 ALEAPP

| Aspect | Finding |
|---|---|
| Purpose | Parses Android logs, events and app artifacts, including WhatsApp. |
| Capabilities | Separate artifacts for one-to-one, group and channel messages, calls, business data, status and unreferenced media. Code comments record which public images each query was checked against. |
| Limitations | No WhatsApp message identifier in its message report (Code, [`WhatsApp.py` at `9d42df1`](https://github.com/abrignoni/ALEAPP/blob/9d42df14f47c9dd8fe4c13998383f3e0859d1815/scripts/artifacts/WhatsApp.py)). Millisecond timestamps are reduced to whole seconds. System and call rows appear among messages. |
| WAL handling | Opens read-only. Uses `immutable=1` only when a WAL-mode database has no `-wal` or journal beside it, so it is expected to read WAL content (Code, [`ilapfuncs.py` at `cbc401f`](https://github.com/abrignoni/ALEAPP/blob/cbc401fcb3c64f19ca619f917281cedc8211e29a/scripts/ilapfuncs.py)). |
| Licence | MIT |
| Output | HTML, TSV, timeline, KML, and LAVA: a JSON manifest plus a SQLite database with one table per artifact. |
| Integration | **Best first adapter.** LAVA output carries module information, column maps, record counts and source paths. |

A comment in the module records that its own legacy query once joined messages to contacts, which left out messages whose sender had no contact row. The query was corrected. This is a concrete, documented example of the kind of difference the project aims to explain.

### 2.2 iLEAPP

| Aspect | Finding |
|---|---|
| Purpose | iOS counterpart of ALEAPP. |
| Capabilities | WhatsApp messages, calls, contacts and group data from `ChatStorage.sqlite` and related files. |
| Limitations | Reads `Z_PK` and `ZSTANZAID` but does not output them as message identifiers (Code, [`whatsApp.py` at `3ccbbba`](https://github.com/abrignoni/iLEAPP/blob/3ccbbba71a20be398d6b47daab4e209cda3442e3/scripts/artifacts/whatsApp.py)). Its own comments describe some type mappings as unsourced. |
| Licence, output, integration | MIT; same outputs as ALEAPP, so one LAVA adapter could serve both. |

### 2.3 Autopsy

| Aspect | Finding |
|---|---|
| Purpose | General forensic platform built on The Sleuth Kit. |
| Capabilities | Disk and mobile analysis, a native Android WhatsApp module, and bundled ALEAPP and iLEAPP analyzers. |
| Limitations | The native module targets WhatsApp 2.19.244 and reads the old `messages` table, inner-joined to contacts. It last changed on 2021-10-27 (Code, [module](https://github.com/sleuthkit/autopsy/blob/cb3dacdcad67abe7cf863c74f10dcdb8e25a5c21/InternalPythonModules/android/whatsapp.py)). |
| Hypotheses | It returns no messages on databases that have only the modern `message` table, and omits messages from senders without a contact row on older ones. |
| Licence | Apache-2.0 (from the repository licence file; the GitHub API reports none) |
| Output | HTML, Excel and other report modules; not examined in detail. |
| Integration | Second priority. **Autopsy results that came from its LEAPP analyzers are not independent of LEAPP.** |

### 2.4 WAInsight

| Aspect | Finding |
|---|---|
| Purpose | WhatsApp Android analysis. |
| Capabilities | Keeps source row id and key id. Exports CSV, HTML, XLSX and PDF, plus an analysis database. |
| Limitations | Android only; README states testing on Windows 11. Optional media re-download uses the network, which must stay off in forensic use. Displays confidence scores. |
| WAL handling | Opens the source with `immutable=1` (Code, [`connection.py`](https://github.com/akhil-dara/WAInsight/blob/12b63b7129f449f60677ee8485f32d4d8e7e61fc/backend/app/db/connection.py)). **Hypothesis:** it misses WAL-only records unless the WAL was merged beforehand. No merge step was found, but the whole code path was not traced. |
| Licence | MIT |
| Integration | Strong second tool for the pilot: it retains identifiers and may treat WAL differently from ALEAPP. |

### 2.5 Crush Forensics

| Aspect | Finding |
|---|---|
| Purpose | General forensic file workbench; not WhatsApp-specific. |
| Capabilities | Opens archives, UFDR, E01 and backups. Shows WAL frames, free blocks and byte-level provenance for SQLite. Can run analyzers ported from LEAPP modules. |
| Limitations | No report comparison found. Analyzer output is not independent of LEAPP. Project created in March 2026. |
| Licence | Apache-2.0 |
| Integration | Useful for manual review of a disputed record. Possible host for a later plugin. |

### 2.6 WhatsApp Viewer

| Aspect | Finding |
|---|---|
| Purpose | Desktop viewer for Android `msgstore.db`. |
| Limitations | README says it does not work with the latest WhatsApp database format. Last commit 2022. |
| Licence / integration | MIT. Not recommended, except as a historical reference. |

### 2.7 sqlite-dissect

| Aspect | Finding |
|---|---|
| Purpose | SQLite file parser from the DoD Cyber Crime Center. |
| Capabilities | Reads databases, WAL and journals without using SQLite itself; can carve deleted records. Exports text, CSV, SQLite, XLSX and CASE. |
| Limitations | Carving is off by default. Freelist carving and rollback journals are marked as under development. Does not carve `WITHOUT ROWID` or virtual tables. No commit since November 2024. |
| Licence | Custom permissive-style DC3 licence |
| Integration | **Valuable as an independent second reader**, because it does not share SQLite's own code. |

### 2.8 bring2lite

| Aspect | Finding |
|---|---|
| Purpose | Research tool for recovering deleted SQLite records from database, WAL and journal. |
| Limitations | No commit since 2019 and no releases. README states CC BY-NC; there is no licence file. |
| Integration | Do not bundle or depend on it. External research comparison only, subject to the licence. |

### 2.9 DB Browser for SQLite

| Aspect | Finding |
|---|---|
| Purpose | General database viewer and editor. |
| Limitations | An editor, not a forensic tool. Opening evidence directly could change it or its sidecar files. |
| Licence | MPL-2.0 or GPL-3.0-or-later |
| Integration | Manual inspection of disposable copies only. No adapter. |

## 3. Other relevant projects

| Tool | Why it matters | Integration view |
|---|---|---|
| WhatsApp-Chat-Exporter (MIT) | Android and iOS; HTML and JSON. Retains `key_id` and `ZSTANZAID`. Opens the database with a plain, writable connection (Code). | Strong pilot candidate. **Run only on a disposable copy.** |
| chat4n6 (MIT) | WhatsApp, Signal and Telegram. Labels evidence source, examines WAL differences, emits JSON and per-finding verification commands. Uses confidence percentages. | Closest single-tool overlap. It does not compare other tools' reports. Evaluate as a tool and for ideas. |
| ADARE (MIT) | Automated tool testing. Cross-tool comparison is planned work. | **Contact the authors before building.** |
| AutoDFBench (Apache-2.0) | Benchmarks based on CFTT. | Reuse SQLite test cases. |
| Puma (EUPL-1.2) | Drives WhatsApp on Android and on real iOS devices, with a ground-truth log. | Strong dataset generator, subject to the terms-of-service question. Run as a separate program. |
| FQLite (Apache-2.0) | Actively maintained. README describes row history across database, WAL, journal and carved records, WAL frame checksum status, file offsets, source hashes, and CSV, SQLite and CASE export. | **Strongest candidate for an independent check of WAL and deleted records.** README claims only; not tested. |
| whapa (GPL-3.0) | WhatsApp parsing toolkit. | External tool only. |
| [wa-crypt-tools](https://github.com/ElDavoo/wa-crypt-tools) (GPL-3.0) | Decrypts WhatsApp backups. | Out of scope; input must already be decrypted. |
| [sqlite-wal](https://github.com/abrignoni/sqlite-wal) (MIT) | WAL parser vendored into the LEAPP tools. | Reuse candidate for WAL provenance. Not independent of LEAPP. |
| [CASE ontology](https://github.com/casework/CASE) (Apache-2.0) | Standard vocabulary for forensic information. | Align terms; offer export later. |
| [ForensicWace](https://github.com/Alessiop01/ForensicWace) (MIT) | iOS WhatsApp parser. | Possible iOS pilot tool. Appears inactive since 2023. |

## 4. Commercial tools

Cellebrite, Magnet AXIOM, MSAB XRY, Oxygen and Belkasoft were not tested and their formats were not examined. Public material describes Cellebrite merging several extractions within its own product. No evidence was found of a commercial product that reconciles different vendors' reports, but vendor documentation is often not public. Licence terms on comparison and publication are unresolved; see the [licensing analysis](../feasibility/LICENSING_ANALYSIS.md).

## 5. Shared lineage

Agreement is weak evidence when tools share code or knowledge. Links found so far:

```mermaid
flowchart LR
    W[sqlite-wal] --> L[ALEAPP / iLEAPP]
    L --> A[Autopsy LEAPP analyzers]
    L --> C[Crush Run Analyzer]
```

Adapters should record a tool's lineage so a report can say "these two results are not independent". Less visible sharing, such as queries copied from the same blog post, cannot be ruled out.

## 6. Contribution opportunities

1. **LEAPP:** add message identifiers (`key_id`, `ZSTANZAID`, row ids) to WhatsApp reports. This would help every examiner comparing tools and is the single most useful upstream change found.
2. **WAInsight:** document WAL behaviour, or warn when a WAL is present, once the hypothesis is tested.
3. **WhatsApp-Chat-Exporter:** offer a read-only open mode.
4. **Autopsy:** warn when the native module meets a newer WhatsApp schema, once tested.

Any report to these projects should include a synthetic reproduction, never case data.

## 7. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Initial analysis. |
