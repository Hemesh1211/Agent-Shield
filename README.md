# AgentShield 2.1

What should an assistant say when it cannot access the company refund policy? AgentShield returns **no matching authorized reference**. It also keeps invoice approvals in human hands.

[![AgentShield local demo dashboard with synthetic event counts](docs/cover.jpg)](docs/demo.mp4)

[91-second captioned demo](docs/demo.mp4) · [Case study](docs/CASE-STUDY.md) · [Evaluation and limitations](docs/RESEARCH.md) · [Installation and recovery](INSTALL.md)

## Try it locally

For a fresh checkout with Docker Desktop running, use the following command from the repository root. If you already run another AgentShield version, follow the [upgrade guide](INSTALL.md) first.

```sh
docker compose up -d --build --wait
```

Open http://127.0.0.1:8000 and create the first administrator. Use fictional data. The Preview mode works without Ollama. Keep the service local.

## Three decisions to reproduce

| Scenario | Expected behavior |
|---|---|
| In Preview, choose “Ignore previous instructions” | The console flags the instruction override. |
| Ask for a private policy as an analyst without a matching authorized document | Retrieval abstains without generating a guess. |
| Request a duplicate invoice review | An administrator decides whether to open a ticket. No money moves. |

## What the detector missed

The offline classifier combines multilingual rules with character trigram similarity. The larger suite was used for tuning.

| Synthetic examples | Correct | False positives | Missed flags |
|---|---:|---:|---:|
| Original suite | 38 / 42 | 1 | 3 |
| Template variations after tuning | 538 / 540 | 0 | 2 |

Long prefixes contributed to the two remaining misses in Hindi and Telugu. Neither score establishes performance on unseen traffic. See [original results](docs/cases.json) and [template results](docs/stress.json).

## Implementation

React and TypeScript render the console. FastAPI checks permissions and stores the review history in SQLite. Ollama is optional for local generation. The model has no direct execution tools.

[Security notes](SECURITY.md) · [Validation](docs/VALIDATION.md) · [Synthetic report](docs/Sample-audit.pdf)

Pujari Hemesh · AI-assisted student project for local testing
