# T4 Tool Proposal

| Field | Value |
|---|---|
| Document version | 0.3.0 |
| Status | **Approved** by the maintainer on 2026-12-17 ([DEC-A-030](../../docs/DECISIONS.md#dec-a-030--tools-for-the-t4-pilot-comparison)): both tools, versions and installation. Network blocking not decided. |
| Last updated | 2026-12-19 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [Phase 0 report, T4](../PHASE_0_REPORT.md#t4--manual-pilot-comparison) · [EXISTING_TOOLS_ANALYSIS.md](EXISTING_TOOLS_ANALYSIS.md) · [FEATURE_COMPARISON.md](FEATURE_COMPARISON.md) · [DS-002 inventory](../datasets/DS-002_INVENTORY.md) |

This sets out the two tools, exact versions and installation method for the manual pilot comparison (T4, issue #8). Both tools were installed on 2026-12-17 (section 10) and run on 2026-12-19; see the [pilot results](T4_PILOT_RESULTS.md). This document is kept as written before the runs. It comes from source code at the commits listed and from release pages, and its statements about output were hypotheses.

## 1. Recommendation

| Role | Tool | Version | Licence |
|---|---|---|---|
| Named tool (DEC-A-013) | ALEAPP | v2026.5.0 | MIT |
| Second tool, keeps message ids | **WhatsApp-Chat-Exporter** | 0.14.0 | MIT |

WhatsApp-Chat-Exporter is the only candidate that meets every requirement: it outputs a message identifier, reads the modern schema, is actively maintained, and needs only two small runtime packages. It is not known to share code with ALEAPP.

## 2. Candidates compared

| Requirement | WhatsApp-Chat-Exporter 0.14.0 | WAInsight V2.3.4 | chat4n6 (no release) | Autopsy native module |
|---|---|---|---|---|
| Outputs WhatsApp `key_id` | Yes, with row `_id` and direction | Yes, in its viewer export | **No**: row id and file offset only | ? |
| Reads the modern `message` table | Yes | Yes | Yes | **No** (hypothesis HYP-006) |
| Reads the WAL | Expected: normal connection | **No**: `immutable=1` (HYP-007) | Yes, its own parser | ? |
| Opens the source read-only | **No**: plain writable connection | Yes | Yes | ? |
| Machine-readable output | JSON | CSV, XLSX, SQLite | JSON, HTML | Report modules |
| Runtime dependencies | `jinja2`, `tqdm` | PySide6, APSW, PyMuPDF and 15 more, plus ffmpeg | None (Rust binary; must be built) | Full platform |
| Last commit | 2026-12-16 | 2026-05-09 | 2026-09-03 | 2021-10-27 (module) |
| Contributors | 29 | 3 | 1 | — |
| Network use | Only with `--check-update` | Optional media re-download | None found | — |

**Excluded:**

- **chat4n6:** does not output `key_id`, so it cannot show how much identifiers reduce ambiguous matches. Its own SQLite parser makes it a good candidate for a later check of WAL and deleted records.
- **WAInsight:** inactive since May and needs a large desktop stack. Because it ignores the WAL, it would differ from ALEAPP for a known reason rather than reveal new ones. On DS-002 the WAL changed no `message` row, so that difference would not even show.
- **Autopsy's native module:** targets the legacy schema. Its bundled LEAPP analyzers are not independent of ALEAPP.

## 3. Pinned versions

| Item | ALEAPP | WhatsApp-Chat-Exporter |
|---|---|---|
| Release | [v2026.5.0](https://github.com/abrignoni/ALEAPP/releases/tag/v2026.5.0), 2026-11-27 | [0.14.0](https://github.com/KnugiHK/WhatsApp-Chat-Exporter/releases/tag/0.14.0), 2026-12-16 |
| Tag commit | `a42a4eb24ba8bad8596a97fc030599a0a39dc169` | `5b21ead1a04907973126ab89c5f539797878b4c8` |
| File | `ALEAPP-2026.5.0-windows-x64-portable.zip`, 62,898,839 bytes | `whatsapp_chat_exporter-0.14.0-py3-none-any.whl` from PyPI |
| Published SHA-256 | `f91d4eda673c18fca65b4552619655dc2f4dabb18b97bf3e7c1b0ab5686e02e1` (release `SHA256SUMS.txt`) | `a52f8d224ee852b836488f503c009ca5d417ef84fc89d8cf218db28ec30fb285` (PyPI) |

The repository's main branch had moved past both tags when read; the tags are what the pilot pins. A hash published on the same release page shows the file arrived intact, not who built it.

## 4. Expected behaviour on DS-002

These are hypotheses for the pilot to test, from the source code at the tag commits.

| Point | ALEAPP | WhatsApp-Chat-Exporter |
|---|---|---|
| Message identifier | Not output | `key_id`, row `_id`, `from_me` |
| Timestamp precision | Whole seconds | Milliseconds kept as a fraction of a second |
| One-to-one and group messages | Separate artifacts | One output, grouped by chat |
| Row 1, with no chat | Excluded by the join to `chat` and `jid` | Excluded by an inner join to `jid` |
| System rows (165 of 230) | Included among messages ([RQ-017](../RESEARCH_LOG.md#7-unresolved-research-questions)) | ? |
| Open mode | `mode=ro`; `immutable=1` only with no `-wal` or `-journal` beside the file | Writable; may create a `-shm` file and fold the WAL into the copy when it closes |

The writable open is acceptable only on a disposable copy (DEC-A-008). The pilot records the copy's hashes before and after the run. A change is a finding about the tool, not about the evidence.

## 5. Lineage

Nothing read in WhatsApp-Chat-Exporter points to LEAPP code, though a full comparison was not made. Shared knowledge, such as queries learnt from the same public write-ups, cannot be ruled out, so the pilot report records lineage as "none known" rather than "independent" (DEC-A-027).

## 6. Installation plan (needs approval)

1. Install into `C:\corrobora-data\tools\`, outside every repository and apart from the image data.
2. **ALEAPP:** download the portable zip and check it against the published SHA-256 before unpacking. Nothing else is installed.
3. **WhatsApp-Chat-Exporter:** a separate Python virtual environment, installed with `pip --require-hashes` from a lock file that pins the wheel and its dependencies (`jinja2`, `markupsafe`, `tqdm`, `colorama`). Optional extras are not installed. Before use, compare the wheel's files with the source at the tag commit.
4. Record the Python version, every package version and every hash in the pilot results.
5. Neither tool needs the network, and `--check-update` is never used. Blocking the network during runs, for example with a firewall rule, changes system settings and needs separate approval.

Disk use is under 1 GB.

## 7. Run outline

1. Make two disposable copies of the DS-002 reference `databases` folder, one per tool, and hash them.
2. Run each tool once on its own copy, with the exact commands recorded.
3. Hash the outputs and the copies afterwards.
4. Compare all 230 rows by hand, as set out in issue #8. Commit only structure and counts.

## 8. Maintainer decisions

- [x] WhatsApp-Chat-Exporter as the second tool (2026-12-17).
- [x] The pinned versions in section 3 (2026-12-17).
- [x] Installing as described in section 6 (2026-12-17).
- [ ] Whether to block the network during runs. Not decided. The pilot ran without blocking.

Running the pilot also depends on T2's independent reproduction (issue #6) under the Phase 0 report's ordering. The maintainer may choose to run the pilot first and record that it preceded reproduction.

## 9. Limitations

- Behaviour is read from source code, not observed.
- WhatsApp-Chat-Exporter's handling of system rows was not traced.
- Only the Windows builds were installed. The pilot runs on one computer.

## 10. Installation record

Installed on 2026-12-17 in `C:\corrobora-data\tools\`, outside every repository, 139 MB in all. A record with every hash is kept beside the tools in `INSTALL_RECORD.md`.

| Check | ALEAPP | WhatsApp-Chat-Exporter |
|---|---|---|
| Download matched the published SHA-256 | Yes, against the release's `SHA256SUMS.txt` | Yes, every wheel against PyPI |
| Installed | Portable zip unpacked; archive test passed, no unsafe paths | Python 3.14.6 virtual environment, offline, with `--require-hashes` |
| Dependencies | Bundled in the executable | `Jinja2` 3.1.6, `MarkupSafe` 3.0.4, `tqdm` 4.70.2, `colorama` 0.4.6 |
| Matches the tagged source | Not checked: single built executable | Yes: all 16 package files identical to the tag commit |
| Starts | `--help` reports v2026.5.0 | `--help` runs; version 0.14.0 |

Found while installing, for the pilot:

- WhatsApp-Chat-Exporter leaves out chats with no valid message unless `--dont-filter-empty` is given. The pilot uses that option and records the default as a possible cause of difference.
- The pilot uses its JSON output only (`-j`, `--no-html`), not the HTML report.

## 11. Change history

| Date | Change |
|---|---|
| 2026-12-17 | Initial proposal. |
| 2026-12-17 | v0.2.0: approved by the maintainer; both tools installed. |
| 2026-12-17 | v0.2.1: linked DEC-A-030. |
| 2026-12-19 | v0.3.0: linked the pilot results. |
