# Corrobora Verify

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/logo-on-dark.png">
    <img src="docs/assets/logo-on-white.png" alt="Corrobora Verify logo" width="480">
  </picture>
</p>

An open-source framework that reconciles digital forensic tool reports and explains their differences. It is designed to compare the reports, independently examine the underlying evidence, classify discrepancies and provide reproducible, evidence-based explanations.

The initial focus is WhatsApp artifacts on Android and iOS. The architecture is modular so that support for more applications, forensic artifacts and forensic tools can be added later.

> **Status: Phase 0 — Research and Feasibility.**
> No software has been implemented yet. This repository holds the project's knowledge base, which is a draft awaiting review. Corrobora Verify does not support any application, database schema or forensic tool yet.

## Why

Different forensic tools run against the same evidence can report different message counts, timestamps and recovered records. Corrobora Verify aims to help examiners understand and explain those differences, so it complements existing tools rather than replacing them.

Two principles guide the project:

- Agreement between tools does not prove accuracy.
- Disagreement between tools does not prove that one is wrong.

## Documentation

Start with the [Knowledge Index](docs/KNOWLEDGE_INDEX.md).

| Document | Purpose |
|---|---|
| [Project Overview](docs/PROJECT_OVERVIEW.md) | Background, mission, scope |
| [Requirements](docs/REQUIREMENTS.md) | Functional, nonfunctional and forensic integrity requirements |
| [Forensic Principles](docs/FORENSIC_PRINCIPLES.md) | Rules every component and contribution must follow |
| [Architecture](docs/ARCHITECTURE.md) | Proposed system design |
| [Roadmap](docs/ROADMAP.md) | Phases and milestones |
| [Research Methodology](docs/RESEARCH_METHODOLOGY.md) | How research and experiments are conducted |
| [Data Model](docs/DATA_MODEL.md) | Proposed normalized models |
| [Validation Rules](docs/VALIDATION_RULES.md) | Classifications and matching rules |
| [Testing Strategy](docs/TESTING_STRATEGY.md) | Test levels and synthetic corpus |
| [Supported Tools](docs/SUPPORTED_TOOLS.md) | Proposed tool integrations (none validated) |
| [Decisions](docs/DECISIONS.md) | Architectural decision records |
| [Research Log](research/RESEARCH_LOG.md) | Research questions, hypotheses, findings |
| [Phase 0 Report](research/PHASE_0_REPORT.md) | Feasibility research, recommendation and next tasks |
| [Contributing](CONTRIBUTING.md) | How to contribute |
| [Security](SECURITY.md) | How to report a vulnerability or a data leak |

## Contributing

During Phase 0 the most useful contributions are research, peer review of the documentation, knowledge of forensic tool report formats, and dataset planning. See [CONTRIBUTING.md](CONTRIBUTING.md).

Never submit real case evidence or personal data.

## License

See [LICENSE](LICENSE).
