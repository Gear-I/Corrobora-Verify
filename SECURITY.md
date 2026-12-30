# Security Policy

| Field | Value |
|---|---|
| Document version | 0.2.0 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-29 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [REQUIREMENTS.md](docs/REQUIREMENTS.md#31-security-requirements) · [CONTRIBUTING.md](CONTRIBUTING.md) · [DECISIONS.md](docs/DECISIONS.md) |

## Current state

No software has been released, so no version is supported. The repository contains documents and research scripts. Reports about those scripts or the proposed design are welcome.

## Reporting a problem

Please do not describe a vulnerability or a data leak in a public issue, discussion or pull request.

Use GitHub's private reporting: open the repository's **Security** tab and choose **Report a vulnerability**. If that option is not shown, open a public issue that asks for a private contact and says nothing else about the problem.

**Never attach real evidence, client data or personal data**, even in a private report. Reproduce the problem with a fabricated file, or describe its structure.

Please include:

- the file or document affected, and the commit;
- what could happen, and how to reproduce it;
- your operating system, and Python and SQLite versions, if relevant.

Response times: TBD, with the governance model (DEC-O-007).

## What counts

Evidence files and tool reports are untrusted input (DEC-A-022). Examples of problems to report:

- a crafted file that runs code, writes outside the workspace or changes original evidence;
- report output that runs a formula or script when opened;
- evidence content sent over a network or written to logs;
- real evidence or personal data in this repository or its history.

A wrong or misleading forensic result is also serious. Report it as a normal issue, using a public test image, unless it exposes a vulnerability.
