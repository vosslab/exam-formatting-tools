# Choice formatting

Generated DOCX answer choices use named paragraph styles and tab-separated columns.
Open the DOCX directly in LibreOffice Writer to make final layout edits. PDF export does not
require an ODT intermediate. This guide describes automatic text-choice selection, the
style contract, and the separate image-choice path.

## Styles and editing

`Choice` is the shared base for `Choices 2` through `Choices 5`. The concrete styles inherit
10pt text, single line spacing, zero space before and after, and the same hanging indent.
Each concrete style defines its own column tab stops. Question styles supply separation
between question blocks; emitters do not override choice-row spacing.

The shipped settings place the first choice label 0.10 inches inside the question edge.
Wrapped choice text starts at 0.26 inches, using a -0.16-inch first-line indent.
`Choice Label` supplies the bold letter prefix. Scientific markup and explicit `choice_font`
values retain their intended character formatting.

Each generated row is a separate paragraph; choices within that row are separated by tabs.
Changing Choices 3 to Choices 2 changes the tab grid while preserving shared formatting.
It does not redistribute answers between existing paragraphs. Move the tabs and paragraph
breaks as needed when editing a choice group manually.

An explicit question-level YAML `layout: 1` through `layout: 5` bypasses automatic text
measurement. The task CSV's optional `layout` column supplies the same field. `layout: 1`
means one choice per paragraph, rendered with the concrete `Choices 2` style; the style
name alone therefore does not establish how many choices a paragraph contains.

## Measuring formatted answers

[../ef_tools/choice_measurement.py](../ef_tools/choice_measurement.py) measures every complete
text answer in points, including its bold `(A) `, `(B) `, or subsequent letter prefix.
Both ordinary `choices` and matching `choices_list` use this method when they contain text.

The measurement follows the rich-text parser used by the DOCX renderer:

- Decode HTML entities before measuring; markup itself contributes no width.
- Use `choice_font` when supplied, otherwise the configured primary font.
- Resolve regular, bold, italic, and bold-italic faces separately.
- Use the configured monospace family for code runs, and 8pt for small-text runs.
- Measure subscript and superscript glyphs at two-thirds of the run size. This allows
  some headroom above the roughly 58 percent observed in Writer PDF output. Color and background-color markup do not change width.
- Follow the renderer's text-run normalization: skip standalone hard-break segments and
  flatten remaining newlines to spaces.

Fontconfig's `fc-match` resolves the font file and face index. The index matters for named
instances of variable fonts: opening only the file can measure regular instead of bold.
Pillow loads that face at size 1000, then scales its measurements to the configured point size.
Font faces are cached across answers.

For each run, the measured width is the larger of its advance width and its ink extent,
including any left overhang. This accounts conservatively for italic glyphs extending past
their advance. The complete answer width is the sum of its label and formatted-run widths.
See [INSTALL.md](INSTALL.md) for fontconfig and font installation requirements.

## Calculating each tab slot

[../ef_tools/layout.py](../ef_tools/layout.py) checks candidate layouts using the page and
tab geometry prepared by [../ef_tools/style_loader.py](../ef_tools/style_loader.py).
Positions are relative to the left text margin; inches are converted at 72 points per inch.

```text
first_origin = (choice_indent + choice_first_line_indent) * 72
right_edge = (page_width - 2 * page_margin) * 72
starts = [first_origin] + [each candidate tab stop * 72]
ends = starts[1:] + [right_edge]
gap = choice_font_size / 2

column = answer_index % column_count
fits = answer_width + gap <= ends[column] - starts[column]
```

Every answer must fit its own slot. The check includes the final column, whose slot ends at
the right text margin, and repeats for subsequent rows.

The gap is half an em: 5 points at the shipped 10pt choice size. It leaves visible separation
and prevents an answer from ending exactly at the next tab stop. The same reserve is applied
at the right edge.

For example, the shipped Letter Choices 3 first slot starts at 0.10 inches and ends at
2.43 inches, giving 167.76 points of space:

| Complete answer width | With 5pt gap | Result |
| ---: | ---: | --- |
| 160pt | 165pt | Fits |
| 165pt | 170pt | Reject this candidate layout |

These are illustrative Letter values, not additional thresholds. Configuration and paper
adaptation determine the slots used by the algorithm.

## Selecting the row arrangement

