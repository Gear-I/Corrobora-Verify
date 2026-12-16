# Architecture

| Field | Value |
|---|---|
| Document version | 0.3.0 |
| Status | Draft — **Proposed** architecture; not yet approved. Mandated and approved items are marked and recorded in [DECISIONS.md](DECISIONS.md). |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [REQUIREMENTS.md](REQUIREMENTS.md) · [DATA_MODEL.md](DATA_MODEL.md) · [VALIDATION_RULES.md](VALIDATION_RULES.md) · [SUPPORTED_TOOLS.md](SUPPORTED_TOOLS.md) · [DECISIONS.md](DECISIONS.md) |

> This is a design proposal for review. No code exists. Major elements require maintainer approval before implementation, per the development workflow in [CLAUDE.md](../CLAUDE.md).

## 1. Architectural goals

1. **Application independence.** The core knows nothing about WhatsApp; application knowledge lives in plugins.
2. **Tool independence.** The core knows nothing about any specific tool's report format; that knowledge lives in adapters.
3. **Forensic integrity by construction.** Only one component touches original evidence, and it only reads.
4. **Determinism.** The pipeline is a sequence of pure, recorded steps.
5. **Traceability.** Every value carries provenance from ingestion to report.
6. **Extensibility.** New applications and tools are added without changing the core.

## 2. System overview

```mermaid
flowchart LR
    subgraph Inputs
        EV[(Original evidence<br/>read-only)]
        TR[[Tool reports]]
    end

    subgraph Core["Corrobora Verify core"]
        ING[Evidence ingestion<br/>& hashing]
        WS[(Case workspace<br/>reference + analysis copies)]
        SD[Schema detection]
        NORM[Normalization<br/>incl. timestamps]
        MATCH[Deterministic<br/>record matching]
        IVQ[Independent<br/>validation queries]
        CLS[Discrepancy<br/>classification]
        REP[Reporting]
        PROV[(Provenance<br/>ledger)]
    end

    subgraph Extensions
        AP[Application plugins<br/>e.g. WhatsApp Android / iOS]
        TA[Tool adapters<br/>e.g. ALEAPP, iLEAPP, CSV/JSON]
    end

    EV --> ING --> WS
    WS --> SD --> AP
    AP --> NORM
    TR --> TA --> NORM
    NORM --> MATCH --> CLS
    WS --> IVQ --> CLS
    AP -. supplies queries .-> IVQ
    CLS --> REP
    ING -.-> PROV
    NORM -.-> PROV
    IVQ -.-> PROV
    CLS -.-> PROV
    PROV --> REP
    REP --> OUT[[JSON / CSV / HTML reports]]
```

## 3. Component responsibilities

| Component | Responsibility | Must not |
|---|---|---|
| **CLI** (Typer, Rich) | Parse commands, load configuration, invoke the pipeline, display progress. | Contain forensic logic. |
| **Case manager** | Create and open case workspaces; hold the case configuration and manifest. | Write outside the workspace. |
| **Evidence ingestion** | Register sources, hash originals, create and verify reference copies, create disposable analysis copies, keep sidecar files together (DEC-A-008). | Open originals with write access. Let SQLite open an original or a reference copy. |
| **Provenance ledger** | Append-only record of every step, input hash, query and output. | Allow edits or deletions of prior entries. |
| **Schema detection** | Read SQLite catalogues of analysis copies; compute schema fingerprints; ask plugins for matches. | Guess a plugin when no signature matches. |
| **Application plugins** | Recognise schema variants; extract records into the normalized model; supply validation queries; record recovery locations; assign record states. | Open files directly; claim unverified schema support. |
| **Tool adapters** | Parse a tool's report into the normalized model; record tool and format version. | Silently accept unvalidated formats. |
| **Normalization** | Convert timestamps and identifiers to canonical forms while keeping originals. | Discard raw values. |
| **Matching engine** | Pair records across sources using deterministic rules; detect ambiguity. | Resolve ambiguity by arbitrary choice. |
| **Independent validation** | Execute plugin-supplied, read-only queries against analysis copies; capture results and query text. | Rely on any tool report. |
| **Classification engine** | Apply [VALIDATION_RULES.md](VALIDATION_RULES.md) to produce classifications with evidence, explanation and limitations. | Emit numerical confidence scores. |
| **Reporting** | Render JSON (canonical), CSV and HTML from the result model. | Add conclusions not present in the result model. |

