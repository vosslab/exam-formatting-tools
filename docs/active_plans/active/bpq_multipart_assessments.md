# Plan for multipart assessments from BPQ

The manager accepted the completed implementation and print review. Test results, audit reports,
and generated artifacts are recorded in the [execution ledger](../workstreams/bpq_multipart_execution.md).

The counts below describe that initial rollout. Later Genetics Final edits added the linked
two-gene tetrad chain as a sixth group, selected six genes for the multigene cross, and added
a separate gamete-count question for the second parent.

## Context

The Genetics Final uses one scenario for several questions on crosses, chi-square analysis, and
tetrads. Its original task rows assemble each set from consecutive BBQ records. The numeric
`group_size` gives the record count, and the importer looks for visual markup to separate the
setup from the first stem. Native BPQ chains give that setup an explicit field and support
text-only scenarios.

## Objectives

- Draw each scenario once and publish its setup and ordered questions together.
- Show the setup once and give each graded response the correct printed number and key entry.
- Build the Genetics Final with five chains totaling 24 logical parts, 39 response rows, and
  30 points under the formatter's default scoring.

## Design philosophy

Use KISS at the generator boundary. Encode the setup, parts, and keys directly in JSON, reuse the
exam YAML section and HTML/media conversion, and use the formatter's existing matching numbering
and scoring. Native matching has a reusable choice bank and one keyed choice index per prompt.
[REPO_STYLE.md](../../REPO_STYLE.md)

## Scope

| New BPQ generator | Logical parts | Response rows | Points |
| --- | ---: | ---: | ---: |
| `multigene_cross_counts_chain.py` | 3 | 3 | 3 |
| `dihybrid_chi_square_chain.py` | 8 | 8 | 8 |
| `two_point_testcross_chain.py` | 5 | 5 | 5 |
| `three_point_testcross_chain.py` | 2 | 2 | 2 |
| `three_gene_tetrad_chain.py` | 6 | 21 | 12 |
| **Total** | **24** | **39** | **30** |

The chain kinds are MC, MA, and MATCH. The tetrad chain contains three matching parts with six
prompts each and three map-distance choices. The point totals use one point per MC or MA question
and half a point per matching prompt.

## Non-goals

Final editorial selection and pagination stay with the instructor. A fixed Ultra test prototype
and live grading verification are separate work.

## Architecture boundaries and ownership

| Milestone | Component | Review boundary |
| --- | --- | --- |
| M1-M4 | BPQ writer and exam task importer | Versioned JSON, ordered parts, complete keys, helpful errors. |
| M5-M9 | Five BPQ generators | One draw per chain and correct scenario math. |
| M10-M11 | Exam section assembly and Genetics Final task CSV | One setup per group, correct ordering, compatibility of legacy rows. |
| M12-M14 | Standard print build and review | Key, numbering, scoring, layout, and delivery of the generated assessment. |

### File scope

| File or directory | Intended change |
| --- | --- |
| BPQ `bpq_chains/writer.py` | Add shared chain types, validation, and complete-chain CLI output. |
| BPQ `problems/chi_square/`, `problems/inheritance-problems/large_crosses/`, and `problems/inheritance-problems/gene_mapping/` | Add the five scripts listed above. Keep every original generator file untouched. |
| [bbq_tasks.py](../../../ef_tools/bbq_tasks.py), `ef_tools/bpq_chains.py`, and [bbq_tasks_to_exam_yaml.py](../../../converters/bbq_tasks_to_exam_yaml.py) | Launch chain tasks, validate their output, and convert them through the existing YAML, media, and answer-key pipeline. |
| [genetics_final.csv](../../../task_files/genetics_final.csv) | Point the five rows at their respective new scripts and set `generator_format=chain`. Leave `group_size` blank on those rows. |
| Focused tests in both repositories | Exercise complete chain selection, input validation, shared setup, and reusable keyed choices. |
| `generated/genetics_final*` | Canonical outputs from the existing builder and revised task CSV. Build in an isolated checkout and copy verified artifacts back. |
| [USAGE.md](../../USAGE.md), BPQ `docs/QUESTION_CHAIN_FORMAT.md`, and both changelogs | Explain CSV selection, authoring, and the documented scope. |

### Chain contract

The BPQ invocation writes `bpq-<script-stem>-chains.json` as UTF-8 JSON. Schema version 1 uses
a root object with `schema_version` and `chains`. Each chain has nonblank `setup_html` and
at least two ordered `parts`. Every part has `kind`, nonblank `stem_html`, at least two
`choices_html`, and zero-based `answer_indices`. MC has one index and MA has one or more
distinct indices. MATCH adds at least two ordered `prompts_html` and carries one choice index
per prompt. Matching indices may repeat.

The BPQ CLI defaults to one draw. Its `-d` count and optional `-x` cap apply to whole chains.
The task importer expects one complete chain per selected row. A blank `generator_format`
uses existing BBQ behavior, including the legacy numeric `group_size` route. Chains use the
shared numbering, media conversion, and key writer after the whole chain validates.

