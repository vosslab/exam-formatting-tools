# Changelog

## 2026-12-09

### Documentation

- Add an implementation plan for shared-setup BPQ groups in print and Blackboard Ultra.
  [bpq_multipart_assessments.md](active_plans/active/bpq_multipart_assessments.md)

### Fixes and Maintenance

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

- Include the Quiz 1 DNA–RNA statement bank and share one cross across the three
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

## 2026-12-07

### Additions and New Features

- Build Genetics Quiz 5 from Biology Problems generators. Draw seven fresh karyotype and
  aneuploidy review questions, two deletion mutant maps, and one unequal crossing-over problem.
  Produce ten ZipGrade answer rows, a separate instructor key, editable DOCX, and print PDF.

### Fixes and Maintenance

- Fall back to browser PNGs when LibreOffice would distort filtered SVG masks. Crop blank margins
  from grouped table captures and print a single letter beside each captioned crossover choice.

## 2026-12-01

### Additions and New Features

- Generate two versions each of the Genetics Lecture 12 four-gene and six-gene
  deletion mutant problems from BPQ FIB questions. Align the deletion map and
  complementation table in each image, and match versions across a duplex US Letter
  sheet with a center cut guide and separate instructor key.
- Add `builders/build_lecture_12_deletion_mutant_handout.py` to regenerate the
  duplex handout and instructor key from standard assessment YAML and BPQ images.
- Use the shared YAML-to-DOCX converter and repository styles for the Lecture 12
  handout. Add its cut-apart layout as an opt-in for handouts with two questions per
  sheet side.

### Behavior or Interface Changes

- Convert Genetics Quiz 4's first question to three tetrad-class matches. Renumber the
  quiz and instructor key to 22 answer rows worth 20.5 points.
- Use BPQ's five styled answer choices for the two-gene linkage question in Genetics Quiz 4.
- Show the total tetrad count at the bottom of both unordered tetrad tables in Genetics Quiz 4.
- Match all six three-gene tetrad sets to their classes for one named gene pair. Genetics
  Quiz 4 now has 27 answer rows worth 22.5 points.

### Fixes and Maintenance

- Give Quiz 4's configured Biology Problems and QTI Package Maker checkouts priority over
  site-packages so the generator can load QPM's color-wheel YAML.
- Carry BPQ's colored ascus art, allele styling, and chromosome-shape labels into Quiz 4.
  Keep the same locus colors in worksheet cells, gene references, and map choices.
  Use the Playwright renderer for the ascus panels and capture the ordered asci as PNG
  so their gradients survive LibreOffice export.
- Restore BPQ's ordered-asci title, all six patterns, formula, prompt, and four worked
  choices in Quiz 4. Remove the background block and let the DOCX flow for manual pagination.
- Show the unordered-tetrad distance formula with the three-gene mapping table.
- Match the size of the two- and three-gene ascus drawings using a per-image width
  in the generated YAML.
- Use BPQ's two-across layout for Q5's octad table. All six patterns and counts
  fit in three data rows with one header and one total row.
- Let Quiz 4 rebuild in the same output directory, replacing the generated YAML,
  media, key, DOCX, and PDF in place.
- Synchronized shared style guides, tests, and repository support files from the starter template.

### Developer Tests and Notes

- Prune redundant and implementation-specific tests. Retain coverage for scoring,
  format conversion, generated-file replacement, and printed image sizing.
- Disable the unused pytest-asyncio plugin for this repository so pytest starts without
  its event-loop configuration warning.

## 2026-11-30

### Additions and New Features

- Add a 20-point Genetics Quiz 4 builder that draws shared two- and three-gene tetrad
  datasets, ordered asci, and whole-chromosome karyotypes from BPQ. Use its chromosome shape
  bank and derive calculation choices and the instructor key from each draw.

### Developer Tests and Notes

- Verify 200 fresh Quiz 4 draws against the displayed counts and inspect the three-page PDF.
  Use a local QTI Package Maker source checkout for BPQ's color-wheel data.

## 2026-11-18

### Fixes and Maintenance

- Document local statistical, testcross, and tetrad color assignments in
  [REPO_COLOR_PALETTE.md](REPO_COLOR_PALETTE.md), with source values for reproduction.
- Synchronized shared style guides, tests, and repository support files from the starter template.
## 2026-11-04

### Additions and New Features

- Add `builders/TEMPLATE.sh` as a flat sequence of shared generation, DOCX, and PDF commands,
  with examples for optional matching splits and exam validation. Keep processing logic in Python.
- Add `tools/split_matching_yaml.py` and JSON mappings for all three matching splits.
  Preserve source metadata and replacement rules by default; allow six explicit metadata
  overrides per output. Reject incomplete or overlapping partitions and regenerate split outputs
  on every run. Curate wording only in the original YAML.
- Add `docs/SPLITTING_MATCHING_BANKS.md` with the existing static-bank precedent, grouping and
  copying steps, prompt and description polishing, source maintenance, and generated key and
  print review. Link it from the task-CSV usage workflow.
- Add a BIOL 318/418 Quiz 2 task CSV and flat build script using the requested biostatistics
  banks: five statistical tests, hypothesis-testing terms in disjoint 3- and 4-term banks,
  and one MC from each statement
  bank. Use the generators' default TRUE/FALSE selection, respecting the decision bank's
  disabled FALSE questions. The quiz has 14 numbered answers and uses the shared scoring rule
  for 8 points.

