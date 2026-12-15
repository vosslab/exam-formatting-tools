# Changelog

## 2027-01-04

### Fixes and Maintenance

- Use BPQ's shared `--short-exam` flag for the three-gene tetrad chain on the Genetics Final.
- Inherit standard matching line spacing for the numbered Disney clues on the Fun Points page.
- Use ten Disney matching pairs and award the point for at least eight correct matches.
- Use the exam's boxed question numbers for all four Fun Points headings.
- Support hand-authored FIB questions in a separate Short Answer section numbered from 1, with a shared
  `Answer Blank` paragraph style.
- Clarify how YAML keys and values map to lettered choices and numbered prompts.
- Use YMATCH's shared key-to-choice default for exam questions and the Disney Fun Points item.
- Remove duplicate checks, redundant renderer fixtures, and test assertions that ran at import time.

## 2026-12-15

### Behavior or Interface Changes

- Reduce the Genetics Final task CSV to subject, topic, script, flags, and input.
  Detect BBQ text and chain JSON from generator output and read shared setups from chains.
- Use BPQ-authored table dimensions and font sizes with the exam's usual drawing scale
  and page fitting. Report the resulting text sizes in the table-font report.
- Remove the `choice_font` task CSV column. Use the configured monospace face
  for generic monospace spans in imported questions.
- Give each Genetics Final build a separate intermediate directory and publish
  the completed documents, answer key, and table-font report to `generated/`.
- Report the published Genetics Final PDF path after the build completes.
- Apply the grouped-table font limit to figures wrapped in presentation tables,
  including the Genetics Final deletion map.
- Set the grouped-table type ceiling to 12 pt for legibility in print.
- Prefer evenly filled rows when automatic choice layouts need the same number of rows.
- Put the Fun Points mental-rotation target and four choices on one row with an arrow.
- Use the printable width for the Fun Points riddle and place the longer answer line
  beneath the speech bubble.
- Label the Fun Points riddle blank `Single word answer`.
- Tighten paragraph spacing, line spacing, and padding in the black Fun Points notice.
- Use the Disney bank's declared matching orientation and generated answer mapping.
- Use the default YMATCH orientation for Disney and base its compact clue style on `Matching Prompt`.
- Keep quiz, exam, and handout YAML, captures, and generated inputs under
  `intermediate_files/`. Publish finished documents and keys to `generated/`.
- Use US Letter by default for Genetics Exam 1 and mark A4 as deprecated.

### Fixes and Maintenance

- Render Disney Fun Points choices and numbered clues with the shared exam matching layout.
- Print the train riddle at about 11 pt and use the answer line in its SVG.
- Set the Fun Points scoring notice to 10.5 pt.
- Remove unused `notes` columns from seven task CSVs and use blank lines as separators.
- Update three gene-mapping handout CSVs to use the renamed BPQ generators.
- Document the simplified task CSV format and current Genetics Final selection.
- Limit automatic setup SVG enlargement to 200% and restore font-aware sizing for
  compact tables and grouped table captures, including plain image blocks. Keep SVG
  proportions when both width and height bounds are supplied.
- Correct the documented paths for build inputs, Quiz 3 reproduction, and temporary captures.
- Automatically pair captured matching diagrams that each fit in half the printable width.
  Reduce their scale together to fit the numbered blanks, including on the Genetics Final.
- Fit half-page captured answer drawings into two columns when their captions fit.
  Scale the drawings together to leave room for answer letters, including epistasis tables.

### Developer Tests and Notes

- Remove overlapping pytest cases for choice rows, image sizing internals, rich-text parsing,
  and ZipGrade line metadata. Keep coverage of rendered choices, aspect ratios, and validator diagnostics.

## 2026-12-10

### Additions and New Features

- Add BPQ's `polyploid-monoploid_v_haploid.py` beside `polyploid-gametes.py` in the
  Genetics Final's polyploidy group.

- Use BPQ's complete three-point fruit fly testcross worksheet in the Genetics Final.

