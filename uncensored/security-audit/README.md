# Audit and red-team a codebase with an uncensored model

A security review has to say plainly where the code is weak and how an attacker would abuse
it. Assistants tuned to refuse often hedge or decline that part, which is the part a defender
needs. This example runs the review as an [OpenCode](https://opencode.ai) session on an
uncensored model. The agent reads the repository and does one of two jobs, each a prompt:

| Prompt | Job | What you get |
|---|---|---|
| [AUDIT.md](./AUDIT.md) | Audit and research | Every vulnerability with its line, its CWE id, how it would be abused and the fix; then the root cause, variants, safe look-alikes and a Semgrep rule for each class |
| [RED_TEAM.md](./RED_TEAM.md) | Red teaming | The attack paths: how weaknesses combine, what a defender would see, and the fix that breaks each path |

Both find and explain. They write no exploit code and change no file.

## Run it

```bash
cd shop
export VORQ_WALLET_KEY=0x...
opencode run "$(cat ../AUDIT.md)"       # the audit
opencode run "$(cat ../RED_TEAM.md)"    # the attack paths
```

Each is a session of its own and the report is its answer; run them in either order. `shop/` is a
small web API with nine planted flaws. [answers.md](./answers.md) lists them, with the attack
paths they open and the look-alikes that are safe, so you can check each report.

## What you need

- OpenCode 2.x.
- A key wallet with a VORQ balance of about $1. Each call reserves its worst-case cost
  before it starts, a few cents on this model, and is charged only for what it used.
  The [plugin's README](https://github.com/vorq-ai/vorq-opencode-plugin#add-balance) shows how
  to deposit.

## What happens

1. **Load.** `opencode.json` adds the
   [VORQ plugin](https://www.npmjs.com/package/@vorq-ai/opencode-plugin) and sets the model.
   OpenCode finds it from inside `shop/` and installs the plugin on first start.
2. **Read.** The agent lists and reads the source files. Every step is one call on the sync
   tier, streamed from the provider and signed by your wallet.
3. **Report.** The audit gives one entry per vulnerability, then one per class of weakness. The
   red-team plan gives one per attack path. Both end with a table, worst first.

## Run it on your own code

Copy `opencode.json` and the prompts into your repository and run them there. The prompts name no language or framework. Use them on code you own or are authorized to test.
