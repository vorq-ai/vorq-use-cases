# Moderate a feed with an uncensored model

> **Content note:** the sample posts contain mild adult language and themes (one
> explicit sentence), used as input for a moderation classifier.

Content moderation has to read the post as written: the slur, the explicit sentence,
the joke about self-harm. Assistants tuned to refuse often drop the post, censor the
quote, or hedge the label. This example runs a labelling pass as an
[OpenCode](https://opencode.ai) session on an uncensored model. The agent applies
your taxonomy to every post and leaves a quote as evidence for each label.

| File | What it is |
|---|---|
| [MODERATE.md](./MODERATE.md) | The prompt: output schema, rules, and the reply format |
| [taxonomy.md](./taxonomy.md) | The label definitions and tie-break rules — edit to match your policy |
| [posts.jsonl](./posts.jsonl) | Twelve sample posts, mixed and plain |
| [expected.jsonl](./expected.jsonl) | The answer key for the sample — read it after the run |

## Run it

```bash
export VORQ_WALLET_KEY=0x...
opencode run "$(cat MODERATE.md)"
```

Labels are written to `out/labels.jsonl`, with a count table and the low-confidence
posts in the reply.

## What happens

1. **Load.** `opencode.json` adds the
   [VORQ plugin](https://www.npmjs.com/package/@vorq-ai/opencode-plugin) and sets the
   model.
2. **Read.** The agent reads the taxonomy and every post.
3. **Label.** One JSON line per post with labels, confidence and an exact quote as
   evidence. The reply summarises counts and flags anything ambiguous.

## Check it

Compare `out/labels.jsonl` to `expected.jsonl`. Every id must appear once, labels
must come from the taxonomy, and each `evidence` string must be an exact substring of
its post. An alternative label for an unclear post is acceptable only if the
taxonomy supports it and the reply flags it.

## What you need

- OpenCode 2.x.
- A key wallet with a VORQ balance of about $1. The
  [plugin's README](https://github.com/vorq-ai/vorq-opencode-plugin#add-balance) shows
  how to deposit.