## Milestone plan

Each milestone has a dispatch boundary and a check that must pass before dependent work closes.

| M | Title | Summary | Depends on | Goal and completion evidence |
| --- | --- | --- | --- | --- |
| M1 | Native chain contract | Agree on the artifact, cardinality, order, and keys. | Scope approval | Writer and reader agree on UTF-8 version 1 JSON, MC, MA, and reusable MATCH. |
| M2 | BPQ writer | Write one atomic artifact with whole-chain CLI selection. | M1 | Writer checks cover ordering, repeated matching keys, and preserving the prior artifact on failure. |
| M3 | Exam task reader | Add the chain selector, isolated execution, and validation. | M1 | One complete chain loads per row, malformed input reports the task, and both legacy BBQ paths pass regression checks. |
| M4 | Part formatting | Convert native parts through existing HTML, media, and key logic. | M1, M3 | MC, MA, and matching keep their keyed choices and prompt order. Blank printable fields report their location. |
| M5 | Multigene cross counts | Add the three-part generator from one shared cross with a configurable gene count. | M2 | Three five-choice parts generate from one worksheet and independent enumeration confirms all keys. |
| M6 | Dihybrid chi-square | Add the eight-part generator from one data table. | M2 | Independent calculation confirms the expected counts, contributions, test statistic, p-value interval, and conclusion. |
| M7 | Two-point testcross | Add the five-part generator from one progeny table. | M2 | Recompute all five keys from the displayed counts. |
| M8 | Three-point testcross | Add the two-part generator for the two adjacent intervals. | M2 | Recompute both distances from one table and confirm the adjacent-interval order. |
| M9 | Three-gene tetrads | Add three classification banks and three distance questions from one table. | M2 | Verify all six logical parts and 21 response rows, including 18 keyed classifications with reusable letters. |
| M10 | Section assembly | Place one setup before the ordered parts and use shared numbering and scoring. | M3, M4 | Integration tests cover one section per chain, answer order, spans, and existing ordinary and numeric-group tasks. |
| M11 | Genetics Final CSV and build | Switch five rows to the new scripts and run the normal builder in isolation. | M5-M10 | Exactly five CSV rows opt in. Fresh builds complete with zero skips and all five chain groups. |
| M12 | Independent key audit | Recompute answers from the generated assessment data. | M11 | Audit confirms 24 logical parts, 39 response rows, 30 points, and the correct answer for every chain response. |
| M13 | Independent visual audit | Inspect the affected Letter PDF pages. | M11 | Reviewer sees one complete setup per group and readable choices and matching banks. Record page breaks for editorial review. |
| M14 | Delivery | Accept combined work and distribute verified review copies. | M12, M13, specification and quality acceptance | Independent integration review accepts the draft. PDF, DOCX, and key copies match the approved isolated artifacts. |

Parallel work was ready once M1 settled. The writer and task reader proceeded independently, the
five generator scripts used the shared writer API, and the key and visual reviews used the same
completed build. The manager routed corrections and fresh reviews before accepting delivery.

## Test and verification strategy

- Verify native MC, MA, and reusable matching keys with a text-only chain. Verify that a malformed
  part or incompatible chain cannot yield a partial section, and that ordinary BBQ and legacy
  grouped tasks still import through the usual path. Use focused Python tests.
- Run all five BPQ scripts through the task converter. Check logical parts, response rows,
  and points against the table. Independently recompute representative genotype counts,
  chi-square calculations, testcross values, and tetrad classifications and distances from
  the source data.
- Run the [Genetics Final builder](../../../builders/build_genetics_final.sh) from an isolated
  checkout with the revised BPQ sources available. Verify fresh draws, shared setups, readable
  Letter pages and tables, and a complete key. Use the provided scripts outside the macOS
  sandbox for every command that can invoke LibreOffice.
- Keep review artifacts directly under `generated/`. Copy the verified outputs back only after
  checking the isolated build. Fix the affected generator, conversion, or layout and repeat its
  acceptance checks when verification fails.

## Risk register

| Risk | Trigger and impact | Owner and response |
| --- | --- | --- |
| Partial or mixed draw | An invalid part slips through or the output cap splits a draw. | Writer and importer validate complete chains and apply the cap to chains. |
| Incorrect answer mapping | Matching indices repeat or display order changes and a key no longer follows its prompt. | Formatter owner verifies keyed letters against displayed choice order and checks numbering and grading. |
| Layout regression | An explicit setup introduces clipping or breaks pagination. | Build reviewer inspects the Letter PDF and reruns affected layout checks after correction. |

## Documentation close-out requirements

Keep the [execution ledger](../workstreams/bpq_multipart_execution.md) current through specification,
quality, and integration review and the final artifact checks. Record the result in both changelogs.
Archive the plan through the repository's normal Git workflow after acceptance.
