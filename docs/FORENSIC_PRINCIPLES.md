# Forensic Principles

| Field | Value |
|---|---|
| Document version | 0.3.0 |
| Status | Draft — principles derived from project instructions are **Mandated (PI)**; elaborations are **Proposed** unless a decision is cited |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [REQUIREMENTS.md](REQUIREMENTS.md#4-forensic-integrity-requirements) · [VALIDATION_RULES.md](VALIDATION_RULES.md) · [RESEARCH_METHODOLOGY.md](RESEARCH_METHODOLOGY.md) · [CONTRIBUTING.md](../CONTRIBUTING.md) |

This document is the single source of truth for the forensic rules that govern Corrobora Verify. Every component, contribution, dataset and report must follow it. Where code and this document disagree, this document wins and the code is a defect.

## 1. Evidence preservation

**Principle:** Original evidence is never modified.

- Original evidence is treated as read-only at all times. No component opens original evidence with write access.
- The framework uses three tiers (DEC-A-008):
  1. **Original** — read only to hash and copy. Never opened by SQLite.
  2. **Reference copy** — verified against the original. Never opened by SQLite.
  3. **Analysis copy** — disposable, made from the reference copy. The only tier SQLite may open.
- "Working copies" in this documentation means the reference and analysis copies together.
- Working copies are stored in a case workspace separate from the originals.
- Operations that could alter a file implicitly are treated as writes. For SQLite this includes opening a database in a mode that may create or change journal/WAL files or trigger a checkpoint. *(Proposed: the exact safe-open procedure is TBD and will be established and verified in Phase 0 — see RQ-003 in [RESEARCH_LOG.md](../research/RESEARCH_LOG.md).)*
- If a step requires transforming data (for example, producing a WAL-merged view of a database), it is done on a **separate derived copy**, labelled as derived, with its own hash and a record of the transformation.

## 2. Evidence integrity and hashing

**Principle:** Every input is hashed, and every working copy is verified.

- A change to a reference copy is an integrity failure. A change to an analysis copy can be normal SQLite behaviour, but it is always logged.
- SHA-256 is the required algorithm for all evidence files, sidecar files and imported tool reports.
- Hashes are calculated at ingestion. Each copy is verified before use, and reference copies are verified again at the end of each run.
- Any mismatch in an original or reference copy, or in an analysis copy before first use, stops the run and is reported. It is never silently corrected.
- The evidence manifest records each file's path, size, SHA-256, and file system timestamps where available.
- Additional algorithms (for example MD5 or SHA-1 for compatibility with legacy case records) may be recorded alongside, but never instead of, SHA-256. *(Proposed)*

### 2.1 Matching a WAL to its database

SQLite can combine a database with a WAL from a different one and raise no error (EXP-001, fabricated data only). Therefore (DEC-A-021):

- a clean integrity check is never described as evidence that the files belong together;
- every report that uses a WAL states that the match was not established;
- the manifest records whether the two files were acquired together, and the basis. This supports the match but does not prove it.

## 3. Evidence provenance

**Principle:** Every value in a report can be traced back to exactly where it came from.

Each finding must reference:

- the source file (by manifest ID and hash);
- the table and column, or the report row and field;
- the query or parsing rule that produced it, recorded verbatim;
- the record identifier in the source (for example a row ID or primary key);
- the plugin or adapter name and version that produced it;
- whether the value is original or derived, and if derived, how.

Provenance models are defined in [DATA_MODEL.md](DATA_MODEL.md#7-evidence-provenance-models).

### 3.1 Record states

Every extracted record carries two separate statements (DEC-A-010): **where it was found** and **what that is taken to mean**. The first is an observation. The second is an interpretation and needs its own support.

Recovery locations: live table, WAL frame, free page, unused space within a page, rollback journal, other, unknown.

| Interpreted state | Meaning |
|---|---|
| Active | Present in the live database content as read. |
| Not current (cause unknown) | Found outside the live content. **Default for all recovered data.** An update, internal move, vacuum, migration or deletion could each explain it. |
| Deleted | A **verified finding** about the application's deletion behaviour supports this interpretation. |
| Reconstructed | Assembled from fragments or from multiple sources; not present as a single intact record. |
| Historical | Shown to be an earlier version of an identified record. |
| Unknown | The state cannot be determined from available evidence. |

An application may also mark a message as deleted while its row stays live. That row is Active and the marker is application data. Whether WhatsApp does this is a hypothesis to test.

How each state is detected for a given application is research to be done, not an assumption. Detection methods must be verified before a plugin assigns any state other than Active or Unknown.

## 4. Independent validation

**Principle:** Tool outputs are claims to be checked against the evidence, not facts.

- Validation queries run directly against analysis copies of the underlying evidence, independently of any tool report being checked.
- **Agreement between tools does not establish accuracy.** Tools can share the same parsing error or the same library.
- **Disagreement between tools does not establish that one is wrong.** Tools may legitimately differ in scope, definitions, or which record states they include.
- **Missing evidence is not proof of inaccuracy.** A record absent from the database may have been purged, overwritten, held in a file not provided, or never existed.
- Framework results are themselves claims. They are validated against ground truth in synthetic datasets (see [TESTING_STRATEGY.md](TESTING_STRATEGY.md)).

## 5. Reproducibility

**Principle:** Another examiner with the same inputs must be able to reach the same result.

- Matching and classification are deterministic: same inputs and configuration produce the same output.
- Reports record framework version, plugin and adapter versions, configuration, the evidence manifest and every query executed.
- Random processes, if ever needed, use recorded seeds.
- Synthetic datasets used in research are published with their generation procedure and ground truth where licensing allows.

## 6. Handling conflicting forensic findings

When sources disagree, the framework:

1. Records each source's claim separately, with its provenance. Nothing is overwritten or merged away.
2. Checks each claim against the underlying evidence where possible.
3. Classifies the outcome using the rules in [VALIDATION_RULES.md](VALIDATION_RULES.md).
4. Explains the most likely cause **only** where evidence supports it. Otherwise the cause is stated as unknown, and any candidate causes are listed as hypotheses.
5. Flags the item for manual review when the conflict cannot be resolved deterministically.

The framework never declares a "winning" tool and never hides the minority result.

## 7. Research ethics

- Use only **authorized** data (with documented permission) or **synthetic** data generated for research.
- Never upload, commit or share confidential evidence or real client data.
- Synthetic datasets must not contain personal data of real people. Use reserved or clearly fictional identifiers. Real phone numbers are allowed only if the project controls them and the datasheet records them, and they are released only after a decision on replacing identifiers (DEC-A-016). *(Identifier conventions are in [TESTING_STRATEGY.md](TESTING_STRATEGY.md#4-synthetic-forensic-corpus).)*
- Research findings are reported honestly, including negative and inconclusive results.
- Never fabricate database schemas, artifacts, tool capabilities or results.
- When a tool behaves unexpectedly, share findings with the tool's developers through responsible, constructive channels before public criticism. *(Proposed)*
- Respect the terms of use and licenses of the applications and tools studied. *(TBD: legal review of reverse-engineering scope per jurisdiction.)*

## 8. Limitations and uncertainty

- Every classification states its limitations (FR-044).
- Reports distinguish **verified findings** (backed by a reproducible experiment) from **hypotheses** (plausible, not yet confirmed).
- Uncertainty is expressed in words with evidence, not numerical confidence scores, until a scientifically defensible method is approved (see DEC-A-007 in [DECISIONS.md](DECISIONS.md)).
- Coverage limits are stated explicitly: which application versions, schema variants, tool versions and record states were tested.
- Anything not tested is reported as "not yet validated", never as supported.

## 9. Quick checklist for any finding

- [ ] Source file, table/field, query and record ID recorded
- [ ] Original value kept alongside any normalized value
- [ ] Recovery location recorded, and interpreted state assigned (or Unknown)
- [ ] Classification from the approved set
- [ ] Evidence, explanation and limitations present
- [ ] Verified finding vs hypothesis clearly labelled
- [ ] No reliance on tool agreement as proof
