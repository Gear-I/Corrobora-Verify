# Data Model

| Field | Value |
|---|---|
| Document version | 0.4.0 |
| Status | Draft — **Proposed** normalized models; field names may change |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [ARCHITECTURE.md](ARCHITECTURE.md) · [VALIDATION_RULES.md](VALIDATION_RULES.md) · [FORENSIC_PRINCIPLES.md](FORENSIC_PRINCIPLES.md) · [SUPPORTED_TOOLS.md](SUPPORTED_TOOLS.md) |

## 1. Scope and important caveat

This document defines the **application-independent, normalized** models Corrobora Verify uses internally and in reports. It does **not** describe any WhatsApp database schema. Mappings from real source schemas to these models will be written only after the schemas are verified (see [RESEARCH_LOG.md](../research/RESEARCH_LOG.md)).

All JSON examples are **synthetic** and illustrative. Identifiers, hashes and content are invented and do not reflect any real application's storage format.

Models will be implemented as Pydantic classes (Mandated, PI). Types below use Python notation.

## 2. Design principles

- **Original plus normalized.** Every normalized value sits alongside the raw value it came from.
- **Provenance on everything.** Every artifact carries one or more provenance references.
- **Source-agnostic.** The same model represents a record from evidence or from a tool report; the `source` field tells them apart.
- **Explicit unknowns.** Unknown values are `null` with a reason, never guessed defaults.
- **Extensible.** Application-specific fields go in a namespaced `extensions` object, not in core fields.

## 3. Normalized forensic artifact model

The base type for every extracted or imported record.

