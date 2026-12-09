# Assessment creation and styling

This folder holds documentation and formatting configuration used to create assessments.
Its scope includes shared assignment, exam, and quiz conventions, presentation, question-selection decisions,
coverage planning, scoring decisions, and outstanding questions for individual assessments.
Despite the folder name, it covers more than visual styling.

## Scoring for every class

For all assignments, exams, and quizzes, each matching prompt is worth 0.5 point
(four matches = two points). Each MC or MA question is worth one point.
Numbered answer rows remain separate from the point total. The shared DOCX converter
calculates this total automatically unless an explicit `total_points` override is supplied.
Keep point values out of assessment titles and section headings. Put scoring information
in the score line or instructions.

For assessments using ZipGrade, also count the numbered answer rows: the form has
100 rows maximum. Each matching prompt consumes one row, and each MC/MA question
consumes one row, even when multiple letters are selected. Four matches therefore
use four rows but earn two points. Report both row count and point total when planning
an assessment; neither the number of question blocks nor the point total measures
answer-sheet capacity.

## Contents

- [YAML_EXAM_FORMAT.md](YAML_EXAM_FORMAT.md): canonical assessment YAML fields and examples.
- [EXAM_STYLE.md](EXAM_STYLE.md): general exam conventions, ZipGrade requirements, and shared
  DOCX formatting details.
- [QUIZ_STYLE.md](QUIZ_STYLE.md): general quiz presentation and scoring conventions.
- [GENETICS_EXAM1.md](GENETICS_EXAM1.md): selection, coverage, and decisions for Genetics Exam 1.
- [GENETICS_FINAL.md](GENETICS_FINAL.md): question selection and draft build for the Genetics Final.
- [GENETICS_QUIZ3.md](GENETICS_QUIZ3.md): generated shared setups, multipart progression,
  saved versions, and next-year regeneration for Genetics Quiz 3.
- [exam_styles.yaml](exam_styles.yaml): machine-readable formatting values used by the converters.

Put reusable guidance and assessment-specific creation notes here. Keep general conventions in
the exam and quiz guides; use separate assessment documents for their particular decisions.

Related resources have their own homes: [task_files/](../task_files/) holds question-selection
CSVs, [builders/](../builders/) holds assessment build commands, and
[converters/](../converters/) holds general conversion and validation commands.
[docs/](../docs/) holds general repository and tool documentation.

Reference full BPW task catalogs directly under
`~/nsh/PROBLEMS/biology-problems-website/task_files/`; do not mirror them here.
Local task CSVs hold only assessment-specific selections and settings.

## Reference archive names

Use `final` for a cumulative semester exam, regardless of how many earlier exams there are.
Use numbered labels for the other exams. Identify coverage from titles and content.

| Course | Exam sequence | Last exam's coverage |
| --- | --- | --- |
| Biochemistry (BCHM 355/455) | `exam1`, `exam2`, `final`, or `exam1`, `final` | Cumulative semester final |
| Cellular and molecular biology (BIOL 301) | `exam1`, `exam2`, `exam3` | `exam3` covers the last third of the course |

Existing midterm files keep `exam1` for now; choosing between `exam1` and `midterm`
for a course's single midsemester exam remains open.

Name past exams in `ARTIFACTS/` and `past-exams/` as
`YEAR_semester_coursename_testname_part.ext`, omitting the part when unnecessary.
Use underscores between fields and hyphens within fields. Use the exam's own year and
semester; use `undated` or `unknown` when unestablished. An export date or the folder
where an old exam was reused does not establish its date. Examples:
`2019_fall_genetics_exam1.pdf`, `2026_spring_biochemistry_exam1.docx`, and
`2019_fall_biochemistry_final_part-a.pdf`. Corresponding PDF, DOCX, and ODT files share a stem.
Keep the current corrected copy under the plain name. Retain distinct forms and parts
with qualifiers such as `form-a` or `part-a`; remove superseded copies and workflow labels.
See the [past-exam index](../past-exams/README.md) for courses and searchable text.

This is a working collection of past exams, rather than a history of edits. Check exam
titles and content when consolidating copies reused across course folders. Checksum
ledgers, rename maps and fidelity records are not part of the collection.