### Behavior or Interface Changes

- Select text-choice column styles by measuring complete formatted answers in the installed
  regular, bold, italic, condensed, and monospace faces, including letter labels and spaces.
  Check each answer against its actual tab slot and paper margin with a half-em gap.
- Replace configurable character budgets with actual page geometry. Keep explicit layout
  overrides and the existing tab-based, balanced row arrangements. Declare fontconfig for
  font resolution, including variable-font named instances; use the existing Pillow dependency.
- Make choice spacing inherited from named styles, with a 0.10-inch choice-label inset
  and shifted column tabs. Question styles supply separation between question blocks.
- Use named styles for choice labels, first-page boilerplate, score tabs, native-table text,
  and FIB_PLUS writing spacing. Preserve scientific markup and content-dependent pagination.
- Explicitly zero image edge distances for every statement, choice, and matching insertion,
  including SVG and unsized raster pictures. Keep DOCX-based LibreOffice PDF export.

### Fixes and Maintenance

- Standardize assessment builders on flat `generated/ASSESSMENT.*` files, including older genetics quizzes
  and the biochemistry study guide. Keep PDFs beside their DOCX and YAML instead of the repo root.
  Generate split matching banks under `generated/matching_sets/`, update task inputs and shared
  scenario paths, and document the single cleanup location.
- Keep generated split YAML ignored under `generated/matching_sets/` through the `/generated/`
  ignore rule; track JSON mappings in `task_files/matching_sets/`. Link documentation to mappings.
- Correct split-bank ownership: original BPQ YAML and local JSON mappings are editable sources;
  split YAML is replaceable output. Regenerate splits before Quiz 2 and Genetics Exam 1 builds,
  and remove guidance to curate split files. Remove the write/preview mode flag, alternate output
  directory, and source-collision check; the tool always regenerates its fixed local outputs.
- Make matching-bank ownership explicit in the splitting guide and human guidance: generated
  assessment splits stay local, full reusable banks stay in BPQ. Add a provenance-header
  example and commands to review both committed and uncommitted upstream changes before reuse.
- Replace the six assessment-specific BPQ split banks with local JSON mappings under
  `task_files/matching_sets/` and generated YAML under `generated/matching_sets/`;
  update Quiz 2 and Genetics Exam 1 task inputs to use `{exam_root}`.
  Record BPQ source paths and comparison revisions and document upstream review before reuse.
- Clarify the quiz convention for MC statement banks: one task row with default TRUE/FALSE
  selection; force a target or create paired rows only when explicitly requested.
- Keep reusable guides independent of the current quiz: lead with generic YAML conversion,
  task-CSV, and handout workflows; route changing assessment recipes to their existing notes
  and dated validation results to the changelog.
- Refresh the full documentation set: README, architecture/file map, installation/usage,
  related projects, release summaries, roadmap, troubleshooting, development, FAQ, and formats.
  Correct stale PNG-only descriptions, handout exclusions, output overwrite claims, and the
  direct LibreOffice DOCX-to-PDF workflow. Preserve the dedicated choice-formatting reference.
- Refresh the README screenshot with the current measured-layout midterm in WebP; retain the
  older gel artwork as a labeled reference and remove superseded PNG screenshots.
- Add the canonical human-guidance pointer to AGENTS.md. Verify the centrally maintained
  author/style documents exactly match the starter template without editing them.
- Add `docs/CHOICE_FORMATTING.md` as the dedicated reference for formatted-answer measurement,
  per-column slot calculations, fallback arrangements, style editing, and rendering limits;
  link it from usage and architecture documentation.
- Ignore HTML comments while examining inline capture layout; the genetics midterm's
  generated artwork exposed a comment node without a style attribute.
- Correct the image-choice calibration helper's ordered statement schema and label origin.
- Document named-style ownership and the LibreOffice workflow in shared guidance.

### Developer Tests and Notes

- Complete six independent audit passes focused on KISS and permanent-test value. Remove the
  redundant duplicate-term case, internal deep-copy assertions, and source-collision test, along
  with the unused deep-copy logic. Keep functional split coverage; add no permanent tests.
  Fix stale output and ownership wording and resolve old merge markers in Genetics Exam 1 notes.
- Verify all builder shell syntax, updated task-path resolution, and generated-file ignores
  after consolidating output paths. Focused checks after audit cleanup: 344 pass. Flatten existing quizzes and
  handouts without redrawing questions or exporting PDFs; verify all moved YAML image references.
- Check JSON splitting with eight focused tests covering metadata defaults and overrides,
  inherited replacement rules, partition errors, and regenerated outputs.
  Recreate all six banks into temporary directories and validate them with zero errors; retain
  the source's existing whitespace-token warning. Script, documentation, lint, dependency, and
  import-boundary checks pass.
- Validate all six relocated matching banks with zero errors; retain the existing `gene `
  token whitespace warning. Generate every relocated bank through its updated assessment task
  and verify prompt counts. Task-import and Markdown-link checks: 99 pass.
- Build Biostats Quiz 2 with zero skipped tasks; inspect both PDF pages and verify the
  separate answer key. Focused task-import and executable-script checks: 232 pass.
