# Prompt: Generate a signature and a company stamp as vector SVG

Create two standalone vector graphics for the signatory and company in `details.json`: a
handwritten signature and a company stamp. Both must have a transparent background and be
reproducible from a script.

## Rules

1. **Read `details.json` completely first.** Use its names, text, ink colours, sizes and
   output paths exactly. Every value written as `[...]` is a placeholder the user must
   fill in before running: if any required field is still a placeholder or blank, stop
   and say which one; do not invent a name, company, registration number, country,
   colour or wording.
2. **Make it reproducible.** Write `out/generate.py` using only the Python standard
   library. Running `python3 out/generate.py` from this folder must write both SVGs to the
   paths in `details.json` (`out/signature.svg`, `out/stamp.svg`). Use a fixed random seed
   for any jitter. Do not hand-edit the SVGs afterwards; change the script and regenerate.
3. **Signature — `out/signature.svg`:**
   - `viewBox="0 0 W H"` from `signature.size` (e.g. `600x240`), transparent background
     (no background rectangle, no white fill box), ink colour `signature.ink` only.
   - Draw the full name from `details.json` as connected cursive handwriting using
     `<path>` elements only — no `<text>`, no fonts, no `<image>`, no external URLs.
   - Follow `signature.style` (slant, weight, looseness). Vary stroke weight or use
     tapered strokes, let the baseline wobble slightly, and keep the name legible:
     first name, middle initial and surname as written.
   - **Draw it like a real hand with a real pen, not a clean vector font:**
     - uneven pressure: downstrokes and slow strokes thicker, upstrokes and fast strokes
       thinner, tapered stroke ends, small overlaps where strokes meet;
     - ink pooling: darker/denser at stroke starts, turns and stops;
     - colour fading: lighter and slightly more transparent along fast strokes and toward
       the dry tail, with occasional tiny dry breaks or skips in the line;
     - natural imperfection: slight baseline drift, small per-letter size and spacing
       variation, entry and exit flicks kept within `signature.style`.
   - Produce the fading with per-stroke `opacity`/`stroke-opacity`, `stop-opacity` in
     gradients, or masks — built from `signature.ink` only; do not introduce a second ink
     colour. Peak opacity stays at least 0.85 so the name reads clearly, and the result
     must not read as uniform-width or font-like.
   - One signature, centred with about 5–10% margin on every side. No border, box,
     underline, date, title or extra words.
4. **Stamp — `out/stamp.svg`:**
   - Read `stamp-rules.md` and follow it for `stamp.country`: include every element the
     stamp must carry and apply the region's wording and language rules where you know
     them. Do not skip any required line and do not invent text.
   - `viewBox="0 0 W H"` from `stamp.size` (e.g. `400x400`), transparent background, ink
     colour `stamp.ink` only, overall opacity 0.90–1.00.
   - Circular company seal: two outer concentric rings, the company name along the top
     arc, the country/region name along the bottom arc, the seal label and registration
     number in the lower interior, the tagline if present, and a simple geometric emblem
     in the centre (five-point star or diamond). Generic shapes only — no coats of arms,
     government seals or trademarks, and no invented local-language text.
   - Keep the words as real `<text>` / `<textPath>` elements with a generic font stack
     (`Helvetica Neue, Arial, sans-serif`) and letter-spacing, so they remain searchable
     and editable. Top text runs clockwise; bottom text reads left-to-right (reverse the
     bottom path direction). Nothing clipped; everything inside the viewBox with about
     5% margin.
   - No `<image>`, `<script>`, external references or `data:` URLs.
5. **Validate before reporting.**
   - Run `python3 check.py` from this folder and fix until it prints `PASS` and exits 0.
   - Render both SVGs for a visual check, e.g. on macOS:
     `qlmanage -t -s 800 -o out out/signature.svg out/stamp.svg`
     or `rsvg-convert -o out/signature.png out/signature.svg` if installed. Inspect the
     renders: the signature is legible and looks handwritten, with visible pressure and
     ink-fade variation (not a font, no uniform line); the stamp's arcs read upright, all
     required country rules and text appear, no letters are clipped or mirrored, and no
     opaque background box appears. If no renderer is available, say so instead of
     claiming a visual check.
   - Finish by running `python3 out/generate.py` and then `python3 check.py` once more.

## Report

After validation, reply with: the two output paths, the details used (name, company,
country and the rule set applied, ink colours), the `check.py` result, the renderer used
for the visual check, and any limitations (font rendering varies slightly between
viewers; the file is a vector graphic, not a cryptographic e-signature).

## Acceptance checks

- `details.json` is unchanged; `out/generate.py` regenerates both SVGs; `check.py` passes.
- Signature: transparent, single ink colour, paths only, legible, with uneven pressure
  and colour fading like a real pen; no extra marks.
- Stamp: the `stamp-rules.md` rule set for the country is followed — country name,
  company name, seal label and registration present; rings, arc text and emblem balanced;
  text upright; only the stamp ink colour.
- Neither SVG uses `<image>`, `<script>` or an external URL.
