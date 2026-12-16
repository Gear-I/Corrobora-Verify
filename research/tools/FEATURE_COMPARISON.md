# Feature Comparison

| Field | Value |
|---|---|
| Document version | 0.1.1 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [EXISTING_TOOLS_ANALYSIS.md](EXISTING_TOOLS_ANALYSIS.md) · [RESEARCH_GAP_ANALYSIS.md](../feasibility/RESEARCH_GAP_ANALYSIS.md) |

Built from documentation and source code at the commits in the [tools analysis](EXISTING_TOOLS_ANALYSIS.md#1-versions-examined). No tool was run. This is not a quality ranking.

**Key:** Yes = documented or seen in code · Part = limited · No = absent or not found in what was read · ? = not determined · Planned = a goal, not a capability

## 1. Reconciliation features

| Project | Imports other tools' reports | Matches individual records | Checks against raw evidence | Explains differences | Covers WhatsApp |
|---|---|---|---|---|---|
| ALEAPP / iLEAPP | No | No | Parses it | No | Yes |
| Autopsy | Part (runs LEAPP) | No | Parses it | No | Part (old schema) |
| WAInsight | No | No | Parses it | No | Yes (Android) |
| Crush | No | No | Shows it | No | Through analyzers |
| chat4n6 | No | No | Yes, own output | Part (source labels, WAL) | Yes |
| WhatsApp-Chat-Exporter | No | No | Parses it | No | Yes |
| sqlite-dissect | No | No | Yes, file level | No | No (generic) |
| ADARE | Part (manual harmonizing) | Part (test assertions) | Against known data | Planned | No |
| AutoDFBench | Part (CSV results) | Yes, against ground truth | Against known data | No | No |
| DEX (2009) | Yes, by wrapping tools | Yes | Yes | Part | No |
| NIST CFTT | No | Manual assertions | Against known data | Part (test reports) | Part (test data) |
| **Corrobora Verify** | Planned | Planned | Planned | Planned | Planned |

No open project examined has "Yes" across the row. The Corrobora Verify row is a goal and must not be quoted as a capability.

## 2. WhatsApp parsing differences relevant to matching

| Property | ALEAPP | iLEAPP | WAInsight | WhatsApp-Chat-Exporter | Autopsy native |
|---|---|---|---|---|---|
| Message id in output | No | No | Yes | Yes | ? |
| Timestamp precision in output | Seconds | ? | ? | ? | Seconds |
| Expected to read WAL | Yes | Yes | No (hypothesis) | Yes | ? |
| System and call rows among messages | Yes | ? | ? | ? | ? |
| Handles LID identifiers | Yes | Yes (added 2026-12-15) | ? | Yes | No |
| Modern Android schema | Yes | n/a | Yes | Yes | No (hypothesis) |
| Machine-readable output | TSV, LAVA | TSV, LAVA | CSV, XLSX, SQLite | JSON | Report modules |
| Opens source read-only | Yes | Yes | Yes | **No** | ? |

Unknown cells are the work list for the pilot comparison proposed in the [Phase 0 report](../PHASE_0_REPORT.md#8-proposed-next-tasks).

## 3. SQLite examination

| Tool | Reads WAL | Deleted records | Independent of the SQLite library | Export |
|---|---|---|---|---|
| sqlite-dissect | Yes | Part; off by default | Yes | Text, CSV, SQLite, XLSX, CASE |
| bring2lite | Yes | Yes | Own structural parser | ? |
| FQLite | Yes (README) | Yes (README) | ? | CSV, HTML, SQLite, CASE |
| sqlite-wal | Yes | Superseded frames | Yes | Library |
| Crush | Yes | Shows free blocks | ? | ? |
| DB Browser for SQLite | Through SQLite | No | No | CSV, JSON, SQL |

## 4. Implications

1. **ALEAPP matching will need composite identity keys** (conversation, direction, sender and text hash) until identifiers are exported. Under [VR-MATCH-03](../../docs/VALIDATION_RULES.md), that is a match only if text is present and there is exactly one candidate on each side; otherwise the result is ambiguous. Time never establishes a match (DEC-A-009). Pairing ALEAPP with a tool that has identifiers shows how often composite matching is ambiguous.
2. **Second precision limits what time can add.** Times are compared after matching, and may support candidate pairings for manual review (VR-MATCH-04). Several messages in one chat can share a second, so time often cannot separate candidates.
3. **Counts are not comparable without definitions.** Tools differ on system rows, calls and channels, so reconcile by record category before comparing totals.

## 5. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Initial comparison. |
| 2026-12-16 | v0.1.1: matching guidance corrected to agree with DEC-A-009. |
