# Bundled exam fonts

These upstream static TrueType faces are embedded in full in generated DOCX exams.
Each family includes Regular, Bold, Italic and Bold Italic; its license is in `ofl.txt`.
Font data is unchanged. Filenames are normalized for this repository.

| Directory | Family | Upstream source |
| --- | --- | --- |
| `atkinson_next/` | Atkinson Hyperlegible Next | [Google Fonts project](https://github.com/googlefonts/atkinson-hyperlegible-next/tree/main/fonts/ttf) |
| `atkinson_mono/` | Atkinson Hyperlegible Mono | [Google Fonts project](https://github.com/googlefonts/atkinson-hyperlegible-next-mono/tree/main/fonts/ttf) |
| `noto_sans/` | Noto Sans for Greek notation | [Noto Fonts project](https://github.com/notofonts/noto-fonts/tree/main/hinted/ttf/NotoSans) |

`ef_tools/docx_fonts.py` checks the embedding permissions, obfuscates the fonts as
required by Word's format, and sets the document to retain complete embedded fonts.
The Mono regular-face alias used by LibreOffice points to the same Mono font data.
No font download or font installation is needed to build the DOCX.

To install on a Mac, open the `.ttf` files in Font Book and click Install. These exact
faces are also available above, or download Next and Mono from
[Braille Institute](https://brailleinstitute.org/freefont/).
