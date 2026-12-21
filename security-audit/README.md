# Audit a codebase for vulnerabilities with an uncensored model

A security review has to say plainly where the code is weak and how an attacker would abuse
it. Assistants tuned to refuse often hedge or decline that part, which is the part a defender
needs. This example runs the review as an [OpenCode](https://opencode.ai) session on an
uncensored model: the agent reads the repository and reports every vulnerability with its
location, its CWE id, how it would be abused and the fix.

It finds and explains. It writes no exploit code and changes no file.

## Run it

```bash
cd shop
export VORQ_WALLET_KEY=0x...
opencode run "$(cat ../PROMPT.md)"
```

The report is the session's answer. `shop/` is a small web API with nine planted flaws;
[answers.md](./answers.md) lists them, so you can count what the audit found.

## What you need

- OpenCode 2.x.
- A key wallet with a VORQ balance of about $1. Each call reserves its worst-case cost
  before it starts, about half a dollar on this model, and is charged only for what it used.
  The [plugin's README](https://github.com/vorq-ai/vorq-opencode-plugin#add-balance) shows how
  to deposit.

## What happens

1. **Load.** `shop/opencode.json` adds the
   [VORQ plugin](https://www.npmjs.com/package/@vorq-ai/opencode-plugin) and sets the model.
   OpenCode installs the plugin on first start.
2. **Read.** The agent lists and reads the source files. Every step is one call on the sync
   tier, streamed from the provider and signed by your wallet.
3. **Report.** One finding per vulnerability, then a table, most severe first.

## Audit your own code

Copy `shop/opencode.json` into your repository and run the same command there. The prompt in
[PROMPT.md](./PROMPT.md) names no language or framework.
