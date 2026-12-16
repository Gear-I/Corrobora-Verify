# Research Methodology

| Field | Value |
|---|---|
| Document version | 0.2.0 |
| Status | Draft — **Proposed** methodology |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [FORENSIC_PRINCIPLES.md](FORENSIC_PRINCIPLES.md) · [RESEARCH_LOG.md](../research/RESEARCH_LOG.md) · [TESTING_STRATEGY.md](TESTING_STRATEGY.md) · [SUPPORTED_TOOLS.md](SUPPORTED_TOOLS.md) |

## 1. Purpose

This document defines how Corrobora Verify carries out research so that results are reproducible and defensible. It covers how to plan and run work. Results are recorded in [RESEARCH_LOG.md](../research/RESEARCH_LOG.md).

The project instructions require these steps before any application-specific functionality is implemented:

1. Review existing research and tools.
2. Identify potential overlap with existing projects.
3. Verify database schemas against authorized datasets.
4. Document sources and references.
5. Identify limitations and unsupported scenarios.
6. Develop controlled experiments.
7. Establish ground truth.
8. Validate results independently.

Sections 2–8 describe each.

## 2. Literature review methodology

### 2.1 Sources

- Peer-reviewed journals and conference proceedings in digital forensics.
- Practitioner publications (for example *DFIR Review*) and technical blogs by named authors.
- Tool documentation, source code and changelogs (for open-source tools).
- Forensic tool validation programmes and standards bodies (specific bodies TBD in the review).
- Prior theses and dissertations.

### 2.2 Process

1. Define search terms (e.g. "WhatsApp forensic", "msgstore", "ChatStorage", "SQLite WAL forensic", "forensic tool validation", "tool discrepancy").
2. Record each source in the literature tracking table in [RESEARCH_LOG.md](../research/RESEARCH_LOG.md#3-literature-review-tracking).
3. For each source, note: claim made, application/OS versions covered, dataset used, whether results are reproducible, and relevance.
4. **Classify every claim taken from literature as a hypothesis** for this project until reproduced on our own authorized or synthetic data.
5. Track version drift: application schemas change over time, so a claim tied to an old version is not assumed to hold for a newer one.

### 2.3 Overlap analysis

For each existing project or tool identified, record: purpose, license, activity, whether it compares tool outputs, whether it validates against raw evidence, and how Corrobora Verify would differ or integrate. Outcome feeds a go/no-go or scope decision at milestone M0.

## 3. Controlled forensic experiments

Every experiment follows a written protocol **before** it is run.

### 3.1 Experiment protocol template

| Section | Content |
|---|---|
| ID | `EXP-NNN` |
| Research question | Links to an `RQ-NNN` in the research log |
| Hypothesis | Specific, falsifiable statement |
| Environment | Device model, OS version, app version, tool versions, host OS |
| Dataset | Dataset ID and hash; authorization or synthetic status |
| Procedure | Numbered steps precise enough for another person to repeat |
| Expected observations | What would support or refute the hypothesis |
| Controls | Baseline state; variables held constant |
| Data captured | Files acquired, hashes, screenshots, logs |
| Results | Observations, raw outputs |
| Conclusion | Supported / refuted / inconclusive, with limitations |
| Reproduction | Who reproduced it and with what result |

### 3.2 Experiment rules

- Change one variable at a time where practical.
- Record exact versions of everything.
- Hash all acquired artifacts immediately.
- Keep raw outputs; never only summaries.
- Report negative and inconclusive results.

## 4. Synthetic dataset generation

### 4.1 Approaches under consideration (Proposed)

| Approach | Description | Trade-offs |
|---|---|---|
| **A. Scripted real-app activity** | Real application on test devices with test accounts; scripted conversations following a written script. | Most realistic; requires devices, accounts and acquisition capability; slow. |
| **B. Database fabrication** | Generate SQLite files that mimic a schema. | Fast and reproducible; **only valid once the schema is verified**, and risks testing against our own assumptions. Must be labelled clearly as fabricated. |
| **C. Mutation of verified datasets** | Start from an Approach A dataset; apply controlled deletions/edits through the app itself. | Good for deleted-record research; still needs Approach A first. |
| **D. Tool-report fabrication** | Hand-craft tool reports for adapter unit tests. | Only for adapter parsing tests; never as evidence of tool behaviour. |

Approach A is the reference for any claim about real application or tool behaviour. Approaches B and D are only for unit testing framework code.

### 4.2 Dataset requirements

- No personal data of real people. Use dedicated test accounts and fictional names.
- Phone numbers: numbers reserved for testing or fiction in fabricated data; only project-controlled numbers in scripted real-app data, recorded in the datasheet (DEC-A-016).
- Conversation scripts are written in advance and versioned; they form the basis of ground truth.
- Each dataset has a datasheet: ID, creation method, devices, versions, dates, script, acquisition method, file hashes, known limitations, license.
- TBD: Legal and terms-of-service review for creating test accounts and acquiring data from them.

## 5. Ground-truth establishment

Ground truth is the independently known, correct set of events against which outputs are judged.

- **Primary source:** the conversation script plus a contemporaneous action log (who sent what, when, from which device, including deletions and edits).
- **Time reference:** device clocks synchronised to a recorded reference before the session; drift recorded before and after.
- **Secondary confirmation:** screenshots or screen recordings of the app during the session.
- Ground truth is recorded in a machine-readable file (format defined with the corpus; see [TESTING_STRATEGY.md](TESTING_STRATEGY.md#5-ground-truth-validation)).
- Where the database cannot reflect an event (for example, a message deleted before it was ever written to disk), that limitation is recorded rather than adjusting ground truth.
- Ground truth is never derived from a forensic tool's output.

## 6. Cross-tool validation methodology

1. Acquire the dataset once; hash it.
2. Run each tool, with recorded version and settings, against identical hashed copies.
3. Export reports in each tool's documented format; hash each report.
4. Compare each tool's output against ground truth, and against each other, using [VALIDATION_RULES.md](VALIDATION_RULES.md).
5. For every difference, query the underlying evidence directly to find the cause.
6. Record outcomes as verified findings only when the cause is demonstrated; otherwise as hypotheses.
7. Share tool-specific findings with the tool developer before publication where feasible (see [FORENSIC_PRINCIPLES.md](FORENSIC_PRINCIPLES.md#7-research-ethics)).

Commercial tools: whether their outputs may be studied, published or redistributed depends on their license terms — TBD per tool.

## 7. Independent reproduction

- A finding is **verified** once it has been reproduced from the written protocol. From milestone M4, at least one reproduction must be by someone who did not run the original experiment (DEC-A-019). An experiment's own protocol may require this earlier.
- Reproducers record environment differences and results in the research log.
- A failed reproduction downgrades a finding to hypothesis until resolved.

## 8. Research documentation standards

- Every research item has an ID: `RQ` (question), `LIT` (literature), `EXP` (experiment), `VF` (verified finding), `HYP` (hypothesis), `DS` (dataset).
- References use a consistent citation style (TBD: APA or IEEE) with access dates for web sources.
- Claims in any project document that depend on research cite the relevant `VF` or `HYP` ID.
- Write-ups for significant experiments live in `docs/research/` (see [ARCHITECTURE.md](ARCHITECTURE.md#8-proposed-repository-structure)).
- Language is precise: "observed in app version X on OS Y" rather than "WhatsApp does".