## 4. Application plugin architecture

The plugin and adapter interfaces are internal until a second schema uses them (DEC-A-028).

### 4.1 Plugin contract (Proposed)

A plugin is a Python package that exposes an object implementing an `ApplicationPlugin` protocol. Indicative interface (illustrative, not final):

```python
class ApplicationPlugin(Protocol):
    plugin_id: str            # e.g. "whatsapp-android"
    plugin_version: str       # semantic version
    api_version: str          # core plugin API version it targets

    def schema_signatures(self) -> list[SchemaSignature]: ...
    def match_schema(self, fingerprint: SchemaFingerprint) -> SchemaMatch | None: ...
    def extract(self, db: ReadOnlyDatabase, match: SchemaMatch) -> Iterator[NormalizedArtifact]: ...
    def validation_queries(self, match: SchemaMatch) -> list[ValidationQuery]: ...
    def known_limitations(self, match: SchemaMatch) -> list[Limitation]: ...
```

### 4.2 Rules

- Each schema signature must reference a verified finding ID from [RESEARCH_LOG.md](../research/RESEARCH_LOG.md). A signature without one is rejected by the plugin loader in strict mode (default).
- Plugins receive a **read-only database handle** from the core, never a file path to open themselves. *(Proposed; see DEC-P-003.)*
- Validation queries are declared as data (SQL text plus metadata) so the core can log them verbatim and confirm they are read-only.
- Discovery mechanism: Python entry points *(Proposed; see DEC-P-002)*.

```mermaid
classDiagram
    class ApplicationPlugin {
        <<protocol>>
        plugin_id
        plugin_version
        api_version
        schema_signatures()
        match_schema(fingerprint)
        extract(db, match)
        validation_queries(match)
        known_limitations(match)
    }
    class SchemaSignature {
        signature_id
        required_tables
        required_columns
        verified_finding_ref
    }
    class ValidationQuery {
        query_id
        sql_text
        purpose
        expected_result_shape
    }
    ApplicationPlugin --> SchemaSignature
    ApplicationPlugin --> ValidationQuery
```

## 5. Forensic tool adapter architecture

### 5.1 Adapter contract (Proposed)

```python
class ToolAdapter(Protocol):
    adapter_id: str              # e.g. "aleapp"
    adapter_version: str
    api_version: str

    def detect(self, report_path: Path) -> AdapterMatch | None: ...
    def validated_formats(self) -> list[ReportFormatSpec]: ...
    def parse(self, report: ReadOnlyFile, match: AdapterMatch) -> Iterator[NormalizedArtifact]: ...
```

### 5.2 Rules

- `validated_formats()` lists tool versions and report formats tested against a ground-truth dataset; status for each tool lives in [SUPPORTED_TOOLS.md](SUPPORTED_TOOLS.md).
- Parsing an unlisted format requires an explicit CLI flag; every resulting record is tagged `adapter_validation_status = "unvalidated"`.
- Adapters never infer data the report does not contain (for example, they do not guess a time zone the report does not state).
- The generic CSV/JSON adapter takes a user mapping file; the mapping is hashed and recorded in provenance.

## 6. Data flow

```mermaid
sequenceDiagram
    actor Examiner
    participant CLI
    participant Ingest as Evidence ingestion
    participant WS as Case workspace
    participant Plugin as App plugin
    participant Adapter as Tool adapter
    participant Match as Matching engine
    participant Val as Independent validation
    participant Cls as Classification
    participant Rep as Reporting

    Examiner->>CLI: case create / ingest
    CLI->>Ingest: register sources
    Ingest->>Ingest: SHA-256 originals
    Ingest->>WS: create reference copies
    Ingest->>WS: verify reference hashes
    Ingest->>WS: create and verify analysis copies
    Examiner->>CLI: import tool reports
    CLI->>Adapter: parse reports
    Adapter-->>Match: normalized tool records
    Examiner->>CLI: validate
    CLI->>Plugin: detect schema + extract
    Plugin-->>Match: normalized evidence records
    Match-->>Cls: matched / unmatched / ambiguous sets
    Plugin->>Val: declare validation queries
    Val->>WS: execute read-only queries
    Val-->>Cls: query results + query text
    Cls-->>Rep: classifications with evidence
    Rep->>WS: re-verify reference hashes, log analysis-copy changes
    Rep-->>Examiner: JSON / CSV / HTML
```

