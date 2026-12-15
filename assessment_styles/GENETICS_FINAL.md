# Genetics final selection

The [Genetics Final task list](../task_files/genetics_final.csv) draws from the Biology
Problems Website genetics task files and Biology Problems supplements. The draft covers
Topics 01 through 09 and includes a topology comparison in Topic 11.
The broader candidate list retains its editorial notes, source references, and choice layouts.
[genetics_final-full.csv](../task_files/genetics_final-full.csv)
Section headings use `Topic NN. Title`, such as `Topic 04. Mendelian Genetics`.

The task list uses BPQ's multiple-choice variants for selected free-response website
tasks and caps printed choice banks at A-E. Use the medium presets where BPQ offers
difficulty levels and keep the introductory Gene Trees comparison.
The separate Fun Points page offers optional extra credit outside the exam row count.
It draws Disney matching from BPQ's matching bank and a riddle, a 3D mental-rotation
question, and a procedural puzzle from BPQ's `problems/bonus-problems/` folder. Procedural
puzzles favor pigeonhole-style insights alongside river crossings and nugget orders;
they ask for short answers, rather than proofs. The mental-rotation
figure uses original grayscale cube chains with one rotated match among four choices.
The riddle appears in a white speech bubble, filled from the YAML bank. Its sinister
bottle-green steam locomotive has a round amber-eyed boiler door, tall flared stack,
exposed driving gear, red buffer beam, and ribbed wedge cowcatcher, seen low from the front.
The historical scoring instructions cap this page at one point. Their exact wording appears
in the editable `Fun Points Notice` paragraph style: white 11-point text on a padded black block.

- Disney has 12 matches. Short movie titles form the lettered A-L bank in `Choices 2`;
  longer plot clues have numbered blanks. Nine correct matches earn the Disney point,
  preserving the earlier 75-percent threshold. This bank is outside the ZipGrade A-E limit.
- The riddle uses the printable width, with a one-word answer line under the speech bubble.
- Mental rotation places the labeled target, an arrow, and the four lettered choices
  on one row using a style based on `Choices 5`. Students circle a choice letter.
  All five tightly cropped objects use the same cube scale.
- The procedural item has one answer prompt and blank. Its YAML/NUM key remains separate
  from the printed question.
The DOCX, PDF, and instructor key include the page. The YAML contains the genetics
questions; run the final builder to add a fresh Fun Points page to a regenerated DOCX.

## Build a fresh draft

Run from the repository root, outside the macOS sandbox for LibreOffice export.

```bash
bash builders/build_genetics_final.sh
```

Each build keeps its YAML and media in a separate directory under `intermediate_files/`,
then publishes the completed DOCX files, PDF, instructor key, and table-font report to
`generated/`. The task list fixes the question families and topic order. The generators
draw the actual questions and choices on each run.

In Topic 08, the three-point cross and the three-gene unordered tetrads each use BPQ's
`--short-exam` sequence with one shared table per group. The tetrad questions use the same
type of spore and count data as Genetics Quiz 4.

All generated DOCX exams embed complete Regular, Bold, Italic and Bold Italic faces for
Atkinson Hyperlegible Next and Mono, plus Noto Sans for Greek notation. The builder also
creates `generated/genetics_final_sharable.docx` for sharing with another instructor.
It includes a short Mac font-installation note to remove before printing. The student
booklet and PDF have no instructor note. Both DOCX files are editable and contain the embedded fonts; `_sharable` identifies the
sharing copy with installation instructions. The sharing copy contains the same question draw
and Fun Points page as the booklet.

## Review the draft

The draft contains extra questions for editorial review. Use the printed question numbers
and ranges to identify cuts. A single MC or MA item takes one ZipGrade row. Each prompt in a
matching block takes one row. The final booklet and instructor key must agree on 100
numbered rows. See [EXAM_STYLE.md](EXAM_STYLE.md) for scoring and layout.

Keep the YAML and media together in the run directory printed by the builder. Save a copy
of the corresponding instructor key when editing that draw. To omit question families
from future draws, edit the task list before rerunning the builder.

## Cytogenetics candidates

Topic 09 draws once from each cytogenetic notation generator. The draft includes reading
band labels and ordering bands, interpreting whole-chromosome changes, translating
disorder notation into a description, and identifying structural rearrangements.
Three additional count-based items compare single-chromosome changes with whole-set
changes, infer the stage of nondisjunction, and predict the zygote after gamete fusion.

## Visual layout rules

Setup images and tables wider than 3 inches are centered. A single setup graphic wider
than a 23:9 aspect ratio expands to twice its normal print width or the printable page width,
whichever is smaller, unless its block specifies
`width_inches`. Diagram choices or multiple setup diagrams retain their comparison scale.
For example, deletion-map setups can fill the width, while chromosome comparisons keep
consistent proportions.

The pedigree diagrams print two per row when each starts at no more than half the printable
width. The renderer reduces all four drawings by the same factor as needed to fit their
answer blanks. The instructor handles page boundaries and final pagination after generation.
