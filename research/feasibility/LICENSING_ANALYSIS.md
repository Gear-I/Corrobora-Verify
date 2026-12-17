# Licensing Analysis

| Field | Value |
|---|---|
| Document version | 0.3.0 |
| Status | Draft — for review and approval |
| Last updated | 2026-12-16 |
| Project phase | Phase 0: Research and Feasibility |
| Related | [EXISTING_TOOLS_ANALYSIS.md](../tools/EXISTING_TOOLS_ANALYSIS.md) · [DECISIONS.md](../../docs/DECISIONS.md) |

**This is not legal advice.** It records what licence files and terms say, as read on 2026-12-16. Items marked "legal review" need a qualified person.

## 1. The project's own licence

**Decided: MIT** (DEC-A-012, 2026-12-16). The repository has had an MIT `LICENSE` file since its initial commit (`665e122`). The options considered were:

| Option | For | Against |
|---|---|---|
| MIT (current) | Simple; same as ALEAPP and iLEAPP | No explicit patent grant |
| Apache-2.0 | Explicit patent grant; same as Autopsy and Crush | Slightly more notice obligations |
| GPL-3.0 | Keeps derivatives open | Permissively licensed projects could not adopt the code under their own terms |

MIT lets code move to and from the LEAPP projects, with notices kept.

## 2. Tool licences

| Project | Licence | Read its output | Run as separate program | Copy or bundle code |
|---|---|---|---|---|
| ALEAPP, iLEAPP, sqlite-wal | MIT | Yes | Yes | Yes, keep notice |
| WAInsight, WhatsApp-Chat-Exporter, chat4n6, WhatsApp Viewer, ADARE, ForensicWace | MIT | Yes | Yes | Yes, keep notice |
| Autopsy, Crush, FQLite, AutoDFBench, CASE | Apache-2.0 | Yes | Yes | Yes, keep notices |
| sqlite-dissect | Custom DC3 licence, MIT-style wording | Yes | Yes | Probably; confirm text |
| DB Browser for SQLite | MPL-2.0 or GPL-3.0+ | Yes | Yes | Avoid |
| Puma | EUPL-1.2 (copyleft) | Yes | Yes | Avoid; legal review |
| whapa, wa-crypt-tools | GPL-3.0 | Yes | Yes | **No**, if the project stays permissive |
| bring2lite | CC BY-NC per README; no licence file | Unclear | Non-commercial only | **No** |
| DEX-forensics | Licence not recognised by GitHub | — | — | Do not copy until read |
| resilience-dataset, Thesis_Synthetic_Corpus_2026, android-instant-messaging-apps-forensic | None found | — | — | **No**; ask the authors |

Notes:

- No licence means no permission to reuse, even on a public repository.
- "Read its output" rests on the general position that a tool's licence does not normally cover the user's output. Templates or scripts embedded in HTML reports may be an exception.
- A CC BY-NC restriction could affect private-sector examiners, so it should not reach users through this project.
- Reading code to learn **facts** differs from copying **expression**. Record the source when a query or mapping is informed by another project.

## 3. Commercial tools

No end-user licence agreement was obtained. Open questions (RQ-008) for each product:

1. May results be compared with other tools and published?
2. May a report format be parsed by third-party software?
3. May sample reports be shared, even when built from synthetic data?

Until answered: no commercial adapters, no published comparisons and no vendor samples in the repository. Users can still use the generic CSV and JSON route with their own exports, under their own agreements.

## 4. WhatsApp terms

The [Terms of Service](https://www.whatsapp.com/legal/terms-of-service) (US/global version, effective 4 January 2021) restrict reverse engineering, automated or unauthorized account creation and automated messaging, and require a current mobile number. Regional terms may differ.

| Activity | View |
|---|---|
| Building fabricated databases | No WhatsApp account or software involved; lowest risk |
| Examining public images | Terms risk appears low; image terms and privacy still apply |
| Typing messages by hand on owned test devices | Lower risk |
| Driving WhatsApp with automation such as Puma | **Legal review before use** |
| Decompiling the app | Not needed and not proposed |

Other groups' use of automation, including NFI's, does not establish that this project may do the same.

## 5. Datasets and privacy

Digital Corpora states CC0 for its original content, with exceptions. Josh Hickman states in release posts that the images are freely available for training, education, testing or research; that is a permission, not a formal licence. No terms specific to the Cellebrite CTF images were found. Permission to download does not imply permission to republish. See the [dataset inventory](../datasets/DATASET_INVENTORY.md#4-where-they-are-hosted).

## 6. Actions

| # | Action | Owner | Priority |
|---|---|---|---|
| 1 | Confirm the MIT licence and align the documents | Maintainer | Done 2026-12-16 |
| 2 | Choose sign-off method for contributions | Maintainer | Done 2026-12-16: DCO (DEC-A-018) |
| 3 | Legal review of scripted WhatsApp activity | Maintainer with adviser | Before class B data |
| 4 | Confirm terms for the first public image | Researcher | Done 2026-12-16 for [DS-002](../datasets/DATASET_INVENTORY.md#5-selected-image-ds-002) |
| 5 | Read the DC3 and EUPL-1.2 texts in full | Researcher | Before integration |

## 7. Change history

| Date | Change |
|---|---|
| 2026-12-16 | Initial analysis. |
| 2026-12-16 | v0.2.0: MIT confirmed. |
| 2026-12-16 | v0.3.0: terms recorded for the first public image. |
