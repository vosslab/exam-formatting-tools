# Human guidance

<!-- VENDORED HEADER: START -->
Record the durable guidance Neil Voss states, or approves for preservation here, in his own words:
first person or close paraphrase, one to three lines per bullet. Material he supplies as a source
may inform [DESIGN_DECISIONS.md](DESIGN_DECISIONS.md) once it is settled, and an entry of uncertain
origin belongs there too. Rules: [REPO_STYLE.md](REPO_STYLE.md).
[PROPAGATED HEADER - ENTRIES BELOW ARE YOURS]
<!-- VENDORED HEADER: END -->

- Exam 1 covers Quiz 1, Quiz 2, and the genetics Tasks 1 website CSV. Avoid repeating
  overlapping question variants; use full pedigrees in place of autosomal-only pedigrees.
- Prefer MATCH over WOMC versions of the same content.
- Only exams use ZipGrade. Exam answer banks have at most five choices, A through E.
- Give root-level build scripts descriptive names and organize them by their purpose.
- Prefer flat shell scripts for assessment generation. Put reusable complexity in common tools.
- I handle Git and staging myself. Keep agent work focused on the requested files and checks.
- Disney bonus matching usually has 10-12 items. Use short lettered choices and longer numbered prompts for matching.
- Make the Fun Points disclaimer prominent; my established treatment is white text on black.
- The four Fun Points categories are Disney, riddle, spatial reasoning and procedural.
  I especially like Putnam-style pigeonhole puzzles, with short answers rather than proofs.
- `ARTIFACTS/` is my collection of past exams, not a historical record. Keep the updated
  corrected copy and distinct forms or parts. I do not need checksum ledgers, rename maps
  or fidelity tracking. Use the naming convention in [assessment_styles/README.md](../assessment_styles/README.md).
- Biochemistry has exam1, exam2 and final, or one midterm and final. Its final is cumulative.
  BIOL 301 always has exam1, exam2 and exam3; exam3 covers only the last third of the course.
- Use `final` for a semester-cumulative exam and `exam3` for a noncumulative third exam.
  I am still undecided between `exam1` and `midterm` for the single midsemester exam.
- My quizzes have a style and my exams have a style. Document those general conventions
  separately from the subject or individual assessment.
- There are no calculators on quizzes or exams. Show the arithmetic and evaluated results
  in calculation choices, as in my historical assessment artifacts.
- Use en dashes for negative signs and subtraction in assessment calculations; hyphens are too small.
- Always pair alpha with its name, level of significance, and write null hypothesis
  (H0) rather than a standalone H0. Follow `chi-square_terms.yml` for statistical term colors.
- Apply KISS aggressively. Add mechanisms and configuration only for demonstrated needs;
  prefer sensible fixed behavior for internal decisions.
- Keep question tables simple and readable; relax formatting requirements that complicate
  the output or cause clipping.
- Ground acceptance checks in actual requirements and known failures. Byte or pixel equality
  and arbitrary performance thresholds should not constrain useful improvements.
  Use version gates only for demonstrated compatibility needs.
- Treat permanent tests as liabilities as well as assets. Protect important, stable behavior;
  use ignored `tests/_temp/` checks for one-time proof and remove them when finished.

- For all assignments, exams, and quizzes in all classes, each matching prompt counts as
  1/2 point (four matches = two points); each MC/MA question counts as one point.
- For exams, track the number of ZipGrade answer rows separately from
  points. My ZipGrade form has only 100 question bubble rows.
- I prefer to keep point values out of headings for assignments, exams, and quizzes.
- Start numbered section headings with `Chapter` or `Topic`, for example
  `Topic 04. Mendelian Genetics`.
- Human Guidance is for durable, reusable preferences, not one-off task instructions.

- I use LibreOffice Writer to open generated DOCX files; DOCX is an intermediate because its
  Python tooling is better. Additional ODT artifacts are unnecessary unless an actual problem
  requires ODT modification.
- Reusable document formatting should live in named styles so I can change choice layouts manually.
  A 0.10-inch inset for choices is enough; use the genetics midterm for varied layout review.
- Use two-column `Choices 2` rows for pedigree and chromosome answer choices.
- Center tables and images wider than 3 inches in question setups.
- For setup graphics wider than 23:9, use the smaller of the printable width and twice the normal print width;
  preserve shared scale when diagrams in the setup or choices must be compared.
- I handle page boundaries in post-edits. Preserve the question content and formatting in the
  build and let the document flow. I print duplex because ink is cheaper than paper.

- Keep reusable guides generic: document stable conversion and editing workflows rather than a
  current quiz. Put assessment-specific recipes in their notes and dated results in the changelog.

- Curate matching wording only in the original BPQ YAML. Keep split membership and metadata
  overrides in local JSON mappings; regenerate the local split YAML rather than editing it.
  Check upstream updates before reuse. Follow [SPLITTING_MATCHING_BANKS.md](SPLITTING_MATCHING_BANKS.md).

- Keep assessment files directly under `generated/`, using distinctive assessment filenames.
  Shared folders such as `generated/matching_sets/` are fine; avoid a folder per assessment
  or handout. Keep shell builders flat and let Python handle processing logic.
- Write generated assessment files directly to `generated/`; keep build output paths there
  throughout generation, rather than staging exams in `_temp/` and moving them afterward.
- Rebuild generated outputs in place. Replace the previous generated files directly.