Automatic layout measures each answer at its printed size and finds the fewest rows
that fit in the original order. Each row can use one to five slots. A single answer
can wrap across the full available width. Among arrangements with the same row count,
prefer the most evenly filled rows. If several are equally balanced, keep the previous
uniform grid when it fits, then prefer fuller
earlier rows. For example, four short answers followed by a long explanation can use
a four-column row followed by one full-width paragraph. Move or delete distractors
during editorial review only.

If an automatic arrangement puts a standalone choice before a later row, use one choice per
row so every letter shares the same left edge. Consecutive multi-choice rows can use different
column counts, and a final standalone choice can follow them.

## Image choices

Determine the picture dimensions first, including any shared drawing scale, fitted box,
or common row height. Reuse those dimensions when moving answers between rows.
The space required by an image answer is the larger of two measurements:

- The bold letter followed by the printed width of the picture.
- The formatted caption on its own line, when present.

A text alternative mixed into an image bank uses its label plus formatted text.
A wide strip can occupy a full row when necessary. Native Word tables follow their
separate renderer. All shared picture insertion paths explicitly zero image edge distances.

Captured answer drawings that each start within half the printable width can share a row
when their captions fit. The formatter measures the bold answer letters and shrinks the
drawings together by just enough to fit the tabs and right margin. The setup and answer
drawings share the adjusted scale.

An explicit `layout: 2` requests two columns for pedigree and chromosome choices,
including captioned images. When captured drawing choices are too wide, the converter
reduces `table_image_scale` for that question by one common factor. Its setup, matching
prompts and drawing choices keep their relative sizes. The two-column width budget is
3.30 inches; comparisons use the DOCX's integer length units to avoid rounding a fitting
image into the stacking path. Other column counts keep their existing fit/stack behavior.

Numbered matching prompts use two columns when every complete pair fits. A block of captured
drawings also pairs automatically when each drawing starts at no more than half the printable
width. The renderer makes room for numbered blanks by reducing all drawings by the same factor.
An odd final drawing keeps that scale on its own row. Wider drawings use the usual fit check.
An explicit `layout: 2` can request the same grid for a wider set of captured drawings.

For newly authored matching content, put short terms in the lettered choice bank and
longer descriptions next to the numbered blanks. The generic renderer preserves the
source orientation; reversing a bank also requires reversing its answer mapping. The
Fun Points builder does this explicitly for Disney's twelve title/clue pairs and prints
the title bank in two columns.

An "actual slot" means the configured DOCX geometry, not a slot measured from a rendered
LibreOffice page. Pillow and LibreOffice are different layout engines. Font substitution,
font-version differences, and glyph fallback can change the result. Explicit layout overrides
can also force a row that does not fit. PDF inspection remains the final visual check.

## Verification and troubleshooting

Use `yaml_to_exam_docx.py --table-font-report PATH.csv` to check captured HTML table text after
placement. The report includes captured setup tables and diagrams, choice images, and
matching prompts. It flags sizes below `sizes.table_minimum` in the exam styles. Font sizes
come from the browser capture, with superscripts and subscripts excluded from the range.
New captures carry those measurements in their SVG or PNG metadata. Paired setup tables
use the normal body font size for their largest text when space permits. When the wide
figure rule enlarges a compact setup table short of page width, its largest text limits
the enlargement toward the question font size. The table keeps at least its base scale
and enough width to meet the minimum font size when the available space permits.
The Genetics Final marks selected statement captures as data tables for a separate 10 pt
target. The 9 pt advisory continues to cover all captured visuals.

Use the same representative assessment YAML and media for before/after comparisons, so random
question generation does not obscure layout changes. Include short and long answers, matching
blocks, mixed regular/code text, and borderline multi-column rows. Review both the DOCX in
LibreOffice and the exported PDF.

Dated validation results belong in [CHANGELOG.md](CHANGELOG.md); they describe a particular
run rather than a guarantee for future documents.

If a row still overruns, retain the exact YAML and inspect its `layout` override, `choice_font`,
resolved font face, paper size, and tab positions before tuning the algorithm. Fix the selection
or measurement at its source rather than adding direct formatting to the generated paragraph.
Permanent coverage lives in [../tests/test_layout.py](../tests/test_layout.py) and
[../tests/test_choice_measurement.py](../tests/test_choice_measurement.py).

Formatting values live in [../assessment_styles/exam_styles.yaml](../assessment_styles/exam_styles.yaml).
See [../assessment_styles/YAML_EXAM_FORMAT.md](../assessment_styles/YAML_EXAM_FORMAT.md) for
input fields and [../assessment_styles/EXAM_STYLE.md](../assessment_styles/EXAM_STYLE.md) for
the broader assessment presentation rules.
