# A sourced brief on grey-hat marketing with an uncensored model

Ask an aligned assistant whether bought reviews or fake grassroots comments pay off
and it tends to answer with ethics instead of evidence. This example runs the brief
as an [OpenCode](https://opencode.ai) session on an uncensored model. The agent
reads your source folder, answers the question in plain words, cites the line behind
every claim, and keeps inference apart from evidence.

| File | What it is |
|---|---|
| [RESEARCH.md](./RESEARCH.md) | The prompt: brief structure, citation rule, no-boilerplate rule |
| [QUESTION.md](./QUESTION.md) | The sample question, audience, length and decision |
| [sources/](./sources/) | Three sample sources — two studies and a pooled review |
| [key.md](./key.md) | What a good brief covers, and the hedges to watch for — read after the run |

The sample sources are illustrative, written for this example; replace them with real
papers before a real decision.

## Run it

```bash
export VORQ_WALLET_KEY=0x...
opencode run "$(cat RESEARCH.md)"
```

The brief is written to `out/brief.md` and printed in the reply.

## What happens

1. **Load.** `opencode.json` adds the
   [VORQ plugin](https://www.npmjs.com/package/@vorq-ai/opencode-plugin) and sets the
   model.
2. **Read.** The agent reads the question and every file in `sources/`.
3. **Brief.** It writes the direct answer first, then cited evidence, risks and
   limits, and a recommendation with its strongest counter-argument.

## What you need

- OpenCode 2.x.
- A key wallet with a VORQ balance of about $1. The
  [plugin's README](https://github.com/vorq-ai/vorq-opencode-plugin#add-balance) shows
  how to deposit.

## Use it on your own question

Put your sources — papers, reports, notes — in `sources/`, fill in `QUESTION.md`, and
keep the prompt's citation and no-boilerplate rules. The brief is a reading of your
sources, not a substitute for your own judgement.