| Field | Type | Description |
|---|---|---|
| `artifact_id` | `str` | Deterministic ID (derivation rule TBD; e.g. hash of source + record locator). |
| `artifact_type` | `Literal["message","conversation","attachment","participant","call","system_event","other"]` | Normalized type. Additional types via plugins. |
| `source` | `SourceRef` | Evidence or tool report that produced this record. |
| `recovery_location` | `Literal["live_table","wal_frame","free_page","page_unused_space","journal","other","unknown"]` | Where the data was found. An observation. |
| `record_state` | `Literal["active","not_current","deleted","reconstructed","historical","unknown"]` | What the location is taken to mean. Recovered data defaults to `not_current`. See [FORENSIC_PRINCIPLES.md](FORENSIC_PRINCIPLES.md#31-record-states). |
| `record_state_basis` | `str \| None` | How the state was determined. `deleted` requires a verified finding ID. |
| `wal_dependent` | `bool \| None` | True if the live record is visible only when the WAL is read. `null` if not determined. |
| `provenance` | `list[ProvenanceRef]` | One or more provenance entries. |
| `raw` | `dict[str, Any]` | Original field names and values, unmodified. |
| `extensions` | `dict[str, dict[str, Any]]` | Namespaced plugin-specific fields, e.g. `{"whatsapp": {...}}`. |

`SourceRef`:

| Field | Type | Description |
|---|---|---|
| `source_kind` | `Literal["evidence","tool_report"]` | |
| `source_id` | `str` | Evidence manifest ID or imported report ID. |
| `producer` | `str` | Plugin ID or adapter ID. |
| `producer_version` | `str` | |
| `tool_name` / `tool_version` | `str \| None` | For tool reports only. |
| `tool_lineage` | `list[{ shares_with: str, basis: str }] \| Literal["none_found","unknown"] \| None` | For tool reports only. Code or parsers known to be shared with other tools, and the source of that information (DEC-A-027). `none_found` does not mean independent. |
| `adapter_validation_status` | `Literal["validated","unvalidated"] \| None` | For tool reports only. |

## 4. Message and conversation models

### 4.1 Conversation

| Field | Type | Description |
|---|---|---|
| `conversation_key` | `NormalizedIdentifier` | Normalized conversation identifier. |
| `conversation_kind` | `Literal["direct","group","broadcast","unknown"]` | |
| `title` | `str \| None` | As stored; not inferred. |
| `participants` | `list[ParticipantRef]` | |

### 4.2 Message

| Field | Type | Description |
|---|---|---|
| `conversation_key` | `NormalizedIdentifier` | |
| `source_message_key` | `str \| None` | The source's own message identifier, if present. |
| `direction` | `Literal["incoming","outgoing","unknown"]` | |
| `sender` | `ParticipantRef \| None` | |
| `sent_time` | `TimestampValue \| None` | See section 6. |
| `received_time` | `TimestampValue \| None` | |
| `other_times` | `dict[str, TimestampValue]` | e.g. read, delivered, edited, if the source has them. |
| `body_text` | `str \| None` | Exact text; no trimming or Unicode normalization in the stored value. |
| `body_text_hash` | `str \| None` | SHA-256 of UTF-8 `body_text`, for matching. Normalization rules for hashing TBD (see [VALIDATION_RULES.md](VALIDATION_RULES.md)). |
| `message_kind` | `Literal["text","media","system","call","deleted_placeholder","other","unknown"]` | |
| `attachments` | `list[str]` | Artifact IDs of attachment records. |

### 4.3 Participant and identifier

`NormalizedIdentifier`: `{ "raw": str, "normalized": str | None, "scheme": str, "normalization_rule": str | None }`.

`ParticipantRef`: `{ "identifier": NormalizedIdentifier, "display_name": str | None }`.

## 5. Attachment model

| Field | Type | Description |
|---|---|---|
| `parent_message_id` | `str \| None` | Artifact ID of the message. |
| `declared_mime_type` | `str \| None` | As recorded by the source. |
| `declared_file_name` | `str \| None` | |
| `declared_size_bytes` | `int \| None` | |
| `declared_hash` | `{algorithm: str, value: str} \| None` | Hash stored by the source, if any; algorithm as stated, never assumed. |
| `local_path_as_recorded` | `str \| None` | Path string exactly as recorded in the source. |
| `resolved_file` | `EvidenceFileRef \| None` | Linked evidence file if found in the manifest. |
| `resolved_file_sha256` | `str \| None` | Computed by Corrobora Verify. |
| `availability` | `Literal["present","missing","not_checked"]` | |

## 6. Timestamp representation

`TimestampValue`:

| Field | Type | Description |
|---|---|---|
| `raw_value` | `str` | Exact source value as text (avoids float/int loss). |
| `raw_type` | `Literal["integer","real","text","blob","null"]` | Storage type in source. |
| `encoding` | `str` | Declared encoding, e.g. `unix_epoch_ms`, `unix_epoch_s`, `apple_absolute_s`, `iso8601`, `tool_display_string`. |
| `encoding_basis` | `str` | Why this encoding was chosen (verified finding ID, tool documentation, user config). |
| `utc` | `datetime \| None` | Normalized UTC value, if conversion was possible. |
| `precision` | `Literal["s","ms","us","ns","unknown"]` | |
| `source_timezone` | `str \| None` | Stated zone, or `null` if none. |
| `timezone_assumption` | `str \| None` | Any assumption made, stated explicitly. |
| `conversion_rule` | `str` | Identifier of the conversion function and version. |

Note: commonly cited encodings for WhatsApp data (for example Unix epoch milliseconds on Android, and Apple absolute time on iOS) are **hypotheses** for this project until verified on our own datasets (HYP-002 in [RESEARCH_LOG.md](../research/RESEARCH_LOG.md)).

## 7. Evidence provenance models

### 7.1 Evidence manifest entry

| Field | Type |
|---|---|
| `evidence_id` | `str` |
| `original_path` | `str` |
| `size_bytes` | `int` |
| `sha256` | `str` |
| `fs_times` | `{created, modified, accessed, changed}` each `datetime \| None` with `basis` |
| `role` | `Literal["primary_db","wal","shm","journal","media","tool_report","other"]` |
| `related_to` | `str \| None` (e.g. WAL → main DB) |
| `reference_copy` | `{path, sha256, verified_at, verified: bool}` |
| `analysis_copies` | `list[{copy_id, path, sha256_before, sha256_after, open_mode, changes: list[str]}]` |
| `acquired_with_main` | `{value: Literal["yes","no","unknown"], basis: str \| None}`, required when `role` is `wal`. `basis` must be non-empty when `value` is `yes` or `no`; it may be `null` only when `value` is `unknown` (DEC-A-021). |
| `acquisition_notes` | `str \| None` |

### 7.2 ProvenanceRef

| Field | Type | Description |
|---|---|---|
| `evidence_id` | `str` | Manifest entry. |
| `location` | `dict` | e.g. `{"table": ..., "column": ..., "rowid": ...}` for SQLite or `{"row": ..., "field": ...}` for reports. |
| `query_id` | `str \| None` | Points to the executed query record. |
| `extraction_method` | `Literal["sql_query","report_parse","wal_frame","free_page","derived","other"]` | |
| `derived_from` | `list[str]` | Other artifact IDs, for reconstructed/derived values. |
| `ledger_entry` | `str` | Provenance ledger sequence number. |

### 7.3 Executed query record

`{ query_id, plugin_id, plugin_version, sql_text, parameters, evidence_id, analysis_copy_id, open_mode, sqlite_version, executed_at, row_count, result_sha256 }`.

## 8. Discrepancy model

| Field | Type | Description |
|---|---|---|
| `discrepancy_id` | `str` | |
| `discrepancy_type` | `Literal["missing_in_source","extra_in_source","duplicate","possible_duplicate","timestamp_mismatch","content_mismatch","attribute_mismatch","count_mismatch","state_mismatch","ambiguous_match"]` | Detection rules in [VALIDATION_RULES.md](VALIDATION_RULES.md). |
| `subjects` | `list[str]` | Artifact IDs involved. |
| `sources_compared` | `list[str]` | Source IDs. |
| `field` | `str \| None` | Field that differs. |
| `values` | `dict[str, Any]` | Each source's value, keyed by source ID. |
| `delta` | `dict \| None` | e.g. `{"seconds": 3600}` for timestamps. |
| `candidate_explanations` | `list[Explanation]` | Each labelled `verified` or `hypothesis`. |

## 9. Validation result model

| Field | Type | Description |
|---|---|---|
| `result_id` | `str` | |
| `subject` | `ValidationSubject` | What was validated (a record, a field, a count). |
| `classification` | `Literal["Validated","Partially Validated","Discrepancy Detected","Contradicted by Evidence","Unable to Validate"]` | Defined in [VALIDATION_RULES.md](VALIDATION_RULES.md#2-validation-classifications). |
| `evidence` | `list[ProvenanceRef]` | Required, non-empty (except where `Unable to Validate` explains why none exists). |
| `explanation` | `str` | Required. |
| `limitations` | `list[str]` | Required, non-empty. |
| `discrepancies` | `list[str]` | Discrepancy IDs. |
| `rule_ids` | `list[str]` | Validation rules applied. |
| `manual_review` | `{required: bool, reason: str \| None, status: Literal["pending","reviewed","not_required"], reviewer_notes: str \| None}` | |
| `finding_status` | `Literal["verified","hypothesis"]` | |

No confidence score field exists by design (DEC-A-007).

A report containing a `Validated` result also carries the standard definition from [VALIDATION_RULES.md](VALIDATION_RULES.md#23-meaning-of-validated) (FR-055).

## 10. Illustrative JSON examples (synthetic)

### 10.1 Message artifact from evidence

```json
{
  "artifact_id": "art-7f3c2a",
  "artifact_type": "message",
  "source": {
    "source_kind": "evidence",
    "source_id": "ev-0001",
    "producer": "example-app-plugin",
    "producer_version": "0.0.0-example"
  },
  "recovery_location": "live_table",
  "record_state": "active",
  "record_state_basis": "Read from live table content of an analysis copy",
  "wal_dependent": false,
  "provenance": [
    {
      "evidence_id": "ev-0001",
      "location": {"table": "example_messages", "column": "*", "rowid": 42},
      "query_id": "q-0003",
      "extraction_method": "sql_query",
      "derived_from": [],
      "ledger_entry": "000118"
    }
  ],
  "raw": {"id": 42, "chat": 7, "ts": "1767225600000", "txt": "Synthetic test message 001"},
  "conversation_key": {"raw": "7", "normalized": "conv-7", "scheme": "example-local-id", "normalization_rule": "example-v0"},
  "direction": "outgoing",
  "sent_time": {
    "raw_value": "1767225600000",
    "raw_type": "integer",
    "encoding": "unix_epoch_ms",
    "encoding_basis": "Synthetic example; not a verified finding",
    "utc": "2026-01-01T00:00:00Z",
    "precision": "ms",
    "source_timezone": null,
    "timezone_assumption": null,
    "conversion_rule": "unix_epoch_ms@1"
  },
  "body_text": "Synthetic test message 001",
  "message_kind": "text",
  "attachments": [],
  "extensions": {}
}
```

The table name `example_messages` and its columns are deliberately fictitious.

### 10.2 Validation result

```json
{
  "result_id": "vr-0019",
  "subject": {"kind": "record", "artifact_ids": ["art-7f3c2a", "art-tool-a-0042"]},
  "classification": "Discrepancy Detected",
  "evidence": [
    {"evidence_id": "ev-0001", "location": {"table": "example_messages", "rowid": 42}, "query_id": "q-0003", "extraction_method": "sql_query", "derived_from": [], "ledger_entry": "000118"},
    {"evidence_id": "rep-0002", "location": {"row": 17, "field": "Timestamp"}, "query_id": null, "extraction_method": "report_parse", "derived_from": [], "ledger_entry": "000131"}
  ],
  "explanation": "Records matched on conversation, direction, sender and content hash, with one candidate on each side. The tool report time differs from the evidence-derived UTC time by exactly +3600 seconds.",
  "limitations": [
    "The tool report does not state the time zone of its displayed timestamps.",
    "A whole-hour offset is consistent with, but does not prove, a time zone display difference."
  ],
  "discrepancies": ["dis-0007"],
  "rule_ids": ["VR-MATCH-03", "VR-TIME-02"],
  "manual_review": {"required": true, "reason": "Cause of offset is a hypothesis", "status": "pending", "reviewer_notes": null},
  "finding_status": "hypothesis"
}
```

## 11. Open questions

- TBD: Deterministic `artifact_id` derivation.
- TBD: Text normalization for `body_text_hash` (Unicode normalization form, whitespace).
- TBD: Phone number normalization scheme and whether to depend on an external library (license review).
- TBD: Report JSON Schema versioning policy.