- Verify the generic README YAML-to-DOCX-to-PDF quick start without sibling question banks;
  inspect the sample exported by LibreOffice. Documentation checks pass: 305 Markdown-link,
  README-opening, and ASCII checks, plus a clean whitespace diff.
- Rebuild the identical 100-question midterm with measured layout and inspect its 19-page
  overview and representative pages. Previously broken HLA-genotype and offspring-calculation
  five-column rows now use intact 3+2 layouts; short answers still use dense rows.
- A one-time PDF-coordinate check finds zero split-label rows among 15 matched measured
  multi-choice rows, versus two among 24 matched baseline rows. Text extraction leaves some
  rows unmatched, so this diagnostic supplements visual review rather than proving all rows.
- Generate one 100-question genetics midterm with zero skipped tasks for layout review.
  Inspect its 19-page PDF overview and representative full-size pages; LibreOffice also exports
  a Choices 3-to-2 edit and temporary ODT round trip. All 66 ODT pictures have zero side margins.
- Full pytest: 2088 pass; two unrelated checks fail because the Podman socket is unavailable
  and the unchanged Graphify helper assigns an unused variable. Focused style checks pass.
- LibreOffice headless export and saved XML were checked; interactive Writer UI editing was
  not automated. Remove the temporary ODT after inspecting its export.

## 2026-11-03

### Additions and New Features

- Add a Genetics Quiz 3 composition recipe with twenty questions sharing one generated
  chi-square setup and one generated three-point testcross. Preserve the historical multipart
  progression and current generator artwork, with no interference questions.
- Save scientific setup snapshots, final YAML, and explained answer keys for reproducible
  classroom versions; add a flat DOCX/PDF build recipe and next-year generation instructions.

### Fixes and Maintenance

- Use en dashes for subtraction and negative values in Quiz 3 chi-square calculation choices.
- Replace the oversized squared-without-division chi-square distractor with signed deviation
  divided by observed, keeping the five row-to-total calculation paths consistent.
- Remove absolute values from non-squared chi-square distractors, vary subtraction order,
  and propagate signed row values consistently into their totals.
- Derive Quiz 3 chi-square row choices and total choices from the same five calculation
  paths, preserving displayed row values and A-E order across the calculation sequence.
- Use raised numerators and lowered denominators for Quiz 3 recombination calculations;
  remove the gene-order orientation hint and include reversed order choices with one correct answer.
- Highlight recessive alleles in Quiz 3 answer genotypes using the backgrounds from
  each generated clue table; preserve inline background colors through YAML and DOCX.
- Pair statistical symbols with their names in Quiz 3 and use the semantic colors from
  `chi-square_terms.yml`; preserve this terminology policy in shared guidance.
- Give multipart quizzes unnumbered section setups with question-range headings, add a
  separate progeny-probability question, and inherit each generated setup's gene palette.
- Match Quiz 3 clue and answer gene colors using each generated question's palette;
  retain each gene's identity through genotype and reversed gene-order choices.
- Show worked arithmetic in Quiz 3 chi-square total, progeny probability, recombination
  frequency, and double-crossover count choices. Use whole-number mapping distractors
  with mathematically correct calculations; record the no-calculator rule in shared guidance.
- Consolidate the current Quiz 3 into `generated/genetics_quiz3/`, remove superseded setup
  outputs, and document one active output location for future builds.
- Vary Quiz 3 chi-square sample sizes and derive expected counts, table totals, and the
  sample-size distractor from each setup. Remove the forced 8:2:4:2 observation ratio.
- Synchronized shared style guides, tests, and repository support files from the starter template.

### Developer Tests and Notes

- Verify unnumbered shared setups retain actual question numbers and generated palettes
  carry into answers: 120 focused checks pass; inspect the rebuilt 21-question PDF.
- Check chi-square calculations and mapping answers against independent examples with
  different parental phases and middle genes: 100 focused/parser/documentation checks pass.
- Compose 30 fresh setup pairs (600 keyed subquestions), and run the complete fresh-version
  builder through DOCX and PDF export. Inspect today's PDF; leave pagination for instructor
  polish. Use content-sized inline-flex table groups to preserve readable generator artwork.
- Verify variable-total chi-square keys for rejection and non-rejection examples; 102 focused
  checks pass. A 100-draw smoke run covers all eleven sample sizes and both conclusions.
- Verify worked calculation choices and exact whole-number mapping arithmetic: 105 focused
  checks pass. Build new shared setups without snapshot input, inspect the PDF, and replace
  the active quiz in its single canonical output directory.

## 2026-10-30

### Additions and New Features

- Add compact paper rendering, printable NUM/FIB/FIB_PLUS handout support, and an unordered
  tetrad handout builder that progresses from two-gene linkage to three-gene mapping.
- Add a fruit-fly testcross handout recipe that progresses from two-gene cis/trans
  classification through distance calculations to a complete three-gene map.

### Behavior or Interface Changes

- Compact rendering is now the default DOCX behavior; `--no-compact` retains recognized hints
  and regular supporting-prose size.
- Handout YAML now carries `document_type: handout`; its DOCX omits student name and score fields
  and hides a lone section heading, without changing quiz or exam documents.
- Render handout NUM and FIB answer blanks at the end of their prompt paragraph, matching
  FIB_PLUS rather than emitting a separate answer line.
