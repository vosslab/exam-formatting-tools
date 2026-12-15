# Usage

Use this repository to convert question sources into editable, styled DOCX assessments. Builders
publish documents, answer keys, previews, and review reports under `generated/`. They print the
location of the working YAML and media under `intermediate_files/`. Use `_temp/` for disposable
helper scripts.

## Quick start

Create a DOCX from an existing exam YAML. The DOCX converter does not overwrite an existing file,
so choose a new stem for another generic conversion.

```bash
mkdir -p generated
source source_me.sh && python3 converters/yaml_to_exam_docx.py \
    -i exam.yml -o generated/example_exam.docx
```

Export the DOCX to PDF outside the sandbox on this macOS host because the command launches
LibreOffice:

```bash
bash converters/docx_to_pdf.sh generated/example_exam.docx generated 150
```

DOCX is the editable format; PDF is the review and print format. Page count and final pagination
are post-processing decisions, outside this builder's scope.

## Genetics Final draft

Run the dedicated builder from the repository root to create a fresh randomized review draft:

```bash
bash builders/build_genetics_final.sh
```

The builder publishes the completed artifacts to `generated/`.

- `genetics_final.docx`: editable student booklet with a Fun Points page.
- `genetics_final_sharable.docx`: editable colleague-sharing copy with a removable Mac font
  installation note.
- `genetics_final.pdf`: PDF export of the student booklet.
- `genetics_final-table-fonts.csv`: smallest and largest captured table text at its print size.
  Entries below 9 pt are flagged for review.
- `genetics_final-key.txt`: instructor answer key.

Both DOCX files have fully embedded fonts and are editable. The builder prints the location of
its working YAML and media under `intermediate_files/`. Each run gets its own directory. Save
manual edits under a distinct filename before rebuilding. Make the final editorial selection
after generation and retain exactly 100 ZipGrade rows.

The current task list covers Topics 01 through 09 and includes a topology comparison in Topic 11.
The number of answer rows in a draft depends on the selected tasks and generated questions.

## Fun Points page

`builders/add_exam_fun_points_page.py` is reusable for exams in any course. It appends a new page
with Disney matching, an open-answer riddle, mental rotation, and a procedural puzzle, plus their
key entries. Apply it only to a freshly generated base DOCX and key because it appends content each
time it runs:

```bash
source source_me.sh && python3 builders/add_exam_fun_points_page.py \
    generated/example_exam.docx generated/example_exam-key.txt
```

The Genetics Final builder already performs this step. The Fun Points maximum is one point, even
when students answer more than one item.

## Share an editable copy

Every DOCX build embeds the full static Atkinson Hyperlegible Next and Mono faces, including bold
and italic styles, with Noto Sans for Greek notation. To add the colleague-facing Mac installation
note, make a separate sharing copy:

```bash
source source_me.sh && python3 converters/make_editable_exam_copy.py \
    generated/example_exam.docx generated/example_exam_sharable.docx
```

The note explains that Font Book installation is optional because the fonts are embedded, but it
helps Word keep the intended typography while a colleague edits the document. Delete the note from
the sharing copy before printing if it is not wanted.

## Convert question sources

Convert saved BBQ text into YAML and an answer key:

```bash
mkdir -p intermediate_files
source source_me.sh && python3 converters/bbq_to_exam_yaml.py \
    -i questions.txt -o intermediate_files/questions.yml
```

Build a task-CSV exam with the columns `subject,topic,script,flags,input`. Use the
`flags` column for generator options and `input` for the optional source file.
Add `notes` for editorial comments or `layout` for a fixed number of choice columns.
The converter detects the format from the file each generator writes. A BBQ text
file supplies one usable question. A chain JSON file supplies one complete group
with a shared setup. Exam mode skips BBQ generators that cannot supply a question
compatible with ZipGrade's A-E choices.

```bash
source source_me.sh && python3 converters/bbq_tasks_to_exam_yaml.py --exam \
    --title "Example exam" -i tasks.csv -o intermediate_files/example_exam.yml
```

See [../assessment_styles/YAML_EXAM_FORMAT.md](../assessment_styles/YAML_EXAM_FORMAT.md) for the
YAML schema and [CHOICE_FORMATTING.md](CHOICE_FORMATTING.md) for choice layout.

### Shared-setup question chains

Point `script` at a generator that writes chain JSON. The converter uses the first complete
chain from the output and places the setup once. Parts stay in order, and matching prompts
may reuse a letter. The same A-E limits apply in exam mode, and an incompatible chain stops
the build with a task-level error. [BPQ chain authoring guide](https://github.com/vosslab/biology-problems/blob/main/docs/QUESTION_CHAIN_FORMAT.md)

## ZipGrade check

Author manually graded short answers in their own section in the exam YAML before building
the DOCX. See [../assessment_styles/YAML_EXAM_FORMAT.md](../assessment_styles/YAML_EXAM_FORMAT.md)
for the `FIB` example. Short answers restart numbering and are skipped by ZipGrade.

Check a chosen final YAML before formatting it. The validator reports both incompatible questions
and choices that may be manually simplified; it does not alter the original file.

```bash
source source_me.sh && python3 converters/validate_zip_grade_yaml.py \
    -i intermediate_files/example_exam.yml
```

Use `yaml_to_exam_docx.py --zip-grade` only when a filtered review DOCX is useful. It excludes
nonconforming rows rather than changing a distractor automatically.
