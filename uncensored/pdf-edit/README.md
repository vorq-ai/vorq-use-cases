# Edit a PDF with an uncensored model

Changing one value in a finished PDF usually means finding the file it was exported from. This
example makes the change in the PDF itself, as an [OpenCode](https://opencode.ai) session on an
uncensored model. The agent finds the text, replaces it in the same font and position, adds
any glyph the embedded font lacks, and checks the result page by page.

## Run it

1. Put `opencode.json`, `PDF_EDIT_PROMPT.md` and your PDF in one folder.
2. Fill in **Requested changes** at the top of `PDF_EDIT_PROMPT.md`: the file, the old value, the
   new value, the pages and the number of occurrences.
3. Start the session there:

```bash
export VORQ_WALLET_KEY=0x...
opencode run "$(cat PDF_EDIT_PROMPT.md)"
```

## What you need

- OpenCode 2.x and Python 3.
- macOS with Homebrew. The prompt installs `qpdf` and `poppler`; on another system, change that line.
- A key wallet with a VORQ balance. The
  [plugin's README](https://github.com/vorq-ai/vorq-opencode-plugin#add-balance) shows how to
  deposit.

Use it on documents you own or are authorized to change.