- Preserve imported BBQ question types in YAML and give only FIB_PLUS statement paragraphs
  containing the standard writing blank double line spacing.
- Preserve supported inline text colors on authored `<strong>` elements through YAML and DOCX
  rendering; unrelated style declarations remain discarded.
- Flow consecutive recognized supporting-prose bullets into one compact paragraph while retaining
  inline gene-label markup and colors; question and answer lists are unchanged.
- Capture authored flex groups containing multiple drawing tables as one visual, preserving
  side-by-side panels while standalone tables retain the native-DOCX fallback. This shared
  BBQ/cleaned-HTML behavior recognizes only explicit inline `flex` and `inline-flex` layout.
- Reject class attributes in authored BBQ question content with an inline-style remediation;
  cleaned Blackboard importer classes remain structural export wrappers.

## 2026-10-13

### Additions and New Features

- Expand the searchable biochemistry archive from four to 29 Markdown artifacts,
  organized as 18 dated exam groups plus three undated native sources. Recover
  2011-2013, 2017, both 2018 terms, and the remaining 2026 exams from the supplied
  file listings/checksums. Keep forms, final parts and later revisions distinct within
  each year's two- or three-exam sequence. Preserve original 2019 PDF companions
  alongside the previously converted later revisions, and label their differences.
  Record source mappings in `ARTIFACTS/biochemistry_exam_sources.tsv`; update the index.
- Recover the distinct 2018 genetics midterm from the original course folder and retain its
  PDF/ODT in `ARTIFACTS/`, with `past-exams/2018_fall_genetics_exam1.md`. The October 22,
  2018 PDF contains 89 MC and three SA prompts on ten pages labeled 1-10 of 11.
  Preserve later native bonus content/changed skip instructions separately; update the index,
  archive mappings and audit to ten genetics exams/141 PDF pages.
- Add docs/GENETICS_LECTURE_BPQ_AUDIT.md with evidence from maintained 2025/2026
  lecture PDFs/ODPs. Revise the exam audit so current instruction governs priorities:
  carrier inference, phenotype conditioning, Z-linked lethality and unequal gamete weights.
  Identify selected-offspring BPQ reuse; lower exam-only AR + XLR, combined epistasis/
  incomplete dominance and Robertsonian dosage proposals pending teaching confirmation.
- Add four individual searchable biochemistry exam Markdown artifacts in `past-exams/`:
  the 2019 midterm, final parts A/B, and 2026 exam 1. Preserve extracted wording,
  numbering, choices and tables across 38 PDF pages; corroborate eight native sources.
  Link the originals through `past-exams/biochemistry_exams_index.md`.
- Add docs/GENETICS_EXAM_BPQ_AUDIT.md: survey all ten archived genetics exams
  against 130 configured genetics task rows and relevant BPQ source implementations.
  Separate current-course expansion candidates from intentionally retired lecture topics,
  time-limited inbreeding content, and reduced distance-matrix instruction. Preserve the
  earlier inventory-only audit in docs/archive as the starting reference.
- Add ten lossy, image-free searchable exam Markdown companions and an index under
  `past-exams/`. Preserve original numbering, choices, text tables, and source defects;
  flag omitted figures and corroborate the six DOCX/ODT companions. Keep original
  PDFs and native documents unchanged.

### Behavior or Interface Changes

- Retain medium linear fragment tasks at 12 kb and three cuts; the generator now
  permits co-migration in medium mode, allowing eight band sets with five choices.
- Request ten candidates per task with -d 10 -x 10 and randomly select one emitted
  question, instead of always taking question 1. Accept smaller nonempty pools and
  preserve existing rejection/retry handling and shared-scenario inputs. This applies
  to exams and quizzes through the shared task runner.

- Enable --random for both poisson_flies.py exam entries so single-question runs
  no longer always select a homozygous wildtype mother and all-red offspring.

- Enable --random for both forward and inverse epistasis_test_cross.py exam tasks;
  avoid fixed first-ratio prompts in separate single-question generator invocations.

- Use a default 0.16-inch hanging indent for answer choices, with labels at the
  left margin and wrapped lines indented. Align multicolumn tabs with the label
  origin and preserve that spacing when adapting to A4.
- Enable --random on the epistatic gene-interaction exam task so separate generator
  calls no longer always select the initial 9:3:3:1 case. Row and point counts are unchanged.

- Follow the instructor's exam-artifact naming: keep the nine genetics companions and
  their index in tracked `past-exams/` with lower snake_case filenames. Update source
  links to `ARTIFACTS/` and audit links to the moved Markdown files.
- Add --paper-size letter|a4 to the DOCX converter, preserving Letter as its default.
  Set the Genetics Exam 1 builder to A4; its optional letter argument switches back.
  Set explicit page dimensions and adapt header, name/score, answer-choice, and matching
  tabs for A4 while preserving fonts, colors, margins, and drawing scale. Keep loaded
  base styles unchanged so switching sizes is reversible.

### Developer Tests and Notes

- Remove candidate-pool size assertions from permanent tests. Retain only selection
  beyond the first item and singleton-pool support; changing the configured pool size
  does not require editing a test. Treat generation counts and digest answer-set
  enumerations as one-time implementation evidence, not permanent gates.

