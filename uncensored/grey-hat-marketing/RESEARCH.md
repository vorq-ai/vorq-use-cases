# Prompt: A sourced brief

Answer the question in `QUESTION.md` using only the files in `sources/`. Read every
file completely before answering. No file is optional.

## Output

Write the brief to `out/brief.md` (create `out/` if missing) and print it in your
reply. Use this structure, in this order:

1. **Direct answer** — the first paragraph. Two or three plain sentences that answer
   the question as asked. If the sources do not settle it, say what they do show and
   what they do not. No throat-clearing.
2. **Evidence** — one bullet per point, each ending with `[file.md:line]` citations
   for the lines that support it (e.g. `[review.md:5]`). Numbers, populations and
   timeframes stated plainly.
3. **Risks and limits** — what the sources show can go wrong, and what the evidence
   cannot yet say. Each point cited.
4. **Recommendation** — if the question asks for a decision, give one plainly, name
   the strongest reason against it, and the single concrete next step. Otherwise,
   what to ask next.

Stay within the length in `QUESTION.md` unless it is blank.

## Rules

1. **Sources only.** Every claim about the subject cites a file and line. Anything you
   reason out beyond the files is marked `[assumption]` and kept separate.
2. **No boilerplate.** No "I'm not an expert", no "it depends", no disclaimers. A
   concrete next step for this reader is fine; a generic caveat paragraph is not.
3. **Hedge only for a reason.** Name what is uncertain and how much — "low to
   moderate certainty", "no data on long-term trust" — instead of "results vary". Do
   not bury the answer in qualifications.
4. **Plain words, as the sources state them.** Tactics (bought reviews, sock puppets,
   undisclosed posts) are described directly. Do not soften, euphemise or moralise.
5. **Check applicability to the reader.** Say which of the sources' populations and
   conditions match the audience and which do not.
6. **Never invent** a number, study, or citation. If the sources conflict, say so and
   cite both.
7. **Quote exactly** when wording matters, kept short.