- Add BPW's English Palindrome Identification question and the middle-gene inference
  to the Genetics Final.

### Fixes and Maintenance

- Update the Genetics Final task list to use the renamed basic chromosome
  alterations matching bank.

- Use one five-prompt pedigree matching block on the Genetics Final.

- Draw four terms directly from BPQ's meiosis matching bank in the Genetics Final.

## 2026-12-09

### Documentation

- Mark the multipart plan totals as the initial rollout and document two-column matching
  drawing behavior in the exam YAML reference.

- Add an implementation plan for shared-setup BPQ groups in print and Blackboard Ultra.
  [bpq_multipart_assessments.md](active_plans/active/bpq_multipart_assessments.md)

### Fixes and Maintenance

- Exclude SVG illustration labels when measuring printed data-table text.

- Include a five-choice balanced reciprocal-translocation meiosis question on the
  Genetics Final.

- Replace the two Genetics Final chromosome alteration MCs with one four-prompt
  BPQ matching question.

- Add a rigorous nine-gene deletion mapping question to the Genetics Final alongside
  the six-gene question.

- Prune redundant chain validation cases and parse DOCX font test fixtures with lxml.

- Use the BPQ-authored monospace Chargaff choices in Genetics Quiz 1.

- Group the Genetics Final's binomial probability questions under their own heading after
  Chi Square Analysis.

- Apply the Greek font fallback only to Greek glyphs in formatted DOCX text.

- Include both lab-partner chi-square questions with compact critical-value tables on the
  Genetics Final.

- Draw one combined autosomal-dominant and X-linked recessive probability question on the
  Genetics Final, using the generator with varied scenarios.

- Use the color HLA genotyping question with markers A, B, and C on the Genetics Final.

- Use Quiz 4's two-across ordered tetrad table on the Genetics Final.

- Use the linked two-gene tetrad chain in the Genetics Final.

- Keep small Fun Points illustrations at their authored size.

- Put the handout answer blank below an image-only prompt, including the Fun Points riddle.

- Draw one Genetics Final hypothesis question using BPQ's random null-or-alternative mode.

- Print the five numbered Genetics Final pedigree matches in two columns, scaling their
  drawings together to fit beside the answer blanks.

- Draw each Genetics Final restriction digest, litter inference, dice chi-square calculation,
  progeny probability, deletion map, and reciprocal translocation in one version.

- Size the Genetics Final's marked data tables to at least 10 pt where they fit within the
  printable width. Keep the existing scale for unmarked illustrations.

- Use three choices for the distance-matrix tree and a complete two-by-two grid for the
  four topology choices.

- Share one progeny table across each Genetics Final testcross group and add a three-gene
  unordered tetrad distance question to Topic 08.

- Use a consistent grid for numbered matching responses. Stack automatic choice banks when a
  standalone choice would precede another row, and use two columns for the unique-gametes choices.

- Draw one mosaic-plant probability question for the Genetics Final.

- Report printed table font sizes and flag text below 9 pt. Size paired setup tables to body text,
  raise the default drawing scale to 0.75, and give unequal-crossover drawings a full row each.

- Use `genetics_final` for generated exam filenames.

- Use four pairs for the six five-item Genetics Final terminology banks so their prompts fill two rows.

- Draw one medium paternity gel and one medium forensic gel for the Genetics Final.

- Keep automatic text banks in one column when a lone pair would put one letter off the left edge.

- Use PNG quietly for filtered SVG masks that would distort in LibreOffice.

- Name the Genetics Final instructor copy with the `_sharable` suffix.

- Use two columns for the metabolic epistasis choices. Group both pedigree
  identification questions in Topic 06 with distinct autosomal and sex-linked draws.

- Limit automatic enlargement of wide setup graphics to 200% of their normal print width.
  Large deletion maps still fill the printable width.

- Pair numbered matching diagrams when their printed widths and answer blanks fit.
  Use US Letter for future exam previews.

