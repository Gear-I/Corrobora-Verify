# Contributing to Corrobora Verify

| Field | Value |
|---|---|
| Document version | 0.4.0 |
| Status | Draft — **Proposed** contribution process |
| Last updated | 2026-12-29 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [FORENSIC_PRINCIPLES.md](docs/FORENSIC_PRINCIPLES.md) · [TESTING_STRATEGY.md](docs/TESTING_STRATEGY.md) · [RESEARCH_METHODOLOGY.md](docs/RESEARCH_METHODOLOGY.md) · [ARCHITECTURE.md](docs/ARCHITECTURE.md) · [DECISIONS.md](docs/DECISIONS.md) |

Thank you for your interest. Corrobora Verify welcomes contributors at every level of experience — researchers, examiners, developers, testers, dataset builders, reviewers and writers.

## 1. Before you start

1. Read [PROJECT_OVERVIEW.md](docs/PROJECT_OVERVIEW.md) and [FORENSIC_PRINCIPLES.md](docs/FORENSIC_PRINCIPLES.md). The forensic principles are non-negotiable.
2. Check [ROADMAP.md](docs/ROADMAP.md) for the current phase. **During Phase 0, the most valuable contributions are research, peer review of these documents, tool-format knowledge, and dataset planning.** Product code is not being accepted until Phase 1 begins.
3. Look for open issues; comment before starting larger work so effort is not duplicated.

The project is licensed under MIT (DEC-A-012 in [DECISIONS.md](docs/DECISIONS.md)).

### Signing off your work

Every commit in a contribution needs a sign-off line (DEC-A-018). It certifies that you have the right to submit the work under the project's licence, as set out in the [Developer Certificate of Origin 1.1](https://developercertificate.org/). Git adds the line for you:

```bash
git commit -s
```

The line contains your name and email address, and both become public. You can use an email alias. Only you can sign off your own work.

TBD: Code of conduct (proposal: adopt a widely used community code of conduct), communication channels and governance (DEC-O-007).

## 2. Ways to contribute

| Area | Examples |
|---|---|
| Research | Literature summaries, experiment protocols, reproduction of findings |
| Datasets | Public test images by link and SHA-256, ground-truth files, datasheets |
| Tool knowledge | Report format documentation for a tool you use |
| Code | Core features, adapters, plugins (from Phase 1) |
| Testing | Cross-platform runs, regression cases, edge cases |
| Peer review | Reviewing PRs, methodology and findings |
| Documentation | Tutorials, clarifications, translations |

## 3. Development environment (Proposed, from Phase 1)

- Python 3.11 or later.
- Windows or Linux.
- Git.
- Create a virtual environment and install development dependencies (exact command TBD once the build backend is chosen, DEC-O-003).
- Tools: Ruff (lint and format), Mypy (types), Pytest (tests). Pre-commit hooks: Proposed.

Do not install software on shared or evidence-handling machines without the owner's permission.

## 4. Coding standards

- Type hints on all public functions; Mypy must pass.
- Ruff must pass with the repository configuration.
- Pydantic models for all data crossing component boundaries.
- No component other than evidence ingestion touches original evidence paths.
- No network access in analysis code.
- Docstrings on public APIs explaining forensic assumptions.
- Prefer clarity over cleverness; small, testable functions.
- Every new dependency: state its license, maintenance status and why it is needed in the PR.

## 5. Research contributions

- Follow [RESEARCH_METHODOLOGY.md](docs/RESEARCH_METHODOLOGY.md).
- Submit a research issue describing the question (`RQ`), then a protocol (`EXP`) before running experiments where possible.
- Clearly label every claim as **verified finding** (with reproducible protocol and results) or **hypothesis**.
- Cite sources. Never present unverified claims, including from literature or vendor material, as verified.
- Negative and inconclusive results are welcome.

## 6. Dataset contributions

- **Public test images only** (DEC-A-031), named by link and SHA-256. No synthetic data. Never submit real case evidence, client data or data about real people.
- Include a datasheet: source link, SHA-256, license or terms, devices, OS and app versions as far as documented, and limitations. Add the ground truth and where it comes from, or say that there is none.
- State the license or terms of the image. Do not submit the image or files from it.
- Large files: storage approach TBD; open an issue first.
- Maintainers may decline datasets that cannot be shown to be free of personal data.

## 7. Plugin and adapter development

- The plugin and adapter interfaces are internal until a second schema uses them, and may change without notice (DEC-A-028). Develop plugins inside this repository, and open an issue first.
- Implement the protocols in [ARCHITECTURE.md](docs/ARCHITECTURE.md#4-application-plugin-architecture).
- Each schema signature or report format must reference a verified finding and a corpus dataset.
- Include `known_limitations()` content.
- Unvalidated plugins/adapters may be merged only as **Prototype** status and must mark outputs "unvalidated".
- Update [SUPPORTED_TOOLS.md](docs/SUPPORTED_TOOLS.md) status accordingly.

## 8. Pull request requirements

Every PR must:

- [ ] Have a `Signed-off-by` line on every commit (DEC-A-018).
- [ ] Reference an issue.
- [ ] Describe the change, assumptions and limitations.
- [ ] For major architectural changes: link an approved decision in [DECISIONS.md](docs/DECISIONS.md).
- [ ] Confirm no real evidence or personal data is included.

A PR that changes **documentation or research** must also:

- [ ] Have working links.
- [ ] Bump the version and date of every changed document that carries them.
- [ ] Label verified findings and hypotheses, and cite sources.
- [ ] Leave no contradiction with the [owning document](docs/KNOWLEDGE_INDEX.md#single-sources-of-truth).

A PR that changes **code** must also:

- [ ] Identify affected components.
- [ ] Include tests (unit, and integration where relevant).
- [ ] Pass CI on Windows and Linux, once CI exists (DEC-A-024). Until then, say which checks were run by hand, and where.
- [ ] Update documentation affected by the change.
- [ ] Justify any golden-report change.

A PR that changes both follows both lists.

At least one maintainer review is required; forensic-logic changes need a reviewer with forensic expertise (policy TBD).

## 9. Testing and documentation requirements

- See [TESTING_STRATEGY.md](docs/TESTING_STRATEGY.md). New `VR-` rules need positive and negative tests.
- Behaviour changes must update the relevant knowledge document in the same PR.
- Research-dependent code must cite the `VF-` finding it relies on.

## 10. Responsible handling of forensic data

- Never upload confidential evidence to the repository, issues, discussions, CI logs or third-party services (including AI assistants).
- When reporting a bug found in casework, reproduce it with a public test image and name the image. If that is not possible, describe the bug without sharing data.
- Strip or replace identifiers in logs and screenshots.
- Report suspected data leaks to maintainers privately, as described in [SECURITY.md](SECURITY.md).
- Follow your jurisdiction's laws and your organisation's policies on evidence handling.

## 11. Issue templates (Proposed)

| Template | Use |
|---|---|
| Bug report | Defects, reproduced on a public test image if possible |
| Research question | New `RQ` |
| Experiment protocol | New `EXP` |
| Validation report | Independent reproduction results (findings only, no data) |
| New tool integration | Propose a tool adapter |
| New application plugin | Propose an application |
| Documentation | Corrections and improvements |
