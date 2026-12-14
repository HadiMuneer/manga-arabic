# Quality checks without another translation

Usually there is no English or Arabic version to compare with. A reference catches
meaning errors and flat lines; without one, these checks replace it. Run them per batch,
and the heavier ones per chapter.

## Per batch

1. **Fidelity diff, written out.** For each line, compare the Arabic with the source and
   ask: what did I add, drop or change? Write any deliberate change in the glossary or
   the uncertainty log. This is translation.md's pass 4, made explicit because no reference will catch it.
2. **Back-translation spot check.** For the 3–5 hardest lines on the page (jokes, double
   meanings, plot facts, split sentences), translate the Arabic back literally and compare it with
   the source. If the back-translation says something the source doesn't, rewrite.
3. **Cold read as a reader.** Read the rendered page as an Arab reader with no source:
   does every pronoun resolve, does each speaker sound like their voice sheet, and does the page flow?
4. **Uncertainty log.** Append each line you weren't sure of to `work/uncertain.md`:
   page, bubble, source text, your Arabic, why you're unsure (illegible, ambiguous speaker,
   pun, cultural reference, slang you couldn't place) and your confidence. Don't hide doubt.

## Per chapter

5. **Consistency grep.** Every glossary term, name spelling and refrain is written the same
   way in all scripts (`grep -r` over `script/`). Fix the variants.
6. **Voice pass.** Each recurring character's lines in sequence, against `VOICES.md`.
7. **Split-sentence and page-turn pass.** Every sentence over 3+ bubbles or a page turn
   keeps its beat in the right bubble.
8. **Facts the story will reuse.** Names, dates, places, numbers and who knows what.
   Cross-check them across chapters; a later page may contradict an early mistake.

## External help (facts, not translations)

- **Official names and terms:** search the web for the series' official spelling of names,
  places and techniques, and for an established Arabic spelling if one exists. Use
  wikis and databases for facts and readings. Don't read or copy other translations' dialogue.
- **Real-world references:** historical events, people, songs and films the story cites.
  Check them before writing a footnote.

## Independent review

- **Second reviewer:** if the user agrees to it, give a fresh reviewer (a subagent, or a
  new session) the source page and the Arabic, and ask only "list meaning errors, unclear
  lines and voice breaks". Don't share your reasoning, so it judges cold. Treat its
  findings as claims to verify, not as fixes.
- **Native-speaker check:** the user is the final judge. Show the pilot pages, plus
  `work/uncertain.md` at each chapter end, and ask specifically about tone and the uncertain lines.

## What this can't catch

Without the original and without a reference, readings of illegible text, unknown slang
and deliberate ambiguities stay uncertain. Say so in the report, and point to the
uncertainty log rather than claiming certainty.
