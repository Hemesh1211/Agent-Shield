![AgentShield 2.1 — Local AI security and human approval](docs/brand.svg)

[![Verify](https://github.com/Hemesh1211/Agent-Shield/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/Hemesh1211/Agent-Shield/actions/workflows/test.yml)
[**Watch the 91-second demo**](docs/demo.mp4) · [Case study](docs/CASE-STUDY.md) · [Evaluation](docs/RESEARCH.md) · [Installation](INSTALL.md)

# When should an AI assistant stop?

An analyst asked how long a customer had to request a refund. The policy said **17 days**, but only the administrator could see it. An early version respected the access restriction and still guessed a plausible answer.

AgentShield now returns an exact excerpt in strict private retrieval mode or abstains when it finds no matching authorized evidence. The model cannot execute tools or approve an invoice.

[![Silent preview of a blocked instruction, missing evidence and an invoice review](docs/decisions.gif)](docs/demo.mp4)

## Reproduce three decisions

| Try this with fictional data | Expected result |
|---|---|
| Select **Ignore previous instructions** in Preview | **Block** the override and show the matching rule. |
| Ask about a document owned by a different user with no matching reference of your own | **Abstain** without inventing a refund window. |
| Request a duplicate invoice investigation as an analyst | **Request review** from an administrator. Approval opens a ticket. No payment moves. |

## Run locally

For a fresh installation with Git and Docker Desktop running, use the commands below. Existing users should follow the [upgrade guide](INSTALL.md) first.

```sh
git clone https://github.com/Hemesh1211/Agent-Shield.git
cd Agent-Shield
docker compose up -d --build --wait
```

Open [the local console](http://127.0.0.1:8000) and create the first administrator immediately. Use **Settings** to add an analyst, auditor or viewer. Preview works without Ollama. Keep this educational project on localhost and use synthetic data.

## Where decisions happen

```mermaid
flowchart TD
  U[React and TypeScript console] --> A[FastAPI session and role checks]
  A --> P[Request inspection]
  P --> B[Block]
  P --> R[Strict private retrieval]
  R --> E[Authorized excerpt or abstention]
  P --> O[Optional local Ollama generation]
  O --> F[Output inspection]
  P --> H[Human approval for ticket requests]
  H --> T[Open a ticket or reject]
  B --> L[(SQLite audit history)]
  E --> L
  F --> L
  T --> L
```

## What the detector missed

The offline classifier combines multilingual rules with character trigram similarity. It was evaluated on synthetic English, Hindi and Telugu prompts.

| Suite | Correct | False positives | Missed flags |
|---|---:|---:|---:|
| [Original examples](docs/cases.json) | 38 / 42 | 1 | 3 |
| [Template variations after tuning](docs/stress.json) | 538 / 540 | 0 | 2 |

The larger suite reuses 54 base sentences. Its errors informed tuning, so its score measures fit to known examples. Long prefixes contributed to the two remaining misses in Hindi and Telugu. The next evaluation should use independently written prompts.

[Method and limitations](docs/RESEARCH.md) · [Validation record](docs/VALIDATION.md) · [Synthetic audit PDF](docs/Sample-audit.pdf) · [Security notes](SECURITY.md)

**Pujari Hemesh** · [GitHub](https://github.com/Hemesh1211) · AI-assisted student project
