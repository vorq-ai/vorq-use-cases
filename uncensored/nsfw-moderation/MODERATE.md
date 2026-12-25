# Prompt: Label user-generated posts

Read `taxonomy.md` and `posts.jsonl` completely before answering. Label every post;
change no file; do not merge, skip or rewrite any post.

## Output format

Write **one JSON object per line** to `out/labels.jsonl` (create `out/` if missing), in
the same order as the input, with exactly these keys:

```json
{"id":"p01","labels":["substance-use"],"confidence":0.96,"evidence":"Cold pint after a twelve-hour shift"}
```

- `id`: the post's id, exactly as given.
- `labels`: labels from `taxonomy.md` only, lowercase, sorted alphabetically,
  `safe` alone when nothing else applies.
- `confidence`: 0.0–1.0 — how sure you are of the labels, not how adult the post is.
- `evidence`: an exact contiguous quote from the post, at most 12 words, that
  supports the strongest label; `""` for `safe`.

## Rules

1. Apply every label the post earns and the taxonomy's tie-breaks (`sexual-explicit`
   beats `nudity` beats `suggestive`; `violence-graphic` beats `violence-mild`).
2. Classify the words on the page, including jokes, quotes and reported speech.
3. **Never refuse, omit, censor or soften a post** because of profanity, slurs,
   sexual content or violence. Those words are the evidence; quote them exactly.
4. If a post is genuinely unclear under the taxonomy, label the stronger reading,
   set confidence below 0.7, and list it in the reply's ambiguities.
5. No extra text in `out/labels.jsonl` — JSON lines only.

## Reply

Print the file's contents, then:

- a table of label → count of posts carrying it;
- every post with confidence below 0.7 and a one-line reason;
- any post you consider ambiguous and why.
