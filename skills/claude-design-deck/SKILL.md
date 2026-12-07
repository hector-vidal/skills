---
name: claude-design-deck
description: Prepares the upload package for building a PowerPoint deck in Claude Design from a template and a content brief, audits the template fonts against Microsoft 365, and reviews the downloaded PPTX for editable text, native tables, embedded fonts and fidelity to the source. Use when the user wants a client or investor presentation made with AI that must open and edit cleanly in PowerPoint on Windows and Mac, asks to prepare files for Claude Design, or asks to check a PPTX that Claude Design produced.
license: MIT
metadata:
  author: hector-vidal
  version: "0.1.0"
---

# Claude Design deck

Claude Design lays out slides better than a script that edits a template, but it does not guarantee PowerPoint
portability. The agent does the parts around it: a package that leaves the model nothing to invent, and a review that
catches what breaks on another computer. The person runs Claude Design.

## When to use

- A presentation has to be built from a `.pptx` template and a brief, and delivered as an editable PPTX.
- The user asks to prepare the files and the prompt for Claude Design.
- A PPTX came back from Claude Design (or any AI slide tool) and needs checking before it is delivered.

If the project has its own brief template, folder layout or font rules, follow them. This skill covers what they leave
unsaid.

## Inputs

| Input | Format | Role |
| --- | --- | --- |
| Template | PPTX | Source of truth: grid, type sizes, fonts |
| Template | PDF | Visual reference only; the model reads looks better from a PDF than from XML |
| Source | Markdown | Every fact the deck may state, with dates and currencies. Nothing else |
| Request | Plain text | Form only: audience, tone, slide order, colors, fonts, PowerPoint requirements |
| Brand | PNG logo, hex colors | Replace the template's palette and logo |
| Screenshots | PNG | Real product screens, if any |

Do not attach other documents about the same topic (a landing page, a README, an older deck). The model blends
versions. Copy what is useful into the Source.

## Procedure

### 1. Copy the template

Copy the template into the presentation's folder and work only on the copy. The original stays untouched so it can be
reused.

### 2. Audit the fonts

```sh
python scripts/check_pptx.py template.pptx
```

It lists every font in the slides, layouts, masters and theme, and says which are Microsoft 365 cloud fonts, which are
embedded, and whether the embedding is a subset. Placeholder-text issues are expected on a template; ignore them here.

For each font that is not a Microsoft 365 cloud font:

1. Tell the user, and record it in the brief.
2. Download it from its official source if its license allows (Google Fonts families from their GitHub repositories).
   Never download a commercial font without a license; ask whether to buy it or switch to an Office font.
3. Check that it can be embedded: `python scripts/check_pptx.py font.ttf` reads the OS/2 `fsType`. Installable or
   editable is fine; restricted is not.
4. Install the static TTF files (not the variable font) in the user's font folder.

A template that already embeds its fonts usually embeds a subset: only the characters the template used. Accented
letters or `ñ` in new text may fall outside it, so step 6 still applies.

### 3. Build the package

In the presentation's folder, next to the template copy:

- `<Template>.pptx` and `<Template>.pdf`.
- `Source <Project>.md`, copied from the brief's source section.
- The logo and screenshots as PNG.
- `Request.md` with a `text` block to paste as the first message, then the steps for after.

The request names every attachment and its role, and states:

1. Language, audience and tone.
2. "Use only the information in the Source. Do not invent figures, clients, prices, market sizes or amounts."
3. "Use the template's layout, grid, type sizes and fonts (name them). Do not change the fonts."
4. The brand colors in hex and which element takes each.
5. The slide order, one idea per slide; keep the template's credits slide if its license asks for it.
6. "All text must be editable text, not images. Tables as native tables. Shapes as shapes, not screenshots."

The after steps: download the PPTX into the folder with a plain file name (no special dashes), note the time and the
number of corrections asked for, and tell the agent.

### 4. The user runs Claude Design

The user attaches the package, pastes the request, asks for corrections and downloads the PPTX.

### 5. Review the PPTX

```sh
python scripts/check_pptx.py deck.pptx
```

Then read it against this checklist:

- Every slide carries its text as text; no slide is a picture with little text.
- Tables and charts are native.
- Only the planned fonts appear, and each is a Microsoft 365 cloud font or embedded with all characters.
- No template placeholder text is left.
- The ZIP has no folder entries (cloud services can fail to open or co-edit such files).
- Every figure and claim is in the Source. Details that do not fit on a slide belong in the speaker notes.
- Export a PDF from PowerPoint and look at every page: nothing overflows its box or overlaps.

Expect Claude Design to rebuild the template's look with free shapes on one layout instead of reusing the template's
layouts and placeholders. The deck looks right, but changes cannot be made once for every slide. Mention it; it rarely
matters for a one-off deck.

### 6. Embed the fonts in PowerPoint

Open the deck in PowerPoint, turn on "Embed fonts in the file" with "Embed all characters (best for editing by other
people)", and save. On Windows it is under File > Options > Save; on Mac, look for the same options in PowerPoint's
settings. Run `check_pptx.py` again: no font issue and no folder entries should remain.

### 7. Export the PDF

Export the final PDF from PowerPoint. Never deliver the PDF an AI tool downloads: some are one image per page with an
OCR text layer. `pdffonts deck.pdf` should list real fonts, not "Glyphless".

## Rules

- The Source holds the facts; the request holds the form. A fact missing from the Source does not reach the deck.
- The template original is never edited.
- A font outside the Microsoft 365 list is always reported to the user before it is used.
- The final PPTX has every non-Office font embedded with all characters.
- The final PDF comes from PowerPoint.

## References

- `scripts/check_pptx.py`: run it on the template in step 2, on any font file you are about to install, and on the
  downloaded deck in steps 5 and 6. Its list of Microsoft 365 cloud fonts holds only fonts checked by hand; a font
  missing from it is treated as needing embedding. `--self-test` checks the script itself.