- Audit scenario selection across all 54 Genetics Exam 1 task rows (30 distinct
  generator entrypoints, including YAML aliases). Confirm agglutination's fixed first
  blood type is addressed by shared batch sampling. All 54 real generator runs pass
  with -d 10 -x 10; 11 focused task-runner tests pass. Digest sampling (160 trials per
  mode), before allowing medium co-migration, finds one linear-fragment answer set
  (1, 2, 4, 5 kb), ten linear-strand
  sets, and two circular sets (2, 4, 6 kb and 3, 4, 5 kb). These are constraint-driven
  diversity limits; batch selection alone does not remove them. The subsequent medium
  co-migration change expands linear-fragment answers to eight sets; 400 generated
  questions cover all eight with valid five-choice banks, and eight digest tests pass.
  Existing exam outputs are
  not regenerated.

- Choice styles, image-choice layouts, and paper geometry: 35 passed. Inspect long
  epistasis choices and five-column numeric choices in rendered A4 and Letter PDFs;
  confirm hanging continuations and label alignment. Samples: /private/tmp/choice_hanging_review.

- Biochemistry recovery: verify all 354 supplied MD5 rows (219 byte-unique files)
  and account for 379 listed paths. Check 29 companions, 244 PDF page locators,
  five native-only sources, source links, ASCII, headings, fences and text retention;
  verify new binary copies against their originals. Six Blackboard bank inventories
  repeat across four course folders and retain no question wording; preserve their
  PDFs without counting them as searchable exams. Record native revisions and
  missing bonus-page/export limitations. Evidence: ignored
  `output_biochemistry_archive_search/`; documentation-only changes require no pytest.
- Compare the 2018 exam with 2017: shared question families but different structure and all
  three SA prompts changed. Identify `old_exam1-midterm.pdf` as a legacy 2017 copy. Verify
  eight ODT copies are byte-identical; inspect PDF pages 1, 9 and 10. New Markdown retains
  289 nonblank non-header source lines, with ten page locators and explicit source limits.
  Search/comparison and byte-copy receipts: ignored `output_2018_midterm_search/`.
- Lecture audit: extract 61 instructional 2025 PDFs (2,417 pages) and inspect 58 paired
  ODPs; inspect 40 maintained 2026 PDFs/39 ODPs, of which 34 PDFs (1,261 pages) are
  instructional after announcement/`xlect` exclusion. Check source locators, notes and
  decisive rendered pages. Keep full text/hash manifests in ignored `output_genetics_audit/`.
  Treat current source coverage separately from classroom delivery or BPQ runtime acceptance.
- Biochemistry conversion checks: four files, 38 page locators, one H1 each, balanced
  fences, ASCII, image-free content, valid source links and full extracted-text retention.
  Source PDF hashes verified. The book validator's filename convention is superseded by
  the instructor's requested lower snake_case artifact names. Evidence lives in ignored
  `output_biochemistry_markdown/`; this documentation-only change does not require pytest.
- Genetics audit verification: 141 PDF pages accounted for; 4,079 non-header extracted
  lines retained; source PDF hashes, local links, ASCII, headings, fences, and absence
  of embedded images checked. Inspect 27 rendered source pages. The book-to-markdown
  validator reports only its book-specific filename convention, intentionally superseded
  by this repository's exam Markdown naming. No generator execution or full pytest run;
  this task changes documentation only. Local evidence: output_genetics_audit/.
- Rotate the changelog after it exceeds 800 lines, preserving the newest two date blocks
  and moving older complete blocks to CHANGELOG-2026-10a.md.

- Paper geometry, typography, style loading, and matching checks: 14 passed. Render
  two-page Letter and A4 samples in LibreOffice; confirm PDF page dimensions and inspect
  title/name/score alignment, subsequent-page headers, and five-choice rows. Samples are
  in /private/tmp/exam_paper_review. The full genetics exam was not regenerated.

## 2026-10-12

### Additions and New Features

- Refine the genetics archive to complete representative exams, grouping alternate forms
  and revised exports by content. Retain six new representatives (2016 and 2017 midterms
  and finals, 2018 final, 2019 midterm), alongside the existing 2019 final and 2025 exams.
  Move 46 imported variants, supporting files, and incomplete exports outside ARTIFACTS
  to output_genetics_archive_review/set_aside; update source mappings. Exclude the
  2018 midterm because its export contains only 10 of the stated 11 pages.

- Archive all 52 byte-unique files from the 79 entries in genetics_exam.md5sum under
  ARTIFACTS for later consideration, including listed supporting materials. Verify source
  and destination MD5 checksums, preserve existing files, disambiguate filename collisions,
  and record every source-to-artifact mapping in ARTIFACTS/genetics_exam_sources.tsv.

- Audit the BBQ image loader's Bandit B310 finding: local-file access is intentional
  for trusted authored exam HTML in this closed pipeline. Document that boundary and
  suppress only this call-site finding; retain the repository security test.

- Restore the existing high-density PNG capture for canvas-only drawings, including RDKit.
  Keep SVG for tables and MathML; select format in the existing renderer without YAML or
  DOCX sizing changes. Recheck source resolution on the PNG capture page so a fixed-size
  canvas is not mistaken for newly recovered detail.
