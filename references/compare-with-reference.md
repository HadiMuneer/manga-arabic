# Comparing with an existing translation

Use this when an English or Arabic translation exists (an official release, or a fan
version the user points to): on the pilot pages, and again whenever the user questions
quality.

## Method

1. **Line up the same pages.** Build three-column sheets at the same scale: source |
   reference | ours. Never judge lettering size from small review sheets or screenshots;
   one wrong call ("their text is bigger") came from comparing at different scales.
2. **Judge each line against the source,** using the priority order in translation.md.
   Name the winner and the reason: meaning, clarity, voice, fit, mechanics.
3. **Look for patterns, not single lines.** In Billy Bat the patterns were:
   - The reference read better because it wrote for an Arab reader (clear referents, punchy wording).
   - It lost on fidelity: invented facts, changed actions, dropped details, cut lines.
   - Ours lost on cold-read failures (calques, unclear pronouns) and on weakening lines to fit.
4. **Turn each loss into a rule** in the skill or the project glossary, then fix the affected lines everywhere.
5. **Fix in your own words.** Learn the method; never copy the reference's wording. It
   belongs to its translators, and a shared phrase is only fine where the source leaves one obvious translation.

## Two cautions

- **If the source is itself a translation,** a difference may come from the original. Judge
  "faithful to our source", and say that's the limit unless the original is available.
- **Offensive language:** compare the softened and hard options line by line against the
  exact source wording, choose per line, and write a third version if neither keeps both the force
  and the meaning (voices.md).

## Getting the reference

- **Pages the user downloads:** fine. Store them in `reference/` and use them for comparison only.
- **Public sites with an API** (such as MangaDex): fetch with a clear user agent, keep the
  request rate low, and download only the chapters you compare.
