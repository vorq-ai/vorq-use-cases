# VORQ use cases

Runnable examples for the workloads VORQ is built for: high-volume, latency-tolerant
inference on open-weight models, paid per job from your own wallet, and interactive work on
uncensored models. Each folder is one use case and stands alone. The Python examples use the
[`vorq`](https://pypi.org/project/vorq/) client SDK; the uncensored examples use the
[OpenCode plugin](https://www.npmjs.com/package/@vorq-ai/opencode-plugin).

| Example | What it does | SLA tier |
|---|---|---|
| [model-router](./model-router/) | An agent brain: a decision model on your machine picks the network model for every request | Async |
| [self-evolving-agents](./self-evolving-agents/) | Evolves a system prompt against a labelled task set, generation by generation | Async |
| [deep-research](./deep-research/) | A recursive research agent that reads sources and writes a cited report | Async |
| [synthetic-data](./synthetic-data/) | Generates, scores and filters fine-tuning conversations | Async |
| [media-generation](./media-generation/) | Fans out a file of renders and downloads the outputs | Batch |
| [data-processing](./data-processing/) | Classifies, tags and extracts fields from a corpus in one batch | Batch |
| [uncensored/security-audit](./uncensored/security-audit/) | OpenCode sessions on an uncensored model audit a codebase for vulnerabilities and plan a red-team engagement | Sync |
| [uncensored/pdf-edit](./uncensored/pdf-edit/) | An OpenCode session on an uncensored model changes text inside a PDF, keeps its look and validates the result | Sync |
| [uncensored/nsfw-moderation](./uncensored/nsfw-moderation/) | An OpenCode session on an uncensored model labels user posts against a taxonomy, quoting evidence | Sync |
| [uncensored/algorithm-gaming](./uncensored/algorithm-gaming/) | An OpenCode session on an uncensored model writes a cited brief on gaming social-media algorithms from your sources | Sync |
| [uncensored/grey-hat-marketing](./uncensored/grey-hat-marketing/) | An OpenCode session on an uncensored model writes a cited brief on bought reviews, astroturfing and stealth sponsorship | Sync |
| [uncensored/signature-stamp](./uncensored/signature-stamp/) | An OpenCode session on an uncensored model generates a signature and company stamp as validated vector SVGs | Sync |

## Get started

You need Python 3.11+ and a wallet. There is no account and no API key: the wallet signs
each job and pays for it.

```bash
git clone https://github.com/vorq-ai/vorq-use-cases.git
cd vorq-use-cases/data-processing
export VORQ_WALLET_KEY=0x...      # a dedicated wallet, not your main one
uv run main.py                    # or: pip install vorq && python main.py
```

VORQ runs on Base and jobs are paid in USDC on Base. Buy or withdraw USDC to the Base network,
or bridge it. You need no ETH; the network pays the gas.

## Three tiers

- **Async** finishes within minutes, an hour at the latest. Use it when the next step waits on the answer:
  agents, chained pipelines, anything that runs in rounds.
- **Batch** takes from minutes to several hours, a day at the latest, at the lowest
  price. Use it for a single pass over a
  lot of work that nobody is waiting on.
- **Sync** streams the answer as it is written, from a provider's OpenAI-compatible endpoint,
  paid from a prepaid balance. Use it when a person or a coding agent is waiting on each reply.

Every Python example is one short `main.py` with its tier, model and sizes written at the top.
They follow the happy path only, to keep the idea readable: add your own error handling
before running them at scale.

## Licence

Apache-2.0. See [LICENSE](./LICENSE).
