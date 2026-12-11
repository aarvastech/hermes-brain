# Signable forms from HTML (WeasyPrint)

Use for a physician, legal or consent form that someone signs on paper or in a PDF viewer.

## Procedure

1. Find the company logo file in the repo and view it with vision before use, to confirm it is the company mark and not a product or partner logo.
2. Copy the logo into an empty build folder. WeasyPrint resolves `src="logo.jpg"` against `base_url`, so pass that folder as `base_url`.
3. Build the HTML with a header (logo centred), a title, a reference and version line, then sections in this order: purpose, who may sign, items with blank decision cells, questions with answer cells, signer details, decision boxes, signature and date rows, and a short block for internal use after signing.
4. Write the PDF: `HTML(string=html, base_url=build_dir).write_pdf(out)`. Run it with the venv that has weasyprint installed, and check the exit code.
5. Render every page to PNG with pypdfium2 and review it: logo present, no clipped text, no row split across a page break, and cells tall enough to write in.

## Layout that works

- Multi-line answer cells: `<td>&nbsp;<br>&nbsp;</td>`.
- Signature row about 44px tall; detail rows about 26px.
- `tr { page-break-inside: avoid; }` so rows do not split.
- Footer page numbers: `@page { @bottom-center { content: "Page " counter(page) " of " counter(pages); } }`.
- Checkbox glyph `&#9744;` for tick boxes.

## Content rules

- No status box, watermark or commentary in the body unless the owner asks. The owner decides what a signer must read.
- Leave every field the signer completes blank. Fill only the fixed facts (reference, version, items, placeholder values).
- State who may sign in the form itself, using the owner's criteria. Do not sign or initial anything for anyone.