## 7. Technology stack

| Concern | Choice | Status |
|---|---|---|
| Language | Python 3.11+ | Mandated (PI) |
| Data models / validation | Pydantic (v2 assumed; TBD) | Mandated (PI) |
| CLI | Typer | Mandated (PI) |
| Terminal output | Rich | Mandated (PI) |
| Database access | `sqlite3` (standard library) | Mandated (PI) |
| Testing | Pytest | Mandated (PI) |
| Lint / format | Ruff | Mandated (PI) |
| Type checking | Mypy | Mandated (PI) |
| CI | GitHub Actions (Windows + Linux matrix) | Mandated (PI) |
| HTML report templating | TBD (e.g. Jinja2 — license review required) | Proposed |
| Packaging / build backend | TBD | Outstanding (DEC-O-003) |
| JSON Schema publication | Generated from Pydantic models | Proposed |

Every dependency must pass license and maintenance review before adoption (NFR-006).

## 8. Proposed repository structure

```text
corrobora-verify/
├── README.md
├── LICENSE                         # MIT (DEC-A-012)
├── CLAUDE.md
├── CONTRIBUTING.md
├── SECURITY.md
├── pyproject.toml
├── docs/
│   ├── KNOWLEDGE_INDEX.md
│   ├── PROJECT_OVERVIEW.md
│   ├── REQUIREMENTS.md
│   ├── FORENSIC_PRINCIPLES.md
│   ├── ARCHITECTURE.md
│   ├── ROADMAP.md
│   ├── RESEARCH_METHODOLOGY.md
│   ├── DATA_MODEL.md
│   ├── VALIDATION_RULES.md
│   ├── TESTING_STRATEGY.md
│   ├── SUPPORTED_TOOLS.md
│   ├── DECISIONS.md
│   └── adr/                        # one file per decision record
├── research/                       # research log, reports, experiment write-ups
├── src/
│   └── corrobora_verify/
│       ├── cli/
│       ├── core/
│       │   ├── case.py
│       │   ├── ingest.py
│       │   ├── hashing.py
│       │   ├── provenance.py
│       │   ├── schema_detect.py
│       │   ├── normalize/
│       │   ├── matching/
│       │   ├── validation/
│       │   └── classify/
│       ├── models/                 # Pydantic models (DATA_MODEL.md)
│       ├── plugins/
│       │   ├── api.py              # ApplicationPlugin protocol
│       │   └── whatsapp/           # created only after Phase 0 verification
│       ├── adapters/
│       │   ├── api.py              # ToolAdapter protocol
│       │   └── generic_csv_json/
│       └── reporting/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── regression/
│   └── integrity/
├── corpus/                         # synthetic datasets + ground truth (no real data)
│   └── README.md
├── schemas/                        # published JSON Schemas for reports
└── .github/
    ├── workflows/
    ├── ISSUE_TEMPLATE/
    └── PULL_REQUEST_TEMPLATE.md
```

Note: knowledge files live in `docs/`. `CLAUDE.md`, `CONTRIBUTING.md` and `SECURITY.md` stay at the root by convention; research documents live in `research/` (DEC-A-025).

## 9. Open architectural questions

Input containers (ZIP, TAR, backups) are out of scope until Phase 4 (DEC-A-017). Recovery of deleted records is not built; results are imported (DEC-A-029).

- TBD: Case workspace storage format — plain files plus JSON, or a SQLite case database (DEC-O-002).
- TBD: How SQLite opens an analysis copy (RQ-003). Tested in [EXP-001](../research/experiments/EXP-001_RESULTS.md); it cannot detect a WAL from another database, which is accepted as a documented limit (DEC-A-021).
- TBD: Plugin sandboxing — trust model for third-party plugins.
- TBD: Streaming vs in-memory processing for large databases.