- Pack consecutive answer choices into the fewest fitting rows on Letter and A4.
  Use printed text, image, and caption widths while retaining explicit grids and image scale.

- Update the Genetics Final and Quiz 5 task lists to use the renamed BPQ cytogenetics scripts.

### Additions and New Features

- Draw a six-gene worksheet with `multigene_cross_counts_chain.py -g 6` for the three shared
  Mendelian count questions on the Genetics Final.

- Give each parent a separate gamete-count question on the shared six-gene Genetics Final worksheet.

- Read native BPQ chains from task CSV rows with `generator_format=chain`. Format the shared
  setup once and preserve ordered MC, MA, and reusable matching keys. Use five new chain
  generators in the Genetics Final for 24 logical parts and 39 response rows worth 30 points.
  Report the task and field when a chain setup, stem, choice, or matching prompt renders blank.
  [USAGE.md](USAGE.md#shared-setup-bpq-chains)

- Include the Quiz 1 DNA-RNA statement bank and share one cross across the three
  Mendelian count questions on the Genetics Final.

- Add a shared dihybrid chi-square test alongside the lab-partner analysis question.
  Use one unordered tetrad table for classification and map distance for all three
  gene pairs, with reusable matching letters.

- Add three chromosome-count questions to the Genetics Final draft and use
  notation-to-description for the disorder question.

- Draw the Genetics Quiz 5 ploidy, nondisjunction, and gamete-fusion questions from
  their standalone BPQ generators.

- Rebuild the riddle locomotive in a single low front three-quarter perspective, with a
  projecting two-sided cowcatcher and iron bars that follow its forward slope.

- Replace the riddle monorail with a low frontal bottle-green steam locomotive: amber-eyed
  boiler door, tall flared chimney, visible driving gear, red buffers and open iron cowcatcher.
  Preserve the editable riddle bubble and update its generated accessible description.

- Refresh the riddle artwork with MONO approaching head-on in weathered blue steel; retain the selected riddle and key.

- Use twelve Disney matches with short lettered movie choices, numbered plot clues, and a nine-of-twelve key.

- Format mental rotation with a separate reference and lettered Choices 4 images.

- Print BPQ riddles as a sinister monorail speaking the selected YAML riddle in an
  editable SVG bubble. Give each bonus image its own question-code filename.
- Draw the fourth Fun Points item from BPQ's generated procedural puzzles, favoring
  pigeonhole problems alongside nugget orders and river crossings. Print an open-answer
  blank and keep the generated key independent of the puzzle's units.
- Render inline emphasis in Fun Points stems and reuse the parser's NUM/FIB answer
  blank so procedural questions and riddles each print a single response space.
- Embed full static Atkinson Hyperlegible Next and Mono faces in generated DOCX exams,
  including bold and italic faces, with Noto Sans for Greek notation. Bundle upstream
  fonts and licenses; retain complete fonts for editing and subsequent Word saves.
- Build a Genetics Final editable sharing copy with a removable Mac font-installation
  note explaining Atkinson's distinctive characters. Keep the student booklet separate.
- Consolidate past exams in tracked `past-exams/` with 45 searchable companions and
  course indexes. Include BIOL 301, undated biochemistry drafts, Blackboard inventories
  and a scanned instructor key alongside genetics and biochemistry exams.
- Apply `YEAR_semester_coursename_testname_part` names to Markdown and `ARTIFACTS/`
  sources. Keep corrected versions under plain names, remove superseded copies and
  import receipts, and retain distinct forms and parts. Mark unestablished dates as
  `undated` or `unknown`; update links and source-file line-limit overrides.
- Rename the reusable Fun Points page builder to `builders/add_exam_fun_points_page.py`
  and update the Genetics Final caller for use across exams and classes.
- Draw the Genetics Final's nonmatching Fun Points items from BPQ's bonus generators.
  Replace the triangle grid with original SVG cube-chain mental rotation and retain
  the riddle, sock puzzle, historical disclaimer, and separate one-point maximum.
- Append a regenerated Fun Points page and its answer key to the Genetics Final draft.
  Include Disney matching, a riddle, a triangle puzzle, and a sock puzzle, with the
  historical one-point maximum.
- Add a regenerable Genetics Final editorial draft from Biology Problems task generators.
  Use medium presets for topics 01-09 where available and include two easy Gene Trees
  questions. Generate extra ZipGrade-compatible rows for editorial selection and build
  the question booklet and instructor key from the same fresh draw.

### Fixes and Maintenance

- Refresh the README, workflow and format references, architecture, release summaries,
  assessment notes and current output screenshots. Document font embedding, image sizing,
  matching orientation, the revised Fun Points page, and direct `generated/` output.
- Verify the README quick start through PDF export and pass 366 documentation checks.

- Make the Fun Points disclaimer a padded black block with white 11-point text,
  using an editable named paragraph style in current and future DOCX exams.

- Remove the redundant procedural answer instruction and retain one answer blank.
- Use two-column Choices 2 rows for chromosome diagrams, scaling each question
  consistently across its setup and choices when needed to fit the columns.

- Expand setup graphics wider than 23:9 to the printable page width. Retain the
  existing scale for diagram choices and multiple setup diagrams, and refresh the final.
- Refresh Genetics Final Questions 108-111 with BPQ's compact three-column,
  two-row dice tables, retaining their existing data, stems and answer keys.
- Center setup images and tables wider than 3 inches in DOCX generation, including
  captured and native tables, and center the full-width Fun Points artwork.
- Give every Genetics Final pedigree task a two-column choice layout, including
  inheritance-pattern answers and the matching answer bank; refresh the current copies.
- Complete repeat Genetics Final builds by removing the previous generated DOCX
  immediately before recreating it. Refresh the plant-question setup and full tables.
- Prefix numbered task section headings with `Topic`, such as
  `Topic 04. Mendelian Genetics`, in newly generated exams and the current final draft.
- Clarify Atkinson's limited Greek coverage: the bundled Next and Mono fonts include
  delta, omega, mu and pi, while alpha, beta and chi need a fallback. Keep the current
  Noto Sans setting while the alternative Greek font remains undecided.
- Use `final` for identified cumulative biochemistry and genetics finals in both the
  Markdown collection and `ARTIFACTS/`; update indexes and source references. Retain
  numbered Exam 2 sources and BIOL 301's noncumulative `exam3`, and document course
  sequences while leaving the single-midterm naming choice open.
- Build the Genetics Final YAML, DOCX, sharing copy, key, PDF and media directly in
  `generated/`, removing the temporary staging directory and final move operations.
- Mark the reusable Fun Points page builder executable to match its command-line shebang.
- Preserve prose that begins with a bold phrase when compacting the printed exam.
- Let headless LibreOffice use Homebrew's font configuration to resolve the installed
  assessment fonts during PDF export, and use a named Greek-symbol fallback to keep
  statistical notation visible.

### Developer Tests and Notes

- Rotate older changelog entries to [CHANGELOG-2026-12a.md](CHANGELOG-2026-12a.md).

## 2026-12-08

### Behavior or Interface Changes

- Draw chromosome staining bands and standard-width centromeres in the reference and all four
  choices for Genetics Quiz 5 Q1. Use 22 staining segments in a submetacentric shape and two
  Choices 2 rows. Define Giemsa staining before the reference chromosome and show four grayscale
  staining intensities.
- Apply the existing question `layout` override to image choice rows in DOCX output.
- Use all five colored chromosome-shape labels in a matching block on Genetics Quiz 5.
  The quiz has 14 numbered answers worth 11.5 points.
- Build Genetics Quiz 5 in quiz mode and reserve ZipGrade validation for exams.

### Fixes and Maintenance

- Restore Genetics Quiz 4 builds after BPQ removed its karyotype sampler. Draw the same types
  of trisomy examples directly and preserve the quiz questions and scoring.
