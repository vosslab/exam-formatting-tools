# Exam style

These conventions apply to exams in every subject. Question selection belongs in the assessment's
task CSV; scope and coverage decisions belong in its selection notes. The shared DOCX formatting
reference below applies to both exams and quizzes. [exam_styles.yaml](exam_styles.yaml) holds
the machine-readable values.

## Questions and answer sheets

- Quizzes and exams do not permit calculators. Show the arithmetic and its evaluated result
  in calculation choices so students choose the correct setup without lengthy computation.
- Use ZipGrade-compatible questions with at most five lettered choices: A, B, C, D, E.
  This limit includes matching answer banks and multiple-answer questions in scored exam rows.
  Separate Fun Points matching banks are outside ZipGrade and may contain more choices.
- Prefer MATCH over WOMC when both assess the same content.
- Choose the version that covers the required material without repeating narrower variants.
  Retain separate questions when they assess different reasoning.
- Number answers continuously across sections. Each matching prompt uses one numbered row;
  a matching block heading shows its range, such as `Q12-15.`.
- Keep within the ZipGrade form's 100-row capacity, independently of the point total.
  Each matching prompt uses one row; each MC/MA question uses one row, including MA
  questions with multiple selected letters. Report both rows used and points.
- State when students must select multiple answers, and list every correct letter in the key.
- Apply the shared scoring rule for all assignments, exams, and quizzes in every class:
  each matching prompt is 0.5 point (four matches = two points); each MC/MA question is one point.
  Numbered answer rows and grading totals are separate counts.

## Presentation

- Show the assessment title, student name line, and score line on the first page.
- Group questions under clear chapter or topic headings.
- Keep point values out of titles and headings; use the score line or instructions.
- Keep a question's stem, figures, choices, and matching prompts together when they fit on a page.
  A question taller than a page can flow across pages.
- Use one choice per line when longer choices are difficult to read in columns.
- Keep figures, sequence direction labels, tables, and matching blanks legible at print size.
- Include page numbers and student identification on later pages. Inspect the rendered PDF.

## Generation workflow

Use a short, flat shell script: generate YAML and key, validate, build DOCX, export PDF.
Common tools own formatting, pagination, validation, and conversion. Assessment scripts contain
the input paths and requested options; they do not implement document-processing logic.

- Generate with `bbq_tasks_to_exam_yaml.py --exam`.
- Validate with `validate_zip_grade_yaml.py` before building the document.
- Render with `yaml_to_exam_docx.py --keep-questions-together`.
- Export with `bash converters/docx_to_pdf.sh FILE.docx OUTPUT_DIR [DPI]`.

Review skipped tasks separately: a valid A-E document can still have missing coverage.
Preserve the generated YAML, media, and answer key when editing the document; rerunning the
generators selects new random questions. See [USAGE.md](../docs/USAGE.md) for exact commands and
[YAML_EXAM_FORMAT.md](YAML_EXAM_FORMAT.md) for data fields.

For cut-apart duplex handouts, use `yaml_to_exam_docx.py --duplex-cut` with
`document_type: handout` and one section per sheet side. Give each section two questions
in top-to-bottom order and omit section headings and shared setup. The converter repeats
the handout title and places a guide at the page midpoint. Review the PDF to confirm
that both questions fit their halves.

## Shared DOCX formatting

These settings apply to both exams and quizzes.

### Base styles

| Style | Size | Weight | Main use |
| --- | ---: | --- | --- |
| Normal | 10pt | normal | Default body text and table content |
| Heading 1 | 18pt | bold, left-aligned | Exam title |
| Exam Heading 2 | 14pt | bold italic | Major section labels |
| Chapter Heading | 13pt | bold, purple | Topic or chapter headings |
| Header | 8pt | normal | Page number, date, and student line |

Regular text, headings, choices, and page headers use Atkinson Hyperlegible Next. Generic
monospace spans and inline `<code>` and `<tt>` text use the Regular face of Atkinson
Hyperlegible Mono. The DOCX embeds complete static faces of both Atkinson families and the Noto Sans fallback,
including regular, bold, italic, and bold italic, so later editing can use additional characters.
Installing the fonts locally is still useful for consistent editor behavior; the Genetics Final
sharing copy includes Mac installation instructions. An instructor can set `choice_font` on an
individual question in exam YAML.
Page margins are 0.6 inches, and the header distance is 0.3 inches.
Greek notation uses the `Exam Symbols` character style with Noto Sans as its glyph fallback.

### Question styles

#### Question Heading

Question Heading is 11pt regular text with a 0.2 inch left indent and a -0.2 inch hanging indent.
The complete question label (for example, `3.` or `Q1-3.`) has a black rectangular outline with a
2pt border and 2pt padding. It keeps the question lead-in with the following content, with 0.12
inches before and 0.05 inches after.

#### Question Follow

Question Follow inherits Question Heading and removes the leading space. It is also regular and
non-italic. The builder selects it after a chapter heading, image, or table, and for subsequent
hard-break paragraphs within one question stem, so consecutive question text stays compact.

#### Matching Prompt

