# Genetics final selection

The [Genetics Final task list](../task_files/genetics_final.csv) draws from the Biology
Problems Website genetics task files. The `source` column identifies the originating website
CSV and line or a Biology Problems supplement. The draft covers topics 01-09 and two easy
topic 11 tasks, one distance matrix and one topology comparison. It excludes topic 10,
Population Genetics.
Section headings use `Topic NN. Title`, such as `Topic 04. Mendelian Genetics`.

The task list uses BPQ's multiple-choice variants for selected free-response website
tasks and caps printed choice banks at A-E. It omits configurations that emit free
responses or diagrams the exam converter cannot print in the needed layout.
Use the medium presets where BPQ offers difficulty levels. The introductory Gene
Trees items are the exception. Omit rigorous and bonus difficulty presets.
The separate Fun Points page is optional extra credit and is scored outside the exam.
It draws Disney matching from BPQ's matching bank and a riddle, a 3D mental-rotation
question, and a procedural puzzle from BPQ's `problems/bonus-problems/` folder. Procedural
puzzles favor pigeonhole-style insights alongside river crossings and nugget orders;
they ask for short answers, rather than proofs. The mental-rotation
figure uses original grayscale cube chains with one rotated match among four choices.
The riddle appears in a grayscale monorail's speech bubble, filled from the YAML bank.
The historical scoring instructions cap this page at one point.
The DOCX, PDF, and instructor key include the page. The YAML contains the genetics
questions; run the final builder to add a fresh Fun Points page to a regenerated DOCX.

## Build a fresh draft

Run from the repository root, outside the macOS sandbox for LibreOffice export.

```bash
bash builders/build_genetics_final.sh
```

Each build invokes the Biology Problems generators and replaces the draft YAML, media,
DOCX, PDF, and instructor key under `generated/`. The task list fixes the question families
and topic order. The generators draw the actual questions and choices on each run.

All generated DOCX exams embed complete Regular, Bold, Italic and Bold Italic faces for
Atkinson Hyperlegible Next and Mono, plus Noto Sans for Greek notation. The builder also
creates `generated/genetics_final_draft_editable.docx` for sharing with another instructor.
It includes a short Mac font-installation note to remove before printing. The student
booklet and PDF have no instructor note. The sharing copy contains the same question draw
and Fun Points page as the booklet.

## Review the draft

The draft contains extra questions for editorial review. Use the printed question numbers
and ranges to identify cuts. A single MC or MA item takes one ZipGrade row. Each prompt in a
matching block takes one row. The final booklet and instructor key must agree on 100
numbered rows. See [EXAM_STYLE.md](EXAM_STYLE.md) for scoring and layout.
Adjacent tasks marked as alternate draws in the CSV are candidates for the same skill.

Keep a copy of the generated YAML, its media directory, and the key when making edits to a
specific draw. To omit question families from future draws, edit the task list before
rerunning the builder.
