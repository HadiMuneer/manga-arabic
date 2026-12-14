---
name: manga-arabic
description: Localise manga, manhwa, manhua, webtoons and comics into natural Modern Standard Arabic, end to end. Covers reading the raw (Japanese, English, Korean or Chinese), translating, cleaning text out of bubbles, typesetting shaped right-to-left Arabic, sound effects, footnotes, covers, quality checks and packing a CBZ. Use it whenever the user gives manga or comic pages, a CBZ/CBR/ZIP volume or a folder of scans and wants them in Arabic (تعريب مانغا، ترجمة مانجا، ترجمة كوميكس), wants cleaning or typesetting of Arabic onto pages, wants to continue an Arabic manga project, or wants to compare an Arabic manga translation with another one. Works with or without an existing English or Arabic translation to compare against.
---

# Manga → Arabic localisation

Built from a full two-volume project (Billy Bat, 428 pages, English digital raws,
Fusha) and its post-mortem. The pipeline: **import → set up the project → pilot → batch
loop (read, translate, typeset, review) → finishing passes → pack**. Every rule here
exists because skipping it cost a re-render.

Read these before starting, and again on resume:
- `references/translation.md`: priority order, the five passes, cold-read checklist, split sentences, refrains. **Always.**
- `references/voices.md`: voice sheet, rough Fusha for street characters, slur policy. **Always.**
- `references/typesetting.md`: block options, cleaning, sound effects, placing boxes, pitfalls. **Always.**
- `references/japanese-source.md`: when the raw is Japanese (or Korean/Chinese).
- `references/no-reference-qa.md`: when there is no other translation to compare with (the usual case).
- `references/compare-with-reference.md`: when an English or Arabic translation exists.

## 0. Resume or start?

- A `GLOSSARY.md` and `script/batches/` in the project folder mean work is in progress.
  Read `GLOSSARY.md`, `VOICES.md`, `work/uncertain.md` and any progress note or memory,
  then continue the batch loop (§3) from the first page with no `output/` render.
- Otherwise start a new project (§1).

## 1. Set up a project

1. `python <skill>/scripts/setup.py` once per machine: installs the Python packages
   (opencv, numpy, pillow, uharfbuzz, freetype-py) and downloads the LaMa model. Fonts ship
   in `<skill>/fonts` (all OFL).
2. Make a project folder (e.g. `~/<title>-arabic`) and run every script from its root.
3. `python <skill>/scripts/import_volume.py v01 "<path to cbz or folder>"`. Look at the
   contact sheets in `work/sheets/` to see the structure: covers, chapter titles,
   colour pages, wordless pages, ads, back matter.
4. Settle these with the user, with a recommended default for each, and write them into
   `GLOSSARY.md` (copy `assets/GLOSSARY_TEMPLATE.md`):
   - **Source language:** translate from the original when the user has it. Japanese raws are better than an English translation.
   - **Register:** Fusha by default; rough characters get spoken-style Fusha (voices.md). A dialect only on request.
   - **Honorifics** (Japanese sources): keep them (سان، كن، تشان) or adapt them (japanese-source.md).
   - **Sound effects:** redraw in Arabic where the background allows, and label them over dense art.
   - **Slurs and offensive language:** keep the author's intent, or soften (voices.md).
5. Fill `VOICES.md` (copy `assets/VOICES_TEMPLATE.md`) after reading the first chapter,
   before translating it.
6. **Pilot:** 3–5 varied pages (dialogue, text over art, heavy sound effects, a cover).
   Show the user the renders and wait for approval. Their reaction sets the bar.

## 2. Tools (run from the project root)

| Command | Use |
|---|---|
| `scripts/grid.py v01 page010 page011` | 1333-px previews with a 100-px grid in `work/grid_*.jpg`. **Measure every box on these.** |
| `scripts/batch.py v01 script/batches/v01_010.json` | writes page scripts, cleans, typesets, renders `output/v01/*.png` and `work/review.jpg` |
| `scripts/typeset.py v01 page010` | re-render one page from `script/v01/page010.json` |
| `scripts/montage.py v01 page010 page012` | review sheet of chosen rendered pages |
| `scripts/detect.py v01 page010` | auto-finds white bubbles. A hint only; it fails on screentone |
| `scripts/pack.py v01 "Title"` | packs `output/v01` into a CBZ and warns if pages are missing |

Batch format, block options and page keys are documented in `references/typesetting.md`.

## 3. The batch loop: four pages at a time

1. `grid.py` the next four pages and read them (and the previous page, for context).
2. **Page brief** for each: speakers, addressees, gender and number of the people addressed,
   reading order, sentences split across bubbles, sound effects, signs, refrains.
3. Translate with the five passes (translation.md) and the voice sheet. Log every line
   you are unsure of in `work/uncertain.md` (no-reference-qa.md).
4. Write `script/batches/<vol>_<first page>.json` with the Write tool, using box
   coordinates read off the grid.
5. Run `batch.py`, then **look at `work/review.jpg`**. Fix every `NO FIT`, `LEFTOVER` and
   visible defect before moving on (typesetting.md §pitfalls). Crop suspicious areas at full
   size; review sheets hide small leftovers.
6. Add new names and terms to `GLOSSARY.md` as you meet them. Update the progress note or
   memory with the next page, so a fresh session can resume cold.

Keep each batch file's page scripts authoritative: re-running a batch overwrites
`script/<vol>/<page>.json`, so edit the batch file and the page file together, or only the batch file.

## 4. Finishing passes (per volume)

1. **Voice pass:** reread each recurring rough character's lines against `VOICES.md`.
2. **Split-sentence pass:** check every sentence spread over 3+ bubbles or a page turn.
3. **Consistency:** grep the scripts for each glossary term and refrain, then fix variants.
4. **Uncertain lines:** resolve `work/uncertain.md`, or hand the remaining items to the user.
5. Covers, credits, back matter, and every wordless page rendered (an empty block list).
6. `pack.py`, and check the page count matches the source.

## 5. Report

Give the CBZ paths and page counts. State what you checked by eye and what you didn't,
and list known weak spots: sound effects left drawn, small bubbles, uncertain lines. Remind
the user that scans of licensed works are for personal use.