Matching Prompt is 11pt normal text with a 0.2 inch left indent and a -0.2 inch hanging indent. It uses 1.25 line spacing, 0.07 inches before, and tab stops at 0.5 and 3.5 inches for two-column prompt rows. A prompt may carry an image after its numbered blank.

### Choice styles

Choice paragraphs use 10pt text with a 0.26 inch left indent and a -0.16 inch first-line
indent. Labels start 0.10 inches inside the question edge; wrapped lines hang beneath the answer text.
The concrete `Choices 2` through `Choices 5` styles inherit the base Choice style and
receive these US Letter tab stops from `layout_tab_stops`:

| Columns | Tab stops in inches |
| ---: | --- |
| 2 | 3.75 |
| 3 | 2.43, 4.77 |
| 4 | 1.85, 3.60, 5.35 |
| 5 | 1.50, 2.90, 4.30, 5.70 |

The layout algorithm measures complete formatted answers in the installed font and compares them with the actual tab slots and right margin, reserving a half-em gap. It selects a concrete `Choices N` style. Long five-choice sets fall back to one choice per paragraph before text can wrap underneath a neighboring choice. Choice styles share zero spacing before and after; question styles supply separation. Changing a Choices style changes its tabs while retaining shared typography. Existing tabs and paragraph breaks still require manual rearrangement. Text and image choices use paragraph tab stops by default; the optional `--native-tables` mode uses the dedicated table backend for preserved simple HTML tables.

### Images and tables

- Ordinary setup images normally use the configured 5.6-inch fit box. Setup images and
  tables wider than 3 inches are centered; cell text keeps its existing alignment.
- A single setup graphic wider than 23:9 uses the smaller of twice its normal print width
  and the printable page width. Setup SVGs also respect the 200% limit in the ordinary
  image box. Both dimensions scale together. Explicit block `width_inches` remains
  authoritative. Diagram choices and multiple setup images keep their comparison scale.
- Captured table drawings use SVG CSS dimensions or recorded PNG density, multiplied by
  `table_image_scale`. Compact wide tables can use less enlargement to keep cell text close
  to question text. Grouped table captures use a 12 pt type ceiling, including captures stored
  as a plain image block. With `layout: 2`, oversized drawing choices and the setup use one
  common reduction factor to fit the 3.30-inch column budget. Other drawing rows that
  exceed their column budget stack at the existing scale.
- Ordinary image choices fit their column boxes. Wide strips use a separate full-width
  path when no explicit column count is supplied. Explicit two-column layouts also apply
  to captioned image choices. See [CHOICE_FORMATTING.md](../docs/CHOICE_FORMATTING.md).
- Native data tables remain editable Word tables. `--native-tables` is an optional backup
  for preserved simple HTML tables; nested and browser-positioned drawings retain captures.
- Chromium capture uses installed Atkinson fonts. DOCX embedding does not replace the
  generator's local font-installation requirement.

### Page header

Body pages use the Header style with page numbering, the exam date, and a student name line separated by configured tab stops. The first page receives a separate header configuration so the title and student information do not inherit the body-page header.

### Pagination

The DOCX CLI flag `--keep-questions-together` chains
the paragraphs of each question, including its figures, table content, choices, and matching
prompts. The builder uses the question's rendering boundaries, without recognizing printed
numbers or subject-specific heading text. A block taller than one page can still split.

`--page-break-sections` places a page break before the first paragraph
of each section after the first. The exam recipe uses question grouping, and the biostatistics
quiz recipe uses section breaks. Other recipes keep their existing pagination.

### Source of truth

Edit [exam_styles.yaml](exam_styles.yaml) for stable layout values. Keep document styles and shared text helpers in [../ef_tools/docx_builder.py](../ef_tools/docx_builder.py), answer and matching renderers in [../ef_tools/docx_choice_builder.py](../ef_tools/docx_choice_builder.py), image sizing and placement in [../ef_tools/docx_images.py](../ef_tools/docx_images.py), choice-width decisions in [../ef_tools/layout.py](../ef_tools/layout.py), and the exam field contract in [YAML_EXAM_FORMAT.md](YAML_EXAM_FORMAT.md). Use [../tests/test_docx_choice_styles.py](../tests/test_docx_choice_styles.py) and the focused builder tests for demonstrated style invariants.


### Style ownership in LibreOffice

Paragraph styles own reusable spacing, tabs, indentation, and writing-line spacing.
Choice Label and Exam Boilerplate character styles supply repeated label and first-page typography.
Table Text and Table Heading control native-table paragraphs. Question Heading Writing and
Question Follow Writing supply double spacing only for FIB_PLUS paragraphs containing writing blanks.
Answer Blank styles the standalone response line for a FIB short answer. The prompt uses the
regular question styles and boxed number. The Short Answer section begins at 1 on its own page
when it follows the selected-response section.
Scientific markup, explicit choice fonts, image baseline offsets, and question pagination remain
content-dependent formatting. The calibrated code-face handling remains explicit for LibreOffice.
Every inserted SVG or raster image has explicit zero edge distances; artwork-internal whitespace
is separate from image object margins.

Open the generated DOCX directly in LibreOffice Writer. PDF export does not require an ODT
intermediate or an ODT modification stage.