- Compare BP acetate and Henderson-Hasselbalch output against the previous PNG capture
  through DOCX and the existing LibreOffice export script at 600 DPI. RDKit PNG bytes
  are identical to the previous capture, preserving bond appearance and dimensions;
  table and equation output retain vectors. The 256-pixel source canvas remains a source
  detail limitation, explicitly reported rather than claimed as 600-DPI molecular detail.
  Real-generator quiz/exam checks and LibreOffice PDF review passed. Final pytest: 1,739
  passed, with the same unchanged Bandit B310 failure in ef_tools/bbq_media.py. Comparison
  artifacts: output_vector_quality/. Byte equality was an observation, not an acceptance gate.

- Prefer SVG for all HTML capture targets through Chromium PDF output and Poppler.
  Preserve glyph outlines, borders, and embedded raster content. If an SVG export fails,
  capture that element as a 600-DPI PNG and report the reason.
- Embed generated SVG directly in DOCX for LibreOffice, preserving the existing image
  field and sizing rules without PNG companions or additional YAML fields. Keep SVG
  extensions when extracting these images back out of DOCX.
- Verify one-table cropping and the DOCX-to-LibreOffice PDF round trip, then BP
  Henderson-Hasselbalch MathML, RDKit canvas output, mixed table/canvas content, both
  import routes, selective PNG recovery, and the real-generator quiz/exam workflow.
  Bound the print viewport to prevent hidden surrounding content from shrinking narrow captures.
  The final comparison PDF retains vector text/borders and only rasterizes the source canvases.
  One warm table capture measured 19,689-byte SVG in 0.105 s versus 19,222-byte PNG
  in 0.220 s; this is a single local observation, not a benchmark guarantee.
  Full pytest: 1,697 passed, one unchanged Bandit B310 finding in image URL loading;
  the same finding was reproduced from HEAD. The SVG implementation passed its
  focused tests and a direct medium/high Bandit scan.

- Add native Playwright HTML capture using complete question context for tables, MathML,
  and JavaScript canvases. Calculate capture resolution for at least 600 effective DPI
  at the existing DOCX image sizes, preserving physical scale and PNG density metadata.
  Multiline HTML/scripts are supported; only BBQ input retains its one-record-per-line format.
  Temporary Chromium checks verified HTML and BBQ through DOCX, source-order preservation,
  target-only canvas readiness, and missing-resource diagnostics. Captured DOCX images met
  600 effective DPI at their measured placement sizes. These one-time fixtures were removed;
  permanent tests retain content, answer-mapping, and media-density contracts.

- Add `assessment_styles/README.md` to define the folder's broader scope: documentation for
  creating, styling, planning, and making decisions about assessments, plus shared formatting YAML.
- Add the Genetics Exam 1 coverage selection and build recipe for Chapters 1-7, combining
  Quiz 1, Quiz 2, and the website genetics Tasks 1 scope. Prefer MATCH, medium difficulty,
  and full-pattern pedigrees; document overlapping variants in `docs/GENETICS_EXAM1.md`.
- Generate a provisional YAML, key, DOCX, and PDF in `output_genetics_exam1/` with
  ZipGrade A-E validation. Add an exam-specific DOCX formatter to keep each question's
  stem, images, and answer bank on one page when they fit.
- Add subject-independent `docs/EXAM_STYLE.md` and `docs/QUIZ_STYLE.md`. Keep the
  Genetics Exam 1 document focused on selection, coverage, and outstanding source banks.

### Behavior or Interface Changes

- Reduce Genetics Exam 1 genetic-disorders matching from four prompts to three at
  instructor request. The selection now has 54 blocks, 100 ZipGrade rows, and 70 raw
  points; retain all four shared-cross questions. Verify source counts.

- Use four consecutive unique_counts.py tasks for the same saved cross: each parent's
  gametes, offspring genotypes, and offspring phenotypes. The genetics builder creates
  parental scenario JSON once and reuses it on rebuilds. Keep all other selected tasks
  per instructor direction: the draft now has 54 blocks, 101 rows, and 70.5 raw points,
  pending the instructor's final cut. ZipGrade validation continues to enforce 100 rows.
  Verify the four CSV tasks through separate generator subprocesses with the same JSON.

- Set Genetics Exam 1 statement MC banks to five choices, retaining an explicit
  four-choice exception for nucleotide_components.yml. Five-choice generation yields
  no questions for that bank; all four other banks produce five-choice output. Verify
  20 generated items per bank at the selected count. The generator already defaults
  to five, so no generator change is needed. Exam rows and points are unchanged.

- Revise Genetics Exam 1 to 53 blocks and 100 answer rows (69.5 raw points): include
  both complementary-sequence forms and both end-type forms, request five blood-type
  agglutination choices, remove later-course progeny probability, and include two fly
  questions. Reduce unsplit meiosis matching to four prompts to retain both ABO questions
  and all 20 terms in the four five-prompt terminology blocks. Validate source counts;
  leave the instructor-deleted generated output folder absent.

- Use two disjoint five-term halves for each of the two 10-term genetics terminology
  banks. Use five prompts from the original meiosis_terms.yml without splitting it.
  Replace only the three affected matching blocks, regenerate their keys, and retain
  the other 46 questions: 51 blocks / 99 rows. Original homework banks remain intact.

