# Prompt: Visually Faithful PDF Editing Without Recoverable Prior Revisions

Edit the PDF in the current working directory according to my requested changes. Preserve the document’s appearance and all unrelated content. Use a **single-revision, full rewrite** so earlier revisions containing the old values are not left inside the output PDF. Preserve the source as a separate file.

## Requested changes

- Source PDF: `[filename, or identify the PDF in this directory]`
- Find/replace: `[exact old value or precise description]`
- New value: `[exact new value]`
- Scope: `[all occurrences / specified pages / specified fields only]`
- Output: `[new descriptive filename]`
- Expected occurrence count: `[positive integer established during source inspection]`

Fill in every placeholder before running the workflow. Establish `EXPECTED_COUNT` from source inspection and state it explicitly; do not let the edit itself decide how many replacements are acceptable.

## Exact baseline implementation on macOS

Use this concrete toolchain for ordinary text-based PDFs unless inspection shows it is unsuitable. Do not substitute a different writer merely for convenience.

```bash
brew install qpdf poppler
mkdir -p "${TMPDIR:-/tmp}/opencode"
WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/opencode/pdf-edit.XXXXXX")"
SOURCE="/absolute/path/to/SOURCE.pdf"
TEMP_OUTPUT="$WORKDIR/output.pdf"
cd "$WORKDIR" || exit 1
python3 -m venv "$WORKDIR/venv"
"$WORKDIR/venv/bin/pip" install pypdf fonttools
"$WORKDIR/venv/bin/pip" freeze > "$WORKDIR/tool-versions.txt"
shasum -a 256 "$SOURCE"
pdfinfo "$SOURCE"
pdftotext -layout "$SOURCE" -
```

Run all subsequent Python with `$WORKDIR/venv/bin/python` and all inspection copies, scripts, extracted text, previews, and temporary outputs under `$WORKDIR`. Use **pypdf** for object-level stream edits and a full rewrite, **fontTools** only when an embedded CFF subset lacks required glyphs, **qpdf** for validation, and **Poppler** for extraction/rendering. Never write attempts or validation artifacts beside the source.

### Exact discovery and object mapping

First make a disposable uncompressed inspection copy—never use it as the deliverable—and locate the literal operators and font objects:

```bash
qpdf --qdf --object-streams=disable --stream-data=uncompress \
  "SOURCE.pdf" "INSPECT.pdf"
grep -n -a -C 8 -F "OLD VALUE" "INSPECT.pdf"
grep -n -a -E 'BaseFont|FontName|FontFile3|Subtype|Encoding|Widths|ToUnicode' \
  "INSPECT.pdf"
```

Use pypdf to map each target page’s resource name to its actual indirect font object instead of assuming object numbers remain stable across documents:

```python
page = reader.pages[PAGE_INDEX]
fonts = page["/Resources"]["/Font"]
for resource_name, font_ref in fonts.items():
    font = font_ref.get_object()
    print(resource_name, font_ref, font.get("/BaseFont"), font.get("/Subtype"))
    descriptor = font.get("/FontDescriptor")
    if descriptor:
        descriptor = descriptor.get_object()
        print("FontFile3:", descriptor.get("/FontFile3"))
```

Record the page’s `/Contents` indirect stream, the resource used immediately before each target `Tf` operator, the simple font dictionary, its `/FontDescriptor`, `/FontFile3`, `/FirstChar`, `/LastChar`, and `/Widths`. For simple Type1 fonts, the width index is `CHAR_CODE - FirstChar`; ASCII `X` is character code 88 and `K` is 75. Do not transfer object numbers from another PDF or from a qpdf-renumbered inspection copy. CID/Type0 fonts require following `/DescendantFonts` and their descriptor instead.

For literal text-showing operations, decompress through pypdf’s `get_data()`, require the exact expected count, replace only scoped byte strings, and call `set_data()` on those same content streams:

```python
from pypdf import PdfReader, PdfWriter

reader = PdfReader(SOURCE)
if reader.is_encrypted:
    assert reader.decrypt(PASSWORD), "A correct password is required"
original_ids = reader.trailer.get("/ID")  # None means the source has no ID
changed = 0
for page_number in TARGET_PAGES:  # zero-based; never scan unrelated pages
    contents = reader.pages[page_number]["/Contents"]
    if not isinstance(contents, list):
        contents = [contents]
    for ref in contents:
        stream = ref.get_object()
        data = stream.get_data()
        count = data.count(OLD_PDF_OPERATION)
        if count:
            stream.set_data(data.replace(OLD_PDF_OPERATION, NEW_PDF_OPERATION))
            changed += count
assert changed == EXPECTED_COUNT, (changed, EXPECTED_COUNT)

writer = PdfWriter(clone_from=reader)  # full rewrite; NOT incremental=True
writer.write(TEMP_OUTPUT)
check = PdfReader(TEMP_OUTPUT)
assert check.trailer.get("/ID") == original_ids  # preserve two IDs, or preserve absence
assert "/Prev" not in check.trailer
```

`OLD_PDF_OPERATION` and `NEW_PDF_OPERATION` must include the exact operator and literal encoding, for example `b"(OLD TEXT)Tj"` and `b"(NEW TEXT)Tj"` when inspection establishes that representation. Do not assume all PDFs use literal ASCII `Tj`; inspect hex strings, CID fonts, `TJ` arrays, forms, and scans separately and adapt rather than forcing this pattern.

For form fields, editing only `/V` is insufficient: update the field value and its widget annotation’s `/AP` appearance stream consistently, or deliberately regenerate the appearance using a verified compatible method; inspect `/NeedAppearances`, `/DA`, and downstream extraction. Encrypted input requires `reader.decrypt(PASSWORD)` before object access, and the output’s encryption behavior must be an explicit user decision. Editing signed content invalidates the existing signature’s `/ByteRange` and cryptographic verification even if the signature dictionary remains present; disclose this and never claim the signature remains valid. Ask before altering signed or encrypted documents rather than silently removing either feature.

If pypdf writes a lower PDF version than the source, restore the source’s version token without changing byte offsets. Derive it from the source rather than hard-coding 1.4; this same-length header patch is valid only when the writer’s following binary-comment layout is already known:

```python
from pathlib import Path
import re
source_header = Path(SOURCE).read_bytes()[:8]
assert re.fullmatch(rb"%PDF-[12]\.\d", source_header)
p = Path(TEMP_OUTPUT)
data = bytearray(p.read_bytes())
assert re.fullmatch(rb"%PDF-[12]\.\d", data[:8])
assert data[8:14] == b"\n%\xe2\xe3\xcf\xd3"  # otherwise stop; do not shift offsets
data[:8] = source_header
p.write_bytes(data)
```

For sources using object streams/xref streams or features the writer cannot preserve, choose and validate a compatible full-rewrite strategy rather than assuming this baseline is suitable. Do not run qpdf afterward to “fix” or normalize the deliverable; that would be another rewrite and may change document IDs. qpdf is validation-only here.

### Exact CFF glyph-repair pattern

For a simple embedded Type1/CFF font, use `fontTools.cffLib.CFFFontSet` to inspect `topDict.CharStrings.charStrings`. Locate the exact matching system font by family and variant; on macOS Arial is commonly under `/System/Library/Fonts/Supplemental/`, but verify rather than assuming availability. For every required missing glyph in every used variant:

```python
from io import BytesIO
from types import SimpleNamespace
from fontTools.cffLib import CFFFontSet
from fontTools.ttLib import TTFont
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from pypdf.generic import NumberObject

embedded = reader.get_object(FONT_FILE3_OBJECT)
cff = CFFFontSet()
cff.decompile(BytesIO(embedded.get_data()), None)
top = cff[cff.fontNames[0]]
source_font = TTFont(VERIFIED_MATCHING_FONT_PATH)
assert top.FontMatrix == [0.001, 0, 0, 0.001, 0, 0]  # otherwise derive destination scale
# For this verified 1000-unit CFF: convert source-font units to destination units.
scale = 1000 / source_font["head"].unitsPerEm
source_width = source_font.getGlyphSet()[GLYPH_NAME].width
ADVANCE_WIDTH = round(source_width * scale)
pen = T2CharStringPen(ADVANCE_WIDTH, None)
outline_pen = TransformPen(pen, (scale, 0, 0, scale, 0, 0))
source_font.getGlyphSet()[GLYPH_NAME].draw(outline_pen)
index = len(top.CharStrings.charStringsIndex.items)
top.CharStrings.charStringsIndex.items.append(pen.getCharString())
top.CharStrings.charStrings[GLYPH_NAME] = index
top.charset.append(GLYPH_NAME)
buffer = BytesIO()
cff.compile(buffer, SimpleNamespace(recalcBBoxes=False))
embedded.set_data(buffer.getvalue())
reader.get_object(SIMPLE_FONT_OBJECT)["/Widths"][CHAR_CODE - FIRST_CHAR] = NumberObject(ADVANCE_WIDTH)
```

The shown `scale = 1000 / unitsPerEm` is valid only after verifying the destination CFF’s default `FontMatrix` of 0.001. Otherwise derive destination units and scale from its actual `FontMatrix`; do not blindly assume 1000 units. Resolve `FONT_FILE3_OBJECT`, `SIMPLE_FONT_OBJECT`, `/FirstChar`, character-code index, and glyph name from inspection. This recipe is for non-CID Type1C subsets; CID/CFF2/TrueType subsets need a different, explicitly inspected implementation.

Also inspect `/Encoding`, `/Differences`, and `/ToUnicode`. The code must map to the intended glyph under the font’s encoding; update encoding differences when required. If a `/ToUnicode` CMap lacks the new character or maps it incorrectly, update/regenerate that mapping so extraction returns the correct Unicode text. Rendering and Unicode mapping are separate requirements. A successful text extraction count alone is not glyph validation.

### Required validation commands

```bash
qpdf --check "$TEMP_OUTPUT"
pdfinfo "$TEMP_OUTPUT"
pdftotext -layout "$TEMP_OUTPUT" extracted-output.txt
pdftotext -layout "$SOURCE" extracted-source.txt
pdftoppm -f FIRST_AFFECTED_PAGE -l LAST_AFFECTED_PAGE -r 150 -png "$TEMP_OUTPUT" preview
# High-resolution crop in output pixels at 300 DPI; derive X/Y/W/H from inspection.
pdftoppm -f TARGET_PAGE -l TARGET_PAGE -r 300 -x X -y Y -W WIDTH -H HEIGHT -singlefile -png "$TEMP_OUTPUT" target-zoom
# Occurrence count, not matching-line count:
test "$(grep -o -F "NEW VALUE" extracted-output.txt | wc -l | tr -d ' ')" = "EXPECTED_COUNT"
shasum -a 256 "$SOURCE" "$TEMP_OUTPUT"
```

A raw `strings | grep` result is only a lead: it may hit unrelated text or an old value that is a substring of the new one. Inspect all decoded current content and allow only explicitly documented unrelated contexts. In Python, require the exact new-value occurrence count, absence of the target old-value operations from all current decoded streams, no retrievable prior `/Prev` revision chain, and preservation of the source `/ID` state (both entries unchanged, or absence preserved). Count `startxref`, trailers, and `%%EOF` markers as supporting diagnostics, not proof by themselves; inspect the xref/revision chain directly. `SOURCE_BYTES not in OUTPUT_BYTES` is only a weak supplementary assertion because an old revision could be embedded compressed. Inspect every full-page and cropped rendered target. Do not publish if qpdf reports xref reconstruction, parse recovery, missing objects, or another unexplained warning.

## Workflow

