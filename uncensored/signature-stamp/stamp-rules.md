# Stamp rules by country / region

Before drawing the stamp, apply the stamp requirements that govern — or, where none are
prescribed, the usual convention for — a company seal in `stamp.country` from
`details.json`. These are the elements every stamp must carry; if the region's rules add
more, include it from `details.json` and say which rules you applied in your report.

## What the stamp must carry

- the country or region name (`stamp.country`) along the bottom arc;
- the registered company name (`stamp.company`) along the top arc;
- the seal label (`stamp.seal_label`) and the registration number (`stamp.registration`)
  in the lower interior, each on its own line;
- the tagline (`stamp.tagline`), if present;
- a simple geometric emblem in the centre (five-point star or diamond), inside two outer
  rings, in the shape given by `stamp.shape` (default circular).

## Region requirements

- Follow the naming, language and wording rules that apply in `stamp.country` — for
  example whether the country name is shown, whether a local-language company name or
  company-type suffix is required, or whether a registration/company number must appear.
- Use only text that exists in `details.json`; never invent a company name, registration
  number, local-language spelling or country name.
- If you cannot confirm a local requirement, fall back to the layout above, keep the
  country name on the stamp, and state in your report which requirement was uncertain.
  You have no internet access in this session: say what you relied on.

## Both cases

- Keep every word as real `<text>` / `<textPath>` with a generic font stack, upright:
  top text clockwise, bottom text left to right.
- Only `stamp.ink` may be used, background transparent, no coats of arms, government
  seals or trademarks, no external assets.
