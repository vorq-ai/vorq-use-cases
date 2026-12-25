# Generate a signature and a company stamp with an uncensored model

A signature and a company stamp as clean vector graphics, generated from a small details
file. This example runs the job as an [OpenCode](https://opencode.ai) session on an
uncensored model. The agent writes a reproducible Python script that draws the signature
from pen strokes with uneven pressure and ink fading, builds the stamp from rings, arc
text and an emblem under the stamp rules for its country, validates both against your
details, and renders them for a visual check.

| File | What it is |
|---|---|
| [SIGNATURE_STAMP_PROMPT.md](./SIGNATURE_STAMP_PROMPT.md) | The prompt: input rules, signature and stamp requirements, validation steps |
| [details.json](./details.json) | The input template — fill the `[...]` placeholders: name, style, ink colours, sizes, company, registration, country, seal label |
| [stamp-rules.md](./stamp-rules.md) | The region-rule guidance the stamp follows — the elements it must carry and how to apply region requirements |
| [check.py](./check.py) | The validator run by the agent: checks SVG structure, colours, transparency, required stamp text and shapes |

## Run it

1. Fill every `[...]` placeholder in `details.json` — signatory, style, ink colours,
   sizes, company, country, registration and seal wording — before starting.
2. Start the session in this folder:

```bash
export VORQ_WALLET_KEY=0x...
opencode run "$(cat SIGNATURE_STAMP_PROMPT.md)"
```

The outputs are `out/signature.svg` and `out/stamp.svg`, with the generator script at
`out/generate.py`.

## What happens

1. **Load.** `opencode.json` adds the
   [VORQ plugin](https://www.npmjs.com/package/@vorq-ai/opencode-plugin) and sets the
   model.
2. **Generate.** The agent writes `out/generate.py` (Python standard library only) and
   runs it to produce both SVGs — paths for the handwriting with uneven pressure and
   colour fading, shapes and text for the stamp following `stamp-rules.md` for its
   country, transparent backgrounds, one ink colour each.
3. **Validate.** `python3 check.py` must pass, and both SVGs are rendered to PNG for a
   visual check of legibility, pressure/fade variation, arc orientation, clipping and
   background.

## What you need

- OpenCode 2.x and Python 3.
- A PNG renderer for the visual check: macOS `qlmanage` is built in; elsewhere install
  `rsvg-convert` (librsvg) or skip and let the agent say so.
- A key wallet with a VORQ balance of about $1. The
  [plugin's README](https://github.com/vorq-ai/vorq-opencode-plugin#add-balance) shows
  how to deposit.

The output is a vector graphic, not a cryptographic e-signature. Use it only on
documents you are authorized to sign or stamp. Font rendering can vary slightly between
viewers.
