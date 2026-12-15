# Code architecture

This repository converts course-question sources into a canonical exam YAML
format and then renders editable, printable DOCX exams. The Genetics Final
builder is the current complete assessment example. Python commands use
`source source_me.sh && python3 ...`.

## Overview

- [../converters/](../converters/) provides reusable command-line format
  conversions and validation.
- [../builders/](../builders/) composes course-specific workflows from those
  converters.
- [../ef_tools/](../ef_tools/) contains the reusable parsing, layout, image,
  font, and DOCX code. It does not import converter entry points.
- [../assessment_styles/exam_styles.yaml](../assessment_styles/exam_styles.yaml)
  supplies document-wide fonts, margins, spacing, image limits, and choice
  layout settings.
- [../task_files/](../task_files/) selects external BPQ generators. The
  question-writing source remains in the sibling `biology-problems` checkout;
  this repository does not duplicate BPQ banks.

## Major components

### Task CSV generation

[../converters/bbq_tasks_to_exam_yaml.py](../converters/bbq_tasks_to_exam_yaml.py)
reads a task CSV, resolves the BPQ aliases in
[../bbq_settings.yml](../bbq_settings.yml), runs generators, detects BBQ text or
chain JSON from the output file, and
writes canonical YAML, an answer key, and captured media. In `--exam` mode it
uses [../ef_tools/zip_grade.py](../ef_tools/zip_grade.py) to retain only
ZipGrade A-E-compatible questions.

[../task_files/genetics_final.csv](../task_files/genetics_final.csv) is the
five-column selection for the Genetics Final. Its topic strings become explicit
`Topic NN.` headings. BPQ owns the generated question content and authored table styling.

### DOCX rendering

[../converters/yaml_to_exam_docx.py](../converters/yaml_to_exam_docx.py)
is the shared YAML-to-DOCX renderer. It delegates document construction to
[../ef_tools/docx_builder.py](../ef_tools/docx_builder.py), choice and matching
layouts to [../ef_tools/docx_choice_builder.py](../ef_tools/docx_choice_builder.py),
and image sizing to [../ef_tools/docx_images.py](../ef_tools/docx_images.py).
It can render preserved table images or the opt-in native-table path in
[../ef_tools/docx_table_builder.py](../ef_tools/docx_table_builder.py).

Image placement is question-aware, not a single fixed scale. A two-column
image-choice question can narrow its own drawing sizer; very wide, unshared
setup images use the printable page width; and setup tables or images wider
than three inches are centered. Image-choice strips preserve a scale shared
with their setup where that comparison matters.

### Fonts and editable sharing

[../ef_tools/docx_fonts.py](../ef_tools/docx_fonts.py) embeds the bundled static
font faces allowed for editable embedding. The configured prose and sequence
fonts are Atkinson Hyperlegible Next and Atkinson Hyperlegible Mono; Noto Sans
is included for Greek glyph coverage.

[../converters/make_editable_exam_copy.py](../converters/make_editable_exam_copy.py)
creates the colleague-facing copy. Both outputs are editable DOCX files; this
copy reapplies the full-font embedding and prepends a removable Mac installation
note explaining the fonts and how to install them.

### Fun Points page

[../builders/add_exam_fun_points_page.py](../builders/add_exam_fun_points_page.py)
appends a page-break-separated bonus page and extends the answer key. It uses
the same BPQ invocation and parsing path as the scored questions for a Disney
matching set, riddle, mental-rotation item, and procedural puzzle. The BPQ
sources, including the riddle YAML and `riddle_train.svg` artwork, are in the
sibling `biology-problems` repository rather than this one.

## Data flow

The Genetics Final builder is the reference end-to-end route:

```text
task_files/genetics_final.csv + bbq_settings.yml
    |
    | converters/bbq_tasks_to_exam_yaml.py --exam
    v
generated/genetics_final.yaml
generated/genetics_final-key.txt
generated/genetics_final_files/
    |
    | converters/yaml_to_exam_docx.py
    v
generated/genetics_final.docx
    |
    | builders/add_exam_fun_points_page.py
    | converters/make_editable_exam_copy.py
    v
generated/genetics_final_sharable.docx
    |
    | converters/docx_to_pdf.sh
    v
generated/genetics_final.pdf
```

[../builders/build_genetics_final.sh](../builders/build_genetics_final.sh)
implements that route and intentionally produces more than 100 scored rows for
editorial trimming. It removes only the preceding draft DOCX and its associated
media directory before rebuilding. Assessments, previews, renders, and review
artifacts belong directly in `generated/`; `_temp/` is only for disposable
scratch scripts.

The PDF export calls LibreOffice through
[../converters/docx_to_pdf.sh](../converters/docx_to_pdf.sh). On this macOS
host, run that builder or export command outside the sandbox.

Other input converters, including
[../converters/html_to_exam_yaml.py](../converters/html_to_exam_yaml.py) and
[../converters/docx_to_exam_yaml.py](../converters/docx_to_exam_yaml.py), emit
the same YAML shape and therefore use the same rendering route.

## Testing and verification

- Run the fast suite with `source source_me.sh && python3 -m pytest tests/ -q`.
- [../tests/test_bbq_task_exam_pipeline.py](../tests/test_bbq_task_exam_pipeline.py)
  exercises a synthetic task CSV through YAML, answer-key, and DOCX output.
- [../tests/test_yaml_to_exam_docx_matching.py](../tests/test_yaml_to_exam_docx_matching.py)
  covers mixed statement media and matching output.
- [../tests/test_choice_measurement.py](../tests/test_choice_measurement.py)
  and [../tests/test_layout.py](../tests/test_layout.py) cover text measurement
  and choice-tab geometry.
- [../tests/e2e/e2e_bbq_tasks_quiz.py](../tests/e2e/e2e_bbq_tasks_quiz.py) is
  the real-generator workflow and runs outside the ordinary pytest lane.

Representative DOCX and PDF output still needs visual review in LibreOffice
after changes to fonts, page geometry, or image placement.

## Extension points

- Add a new input converter under [../converters/](../converters/) and emit the
  schema in [../assessment_styles/YAML_EXAM_FORMAT.md](../assessment_styles/YAML_EXAM_FORMAT.md).
- Add shared parsing or rendering behavior under [../ef_tools/](../ef_tools/)
  with focused tests under [../tests/](../tests/).
- Add an assessment build recipe under [../builders/](../builders/) and its
  curated selection under [../task_files/](../task_files/).
- Add assessment-specific coverage or presentation decisions under
  [../assessment_styles/](../assessment_styles/); keep general style values in
  [../assessment_styles/exam_styles.yaml](../assessment_styles/exam_styles.yaml).
- Add or revise biological wording, distractors, riddles, and bonus artwork in
  the sibling BPQ repository, then consume them through a task file or builder.
