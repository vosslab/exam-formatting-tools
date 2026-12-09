# BPQ multipart execution ledger

The manager coordinates the work for [bpq_multipart_assessments.md](../active/bpq_multipart_assessments.md).
Assigned agents implement and verify their files. The manager routes fresh specification, quality,
and integration reviews, resolves findings, and accepts the generated assessment.

The plan is complete. The manager accepted the third isolated build and its review artifacts.

## Decisions

- Use a versioned native JSON chain with MC, MA, and MATCH. The BPQ CLI caps complete chains
  and the task converter requests one draw. The writer and task reader validate the same ordered
  fields. Matching requires two or more prompts and allows repeated keys.
- The user approved five new BPQ scripts and directed that the original generators remain
  untouched. The task CSV switches exactly five rows to `generator_format=chain`, and all five
  keep `group_size` blank. Other CSV rows retain their existing selection behavior.
- The Genetics Final is the acceptance consumer. LMS export and live grading are separate work.
  Build and inspect the assessment from isolated sources before copying verified outputs back.
- The public BPQ import is `bpq_chains.writer`. This keeps the helper within BPQ's root script
  budget and gives all five generators a single import and CLI contract.

## Assignments and evidence

| Assignment | Owner | Dependency | Status and evidence |
| --- | --- | --- | --- |
| BPQ writer | Writer agent | Versioned fields and CLI contract | Specification and quality reviews passed. Nine focused tests passed, and a write-failure check preserved the previous artifact. The usage guide now names the output and links to the authoring guide. |
| Task input | Input agent | Artifact and CSV contract | Specification and quality reviews passed. All 44 focused checks passed in each review. |
| YAML, media, and key conversion | Formatter agent | Task input and shared validation | Corrections reject blank printed setup, stems, choices, and prompts. Errors identify the task and affected field. Specification re-review passed 26 pipeline tests, and quality review passed 73 checks. |
| Four-gene cross counts | Cross generator agent | BPQ writer API | Recomputed 15 keys across five scenarios. Passed the independent key and print reviews. |
| Dihybrid chi-square | Chi-square generator agent | BPQ writer API | Recomputed 1,600 keys across 200 chains, covering five p-value intervals and both decisions. Passed the independent key and print reviews. |
| Two-point testcross | Testcross generator agent | BPQ writer API | The two testcross scripts passed 2,800 combined key checks across 800 chains. Passed the independent key and print reviews. |
| Three-point testcross | Testcross generator agent | BPQ writer API | The two testcross scripts passed 2,800 combined key checks across 800 chains. Passed the independent key and print reviews. |
| Three-gene tetrads | Tetrad generator agent | BPQ writer API and reusable matching | Verified 360 classifications and 60 map-distance keys across 20 draws. Passed the independent key and print reviews. |
| Genetics Final CSV | CSV agent | Five script paths and chain selector | Five native rows resolve to new scripts with blank `group_size`. The original four BPQ entry point files have no diff. The integrated build used all five rows. |
| BPQ repository integration | Repository checks agent | Writer package and new scripts | Verified the narrow `bpq-*-chains.json` ignore rule, package marker visibility, and executable bits for all five CLI scripts. |
| Documentation | Documentation agent | Confirmed writer API and scope | Authoring, usage, changelogs, and execution notes updated. The authoring example produced the two expected keyed parts, and the Markdown link suites passed. |
| Specification review | Independent reviewers | Implementation evidence | Writer, task reader, and corrected formatter accepted. Generator correction rechecked 310 keys across 50 chains. |
| Quality review | Independent reviewers | Specification acceptance | Writer, task reader, and corrected formatter accepted. |
| Integration review | Independent reviewer | Quality acceptance and build evidence | Accepted the draft's 177 rows, all five spans and associated points, ordered reusable keys, five setup images, and both editable DOCX files. |
| Isolated build, artifact checks, and copy | Build verification owner | Integrated changes and required reviews | Third isolated build passed. Independent visual and key audits passed. Verified review copies are in `generated/`. |

## Documentation checks

- `source source_me.sh && python3 -m pytest tests/test_markdown_links.py -q` passed in
  the formatter repository (107 tests) and BPQ (109 tests).
- The full Python example in BPQ's chain-format guide ran in a disposable `generated/` directory.
  It emitted one chain with an MC key of `[1]` and matching keys of `[0, 0, 1]`.
- `source source_me.sh && python3 devel/rotate_changelog.py --yes` rotated the formatter
  changelog. Date headings remain unique across the active changelog and archives.

## Acceptance checks

- The standard print build includes five native chains with 24 logical parts, 39 response
  rows, and 30 points under default scoring.
- Each setup appears once and every response has the correct ordered number and key. Repeated
  matching letters key all 18 tetrad classification prompts correctly.
- The Letter PDF and editable outputs render the changed groups, and the key and media are
  present. Record exact commands, results, review verdicts, and remaining limits here before
  closing the plan.

## Integrated build evidence

- Two isolated runs of `bash builders/build_genetics_final.sh` generated different draws for
  all five chain groups. The second run reported zero skips. An independent audit verified
  39 ordered responses and confirmed the planned 24 logical parts, 39 response rows, and
  30 points. PDF inspection accepted the layout, including the chi-square and tetrad setups
  appearing on the pages immediately before their questions.
- The third isolated run of `bash builders/build_genetics_final.sh` exited zero outside the
  macOS sandbox. The review draft has 177 response rows, zero skips, and 43 US Letter pages.
  The independent key audit verified all 39 chain responses, confirmed the 24-part, 39-row,
  30-point totals, and confirmed fresh datasets across all five groups compared with the
  second run. Audit report is at `generated/bpq_chain_key_audit.md`.
- Verified copies are `generated/genetics_final_chain_review.pdf`,
  `generated/genetics_final_chain_review.docx`, and `generated/genetics_final_chain_review-key.txt`.
  Copies match the isolated output bytes. `unzip -tq` passed for the DOCX, and `pdfinfo`
  reported 43 US Letter pages. The complete isolated source bundle is under
  `/private/tmp/bpq-chain-reviewed.UF7a2t/exam-formatting-tools/generated/`.
- The visual reviewer inspected pages 11, 21-22, 28, 29, and 31-32 and confirmed each setup appears
  once and the choices and matching banks are readable and intact. The chi-square and tetrad
  setups appear on the pages immediately preceding their questions, with a sheet turn when
  printed duplex. Visual report is at `generated/bpq_chain_visual_review.md`.
- `source source_me.sh && python3 -m pytest tests/` in the final isolated formatter checkout
  passed 2,543 tests. It reported one pre-existing Bandit B314 failure in
  `tests/test_docx_fonts.py`, reproduced on the baseline, and an existing 909-line source advisory.
- BPQ's focused writer, generator, and core checks passed 76 tests. Pyflakes accepted all
  new BPQ source files.
