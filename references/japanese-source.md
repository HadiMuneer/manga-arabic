# Japanese (and other non-English) raws

Translate directly from the original into Arabic. Don't route through English in your
head, because that adds a second layer of drift. All the translation rules still apply. This
file covers what is different.

## Reading the raw

- **Vertical text (tategaki):** read top to bottom, columns right to left, bubbles right to
  left and top to bottom. Arabic is horizontal, so a tall narrow Japanese bubble needs short
  Arabic lines. Use `|` breaks, a slightly smaller size, or a wider `grow`.
- **Furigana** (small kana beside kanji) give the reading. Use them for names and rare words.
  They are tiny, so ask the user for the highest-resolution scans available.
- **Stylised, handwritten or very small text** is where reading errors happen. Crop and view
  at full size. If still unsure, log the line in `work/uncertain.md` with your best reading
  and confidence instead of guessing silently.
- **Length:** Japanese is dense, so Arabic is often longer than the bubble expects. Fix it with
  layout first (translation.md, pass 5), not by dropping meaning.
- **Korean (manhwa or webtoon) and Chinese (manhua):** same rules. Webtoons are long vertical
  strips; split them into page-height chunks for `grid.py` and keep panel order top to bottom.
  Most manhua and webtoons read left to right; confirm bubble order before writing.

## Things Japanese leaves out that Arabic needs

- **Dropped subjects and objects:** Japanese often omits who does what. Arabic verbs need
  person, gender and number, so recover them from the art and context. When it's genuinely
  ambiguous, log it.
- **Gender:** Japanese verbs don't mark it; Arabic must. Check who is speaking and who is
  addressed in every panel.
- **Plural:** Japanese rarely marks it («みんな» aside). Decide from the art.

## Speech style → Arabic voice

The source signals character through speech style. Map it into the voice sheet, not into
literal words.

| Japanese marker | Signals | Arabic voice |
|---|---|---|
| ore, -ze, -zo, rough commands | macho or rough | rough Fusha (voices.md) |
| boku, soft endings | gentle, younger male | plain, polite |
| watashi, desu/masu | neutral polite | standard Fusha |
| atashi, -wa, -no yo | feminine speech | feminine agreement plus a softer register; don't caricature |
| keigo (sonkeigo/kenjōgo) | deference | «سيدي»، «تفضّل»، «أرجو» |
| -ja, -nouja, washi | old man or archaic | courtly or old-fashioned Fusha |
| dialect (Kansai etc.) | regional colour | distinctive rough Fusha tics, not an Arab regional dialect |
| sentence-final ne, yo, na, ka | tone, not words | «أليس كذلك»، «ها»، «إذن», or leave them out; don't translate every particle |

## Names and honorifics

- **Name order:** keep the source order (family name first in Japanese) unless the series uses Western order.
- **Transliteration:** pick a spelling once and record it in the glossary. Common mappings:
  ka كا، ki كي، ku كو، ke كي، ko كو؛ sa سا، shi شي، su سو؛ ta تا، chi تشي، tsu تسو؛
  ha ها، hi هي، fu فو؛ ra را، ri ري، ru رو؛ ja جا، ji جي، jo جو؛ ga غا، gi غي، go غو؛
  ryo ريو؛ kyo كيو؛ n ن. Long vowels: ō → و, ū → و, ā → ا, ī → ي (Tōkyō → طوكيو).
  If an official or widely used Arabic spelling exists, prefer it (check the series' Arabic wiki or community).
- **Honorifics:** agree a policy at setup and apply it everywhere.
  - **Keep:** transliterate (سان، كن، تشان، ساما، سينباي) for Japan-set stories where
    relationships matter. Footnote each one on first appearance.
  - **Adapt:** use «يا سيد»، «يا آنسة» for -san; drop -kun and -chan or use diminutives; «سيدي» for -sama.
  - **Sensei:** «يا معلم» for teachers and masters, «دكتور» for doctors.
  - **Family terms:** onii-chan «أخي», onee-san «أختي» or «يا آنسة» for an unrelated young woman.

## Sound effects and mimetics

- **Giongo (actual sounds):** translate them as Arabic sounds (طق، بوم، ووووش).
- **Gitaigo (states with no sound):** these have no Arabic sound equivalent.
  - **シーン, silence:** «صمت», or leave the panel blank.
  - **ゴゴゴ, menace:** «ووووم» or «رهبة».
  - **ドキドキ, heartbeat:** «دق دق».
  - **ニコッ, smile:** a small label like «ابتسامة», or drop it.
  - **ジー, stare:** «تحديق».
  - Small or decorative ones over art: label them or leave them, following typesetting.md.
- Katakana sound effects are usually part of the art; follow typesetting.md (redraw only on plain backgrounds).

## Cultural references

Footnote what the plot or joke needs: foods, festivals, school-year structure, historical
figures, wordplay on kanji readings. Explain without lecturing, in one line.