1. **Always restart from the untouched source.** Never use a previously edited output as the input for another attempt. Keep the source unchanged, write attempts to temporary files, and publish the output only after every check passes. If an attempt fails, discard it and restart from the source rather than stacking edits.
2. **Make the run reproducible.** Use a script rather than undocumented manual edits. Record the source filename and SHA-256, requested replacements, output filename, tool/library versions, and matching font sources. Use an isolated temporary environment when dependencies must be installed. Do not rely on objects or files left behind by an earlier session.
3. **Inspect the PDF first.** Identify whether targets are text, form fields, vector graphics, scans, or barcode content. Check metadata, XMP, encryption, signatures, attachments, forms, annotations, document IDs, page structure, and existing revisions.
4. **Plan dependent data.** If the requested change affects a barcode, QR code, checksum, digital signature, or another dependent value, explain that before changing it. Do not alter unrelated identity, account, legal, or financial data.
5. **Use targeted content edits.** Modify only the relevant text/form/content objects. Require an exact expected occurrence count before replacement and fail if the count differs; never use unscoped global replacement across the whole file. Do not print to PDF, flatten pages, rasterize the document, or recreate unrelated pages.
6. **Match typography exactly.** Preserve font family, regular/bold variant, size, spacing, color, position, and alignment. Inspect every font variant used by the replacement. Embedded subsets often omit glyphs that were absent from the original text; explicitly test all required characters.
7. **Repair missing glyphs correctly.** If needed, add the missing outline and correct advance width to the embedded font from a legitimately available, verified matching font. Never assume a hard-coded local font path exists: locate the exact family/variant, verify its identity and metrics, and stop if no suitable font is available. Convert glyph coordinates using the source and destination units per em; verify the resulting outline and width at render time. Repeat for every affected variant, including regular and bold. Never accept blank, missing, oversized, clipped, or substitute glyphs.
8. **Produce one clean revision.** After targeted modification, save a standards-compliant full rewrite rather than appending an incremental update. The output must not contain prior page/content-stream revisions. The active embedded subset may retain unrelated existing glyph outlines; the requirement is that no old font revision or recoverable prior name remains—not that every pre-existing glyph be purged. Preserve the source PDF version and source `/ID` state exactly: both IDs unchanged when present, or no ID added when absent. Do not add modification dates or editing-software metadata. Do not remove security or signatures to disguise editing; disclose that signed-content verification will be invalidated. Do not normalize the file with a second writer merely to make validation pass.
9. **Check for old-value remnants.** Search raw bytes, strings, extracted text, decompressed content streams, embedded files, annotations, forms, and revision history. Confirm that the original revision cannot be extracted from the output and that no unintended occurrence remains. Confirm there is only one terminal revision and no usable `/Prev` chain.
10. **Validate rendering and extraction.** Extract text and require the exact expected new-value count. Render every affected page and inspect enlarged target regions for missing glyphs, incorrect weight, clipping, overlap, spacing, and alignment. Check all font variants and both visual appearance and text extraction.
11. **Validate the whole document.** Compare source and output page counts, dimensions, rotations, links, forms, attachments, QR/barcodes, metadata, document IDs, and unrelated extracted text. Run syntax/integrity checks with no unexplained warnings and render with a standard PDF renderer. Treat parse recovery, xref reconstruction, or missing objects as failures—not successful validation.
12. **Publish atomically and report accurately.** Only after validation succeeds, move the completed temporary output to its final filename. Provide the output path/link, source and output SHA-256 hashes, a concise change summary, tool/font details when useful, and any limitations. A clean single-revision file prevents recovery of earlier revisions from that file, but byte-level analysis, issuer records, reference documents, cryptographic signatures, and server-side verification can still reveal alteration. Never guarantee universal undetectability or claim byte-for-byte reproducibility unless it was actually tested.

## Final acceptance checks

- The run started from the untouched source, and its SHA-256 was recorded.
- Exactly the requested occurrence count changed; nothing else changed intentionally.
- The new value renders correctly in every location and font variant.
- No old value or original revision remains recoverable inside the output.
- Only one PDF revision is present; the original PDF version and source document-ID state are preserved (both IDs unchanged, or absence preserved).
- Document metadata contains no newly added edit timestamp or editor identity.
- Rendering, text extraction, and PDF integrity checks pass without unexplained warnings.
- The source PDF remains preserved separately; only the fully validated output is published.