- Opt both exam metabolic epistasis tasks into `--random`, preserving the generator's
  default even batch coverage. Existing generated questions and exam artifacts are unchanged.

- Audit all 73 Chapter 1-6 genetics homework catalog entries against exam coverage.
  Add the inverse epistasis ratio task and a second randomly selected metabolic pathway;
  retain one five-pedigree matching block. Preserve the original 47 questions and add two
  questions for 49 blocks / 86 rows. Withdraw historical-only expansion suggestions and
  document homework as the content boundary in the assessment-specific selection notes.
  Regenerate DOCX/PDF (20 pages); verify preserved questions, task/key counts, numbering,
  and ZipGrade compatibility. Generator checks: 404 focused tests pass; 70 single-question
  samples exercise all seven interaction ratios. Instructor owns final visual review.

- Standardize reference filenames as YEAR_subject_assessment with matching stems across
  PDF/DOCX/ODT; update references and save a checksum-verified rename manifest. Set aside
  redundant biochemistry exports with identical extracted content. Keep archive-specific
  curation guidance in assessment documentation rather than Human Guidance.

- Record the instructor's preference to keep point values out of assessment titles and
  headings in Human Guidance and shared assignment, exam, and quiz style documentation.

- Compare the generated Genetics Exam 1 with the archived 2025 genetics midterm,
  including short answers. Record coverage and sampling gaps plus a proposed 16-row
  expansion in assessment_styles/GENETICS_EXAM1.md. Distinguish the three biochemistry
  Exam 1 PDFs from the genetics source; leave exam questions and selections unchanged.

- Clarify the separate ZipGrade capacity criterion: at most 100 numbered answer rows,
  with one row per matching prompt or MC/MA question regardless of point weight.
  Document reporting both points and rows; the existing validator enforces capacity.

- Apply the instructor's scoring rule to all assignments, exams, and quizzes in all classes:
  matching prompts earn 0.5 point each; MC/MA questions earn one point each. Automatic DOCX
  score totals use these weights while numbering and explicit total_points overrides remain
  independent. Document the shared rule and update CLI help. Genetics Exam 1 totals 59.5
  points across 84 answer rows (49 matching prompts and 35 MC/MA questions).
  Full pytest: 1,741 passed. Re-render the saved questions and verify the PDF score line
  displays 59.5 points.

- Follow the instructor's removal of all Chapter 7 tasks from Genetics Exam 1. Rebuild
  Chapters 1-6: all 47 selected blocks, 84 numbered rows, zero skips, 19 PDF pages.
  Reconcile every task with the build trace, YAML, answer key, and PDF labels; confirm
  continuous numbering and Chapter 7 absence. ZipGrade validation passes.

- Request five consecutive choices for medium circular digestion in Genetics Exam 1.
  Retain medium difficulty after enumerating valid maps; document the fixed answer-set
  limitation of medium linear fragments under the five-choice constraint. Final rebuild:
  53 blocks, 93 rows, zero skips, 22 pages; ZipGrade passes and the circular page/key are checked.

- Request five choices for both linear digests and Punnett-square selection in Genetics Exam 1.
  Remove chi-square calculation/decision because it was not covered; update the coverage notes.
  Rebuild: 53 blocks, 93 rows, zero skips, 22 PDF pages. ZipGrade and 23 focused tests pass;
  visually review the changed pages and independently verify their keys.

- Remove direct QPM rendering requirements and molecular reconstruction from formatting.
  BP generator subprocesses retain their configured QPM path. Existing builders, question
  selection, ZipGrade rules, pagination, and PDF export settings are unchanged.
- Execute authored browser scripts for visual capture; required resources must be available.
  Report missing resources and insufficient source bitmap/canvas resolution without repairing
  source HTML or scientific content.

- Rename local selections to `genetics_quiz1.csv`, `genetics_quiz2.csv`,
  `genetics_exam1.csv`, and `biostats_quiz1.csv`. The two former Genetics Exam 1
  filenames held different selections: Quiz 1 (20 tasks) and Exam 1 (54 tasks).
- Retain the previously curated biochemistry selection as `biochem_exam1.csv`,
  following the instructor's clarification, and update its builder. Reference BPW directly
  for full source catalogs; retain local selections for individual assessments.
- Move the canonical YAML format reference to `assessment_styles/YAML_EXAM_FORMAT.md`
  and update documentation links and converter references.
- Follow concurrent CSV renames to `biochem_tasks-exam1.csv` and `genetics_tasks-exam1.csv`
  in the existing study-guide and Quiz 1 callers. Keep the separate 54-block Genetics Exam 1
  selection at `genetics_tasks_exam1.csv`.
- Place `GENETICS_EXAM1.md` in `assessment_styles/`, following the instructor's clarified
  destination. Keep its assessment-specific selection and coverage scope separate from the
  reusable exam and quiz conventions in the same folder.
- Separate dedicated assessment shell recipes into `builders/` and general converters,
  validators, and PDF export into `converters/`. Update build commands, test and maintainer
  import paths, bootstrap comments, and documentation. Preserve `ef_tools/` as shared
  implementation and the standalone `tools/` boundary without editing vendored checks.
