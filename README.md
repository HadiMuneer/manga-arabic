# manga-arabic, a Claude skill

Localises manga, manhwa, manhua and comics into natural Modern Standard Arabic:
translation, cleaning, typesetting, sound effects and CBZ packing.

## Install in Claude Code (full workflow, with the tools)

1. Clone this repo into your skills folder:
   `git clone https://github.com/HadiMuneer/manga-arabic ~/.claude/skills/manga-arabic`
   (Windows: `C:\Users\<you>\.claude\skills\manga-arabic\`), so `SKILL.md` sits directly inside.
2. Install Python 3.10 or newer, then run once: `python ~/.claude/skills/manga-arabic/scripts/setup.py`
   - This installs opencv, numpy, pillow, uharfbuzz and freetype-py, and downloads the LaMa inpainting model (~200 MB) to `~/.cache/manga-arabic/`.
   - Repainting art (LaMa) needs PyTorch (https://pytorch.org). An NVIDIA GPU is much faster; a CPU works but is slow. Ordinary speech-bubble cleaning works without it.
3. Restart Claude Code and ask, for example: "translate this manga into Arabic: <path to CBZ>".

## Install in the Claude app (claude.ai)

Settings → Capabilities → Skills → upload a zip of this folder (code execution must be on). In the app,
the translation method and checks work fully. The typesetting scripts need Python
packages and a ~200 MB model download, which the app's sandbox may not allow, so use
Claude Code for full page rendering.

## Contents

- `SKILL.md`: the workflow
- `references/`: translation, voices, typesetting, Japanese raws, quality checks with and without a reference
- `scripts/`: setup, import, grid previews, batch render, review sheets, pack
- `fonts/`: Almarai, Scheherazade New, Amiri, Lalezar (SIL Open Font License; licence files included)

Scans of licensed manga are for personal use; don't redistribute translated pages of works you don't have the rights to.

For games, apps and other software, see the companion skill
[arabic-localise](https://github.com/HadiMuneer/arabic-localise).

## License

Code and docs: MIT, see [LICENSE](LICENSE). Fonts in `fonts/` keep their own SIL Open Font License (files included).
