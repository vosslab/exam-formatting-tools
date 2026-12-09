# Past exams

Searchable Markdown for the current corrected copies of past exams. Superseded copies
are removed; distinct forms and exam parts remain separate. Binary sources stay in
`ARTIFACTS/`, and the Markdown lives here in the Git-tracked collection.

## Courses

| Course | Codes | Texts |
| --- | --- | --- |
| [Genetics](genetics_exams_index.md) | BIOL 351/451 | 10 exams |
| [Biochemistry](biochemistry_exams_index.md) | BCHM 355/455 | 26 exams/drafts, 6 inventories, 1 scanned key |
| Cellular and molecular biology | BIOL 301 | 2 exams below |

## Filenames

Use `YEAR_semester_coursename_testname_part.md`, with an optional part or form:

- `2018_fall_biochemistry_exam1.md`
- `2019_fall_biochemistry_final_part-a.md`
- `2011_fall_biochemistry_exam1_form-b.md`

Underscores separate fields; hyphens join words inside a field. Source binaries use
the same stem with `.pdf`, `.docx` or `.odt`. The current version uses the plain name.
A combined exam may also have an editable source for only one part.
Course names are `genetics`, `biochemistry` and `cellular-molecular-biology` for the
courses above; other courses should use their own name or course code.

Use `final` for cumulative semester exams. BIOL 301's noncumulative third exam uses
`exam3`. Course sequences and the open midterm naming choice are documented in
[assessment_styles/README.md](../assessment_styles/README.md).

Use `undated` for an unestablished year and `unknown` for an unestablished semester.
Identify exams from their titles and content; copying a file into another year's course
folder or re-exporting it does not establish a new administration date.

## Cellular and molecular biology

The covers identify 2020 exam 1 (chapters 2-7, 27) and 2018 exam 3 (chapters 16-19).
Their semester is not established; the 2026 PDF export dates are not exam dates.
BIOL 301 uses exam1, exam2 and exam3; exam3 covers only the last third of the course.

| Exam | Text | Source |
| --- | --- | --- |
| 2018 unknown cellular-molecular-biology exam3 | [Markdown](2018_unknown_cellular-molecular-biology_exam3.md) | `ARTIFACTS/2018_unknown_cellular-molecular-biology_exam3.pdf` |
| 2020 unknown cellular-molecular-biology exam1 | [Markdown](2020_unknown_cellular-molecular-biology_exam1.md) | `ARTIFACTS/2020_unknown_cellular-molecular-biology_exam1.pdf` |

## Reading the text

PDF text uses layout-preserving extraction; native documents use Pandoc Markdown.
OCR is used for the Blackboard inventories and scanned key. Question wording and
numbering are retained, including source mistakes. Figures, chemical drawings,
colors and handwritten answers require the binary source in `ARTIFACTS/`.