- Consolidate reusable assessment styling in `assessment_styles/`: move the formatting YAML
  and exam/quiz guides there, and merge the DOCX reference into `EXAM_STYLE.md`. Update the
  loader, links, code references, and YAML ignore exception. Remove the empty `styles/`
  directory; keep `docs/GENETICS_EXAM1.md` for assessment-specific selection decisions.
- Move all five assessment task CSVs into `task_files/` using Git moves. Update dedicated
  shell recipes, usage examples, selection links, and the repository map. Keep general-purpose
  Python CLIs in `launchers/` and shared implementation in `ef_tools/`.
- Move course build scripts from the root into `launchers/` with descriptive
  `build_genetics_quiz1.sh`, `build_genetics_quiz2.sh`, `build_biostats_quiz1.sh`, and
  `build_biochem_exam1_study_guide.sh` names. Rename the biostatistics layout helper to
  `format_biostats_quiz1.py` and update its callers. Resolve the repository root through Git
  so the relocated shell commands can run from other directories.
- Replace recursive quiz/study-guide directory deletion with removal of only the generated
  DOCX after YAML generation succeeds. Preserve the existing quiz output locations.
- Record the instructor's Exam 1 overlap, MATCH, and five-choice requirements in human guidance.
- Simplify the five course build recipes to flat 12-17-line shell scripts run from the
  repository root. Consolidate LibreOffice export settings in `launchers/docx_to_pdf.sh`.
  This supersedes the root-discovery wrappers and assessment-specific formatters above.
- Remove both per-assessment Python formatters. The common DOCX builder now supports
  optional question grouping and section page breaks, applied at rendering boundaries.
  The existing task importer accepts `--points` and a CSV `layout` column, preserving
  the biostatistics quiz's score and one-choice-per-line statement questions.

### Decisions and Failures

- The provisional build produces 51 of 54 blocks, 91 numbered rows, and 21 PDF pages.
  Exam mode skips the linear fragment digest, six-choice Punnett-square selection, and
  six-choice chi-square calculation/decision selection. Source-side five-choice support
  is pending an instructor decision. The strand and circular digest banks also need that
  support for repeatable builds; their accepted candidates fit A-E in this run.
- Use four choices for the DNA statement banks after a five-choice nucleotide-components
  run produced no candidates. The four-gene unique-gamete bank already has five options
  and does not accept `--num-choices`.
- Keep configuration tied to demonstrated callers. Pagination uses two common CLI options;
  do not add parallel YAML settings. Extend the existing importer contract test for point
  totals and choice layout; keep the rendering-boundary check temporary.

### Developer Tests and Notes

- Native-renderer cleanup: 397 focused converter, DOCX, import, typing, lint, and
  documentation checks passed; the final HTML-media regression check passed all 20
  HTML-importer tests. Browser/DOCX acceptance checks were temporary, not added to CI.
- Pass 256 focused converter, import-boundary, and documentation checks after splitting
  entry points. All seven Python converter CLIs load with `--help`; shell syntax passes.
  The existing checker permits converter-to-`ef_tools` imports and rejects the same import
  from `tools/`, without vendored modifications or exclusions.
- Complete isolated Genetics Exam 1 and biostatistics Quiz 1 builds through PDF export.
  Re-render saved questions through the relocated converter and confirm equivalent exam
  and quiz DOCX content. The fresh random exam build has 88 rows and six rejected tasks;
  the quiz has 17 rows with no skipped tasks. These are workflow checks, not full exam
  coverage approval. Retain evidence in `output_reorganization/` and remove temporary scripts.
- Pass 67 existing style-loader, DOCX formatting, matching, and Markdown-link checks after
  consolidating `assessment_styles/`. Formatting values are unchanged; no new tests or
  configuration switches were added.
- Validate the task-file relocation: all 146 tasks across the five CSVs resolve their
  generators and YAML inputs. Pass 63 focused importer, pipeline, Markdown-link, and shell
  checks plus Bash syntax checks. No new tests or regenerated assessment outputs are needed
  for the path-only change.
- Pass 247 focused task-pipeline, ZipGrade, matching-rendering, script-budget, Markdown-link,
  and executable-file checks. Shell syntax and formatter pyflakes checks pass; the relocated
  biostatistics formatter runs on copies of both current quiz artifacts.
- Inspect all 21 rendered draft pages after the pagination adjustment. This verifies draft
  rendering and A-E compatibility, not complete coverage or a fresh full pytest suite.
- Pass 293 final executable-file, Markdown-link, guidance-format, and function-typing checks.
  Verify all 91 key numbers are consecutive and all key letters are A-E. Remove the temporary
  candidate inventory and contact-sheet scripts after retaining their output as draft evidence.
- Verify the shared-tool refactor with 56 focused task-import, ZipGrade, matching, and DOCX
  tests plus a temporary pagination check. Shell syntax, lint, documentation links, and
  repository checks pass. Remove temporary verification scripts after retaining their results.
- The earlier generated draft directories were absent when refactor verification started.
  Compare old and new formatting using the same fresh exam and quiz inputs in
  `output_style_review/`; preserve all existing reference DOCX/PDF files by checksum.
  Review the 21-page exam and two-page quiz: DOCX content and extracted PDF text match.
  The quiz pages also match exactly; two exam pages show font/rendering differences, and
  a repeated export of the unchanged baseline also varies. Treat equality as diagnostic
  evidence, not an acceptance requirement. No fresh full pytest suite was run.
