# Plan: Multipart assessments from BPQ

## Context

The Genetics Final and semester quizzes reuse crosses, chi-square tables, and tetrad data across
several graded questions. The final currently assembles these groups from consecutive BBQ records.
The task CSV supplies the record count, and the importer finds the end of the shared setup by
looking for an image before the first stem. Generators have to know this print convention, and
it rules out text-only setups. [Task importer](../../../converters/bbq_tasks_to_exam_yaml.py)

## Objectives

- Let a BPQ generator draw one scenario and return one setup with ordered, independently graded
  parts.
- Generate a print section that shows the setup once and gives every scored response its own
  number and answer-key entry.
- Establish an Ultra workflow that preserves the shared draw and each supported response type.

## Design philosophy

Apply KISS at the generator boundary. Represent the setup and the ordered parts explicitly.
Reuse the BBQ item representation and the existing exam YAML section with `setup` and
`questions`. Generate, select, and validate the whole group as a unit. Count grade points,
logical parts, and ZipGrade response rows where each is used. [REPO_STYLE.md](../../REPO_STYLE.md)

## Scope

- Define the BPQ group contract and use it first for the eight-part dihybrid chi-square exercise.
- Adopt the contract for three-gene tetrads, four-gene cross counts, and the shared testcrosses
  once the pilot works.
- Prototype a fixed Ultra test with a shared setup and separate graded questions. Demonstrate
  the question-bank option using one self-contained item from the same draw.

## Non-goals

- Keep assessment editing, pagination, and selection of the final 100 ZipGrade rows in the
  instructor's existing workflow.
- Treat deployment to live courses and general-purpose QTI assessment packaging as separate
  projects.

## Current state summary

- BPQ's `collect_question_batches()` collects a flat list and applies its limit to individual
  items. It can stop in the middle of a batch. The new group path needs its own unit of selection.
- The exam formatter already supports an unnumbered shared setup and derives matching spans from
  numbered prompts. The tetrad set has six logical parts and 21 response rows. The three matched
  blocks each use three reusable lettered choices. [Question numbering](../../../ef_tools/question_utils.py)
- The tetrad generator writes repeated answers directly as BBQ pairs because the current QTI
  Package Maker matching validator requires unique choices. Preserve those keys in print and
  verify reusable choices separately in Ultra.
- Ultra supports text blocks and pages in fixed tests. Its documented QTI import creates question
  banks, and pools draw individual questions. BPQ's existing Blackboard ZIP export also produces a
  pool. Shared pages and repeated-key matching need separate Ultra verification.
  [Create tests](https://help.anthology.com/blackboard/instructor/en/assessments/tests/create-tests.html),
  [QTI packages](https://help.anthology.com/blackboard/instructor/en/assessments/questions/reuse-questions/qti-packages.html),
  and [Question pools](https://help.anthology.com/blackboard/instructor/en/assessments/questions/reuse-questions/question-pools.html).

## Architecture boundaries and ownership

### Mapping (milestones -> components)

| Milestone | Component | Review boundary |
| --- | --- | --- |
| M1 | BPQ generation and exam task importer | One draw, explicit setup, complete ordered parts, correct keys. |
| M2 | BPQ group generators and print recipe | Same group contract across question types and usable print output. |
| M3 | Blackboard export and instructor workflow | Supported item types, displayed setup, points, order, and matching behavior in Ultra. |

### File scope

| File or directory | Intended change | Canonical source |
| --- | --- | --- |
| BPQ `bptools.py` and the shared generators in `problems/chi_square/` and `problems/inheritance-problems/` | Add a small group writer or reuse the existing serializers through a group writer. Adopt it in `chi2-dihybrid_steps.py`, then the tetrad, large-cross, and testcross group generators. | Each generator's scenario and existing item logic. |
| `ef_tools/bbq_tasks.py` and `converters/bbq_tasks_to_exam_yaml.py` | Read explicit groups and feed setup, parts, media, and keys through the existing print pipeline. | BPQ group result. |
| `task_files/genetics_final.csv` and `generated/genetics_final*` | Opt the migrated tasks into group output and regenerate the final, key, and media. | Task CSV and BPQ. |
| `tests/test_bbq_task_exam_pipeline.py`, `tests/test_bbq_parse.py`, and BPQ generator checks | Exercise the group boundary, matching keys, and one ordinary import. | Group contract and exam rules. |
| [USAGE.md](../../USAGE.md) and both repos' changelogs | Document authoring, print generation, and the verified Ultra workflow. | Tested commands and captured results. |

### Group contract

Use one data-only JSON result per generator invocation in group mode. It carries `setup_html`
and `items`, an ordered list of existing BBQ records with their answer data. Use one opt-in
generator flag, provisionally `--group-json`, which the task runner can recognize in the
existing CSV flags column. Keep ordinary BBQ output available through the established
invocation. The setup supports prose, tables, and the same visual markup already handled by
the print importer.

Read exactly one group result and validate every part before adding it to the exam. Use the
list length for the part count and the existing question-span helper for printed numbering.
Report generator and part when an item fails parsing or the active exam rules. Publish only
complete groups. Use the same rendered setup for the whole group, and retain the answer letters
selected by the parser for the key.

## Milestone plan

| M | Title | Summary | Goal |
| --- | --- | --- | --- |
| M1 | Print pilot | Adopt explicit group output for the chi-square block. | Deliver a shared setup and eight keyed parts in the standard print build. |
| M2 | Mixed groups | Migrate tetrads, Mendelian cross counts, and testcrosses. | Use one authoring convention for the existing Genetics Final groups. |
| M3 | Ultra pilot | Assemble a fixed test and check independent bank export. | Document an instructor workflow with evidence of what Ultra preserves. |

- **M1.** Begin with the current chi-square generator and a saved example. Implement the result
  and its reader, then migrate the final's chi-square task. Exit when two fresh builds produce
  different datasets, each with one setup and eight matching keys, and a text-only group imports
  through the same path. Parallel-plan ready: no, the writer and reader share a new contract.
- **M2.** Begin once M1's result is usable through the normal build. Migrate the three remaining
  generator families. Exit when all three tetrad gene pairs have six classification responses
  and one worked distance choice each, and the cross groups use their own shared datasets.
  Parallel-plan ready: yes, the generators can migrate independently after the contract settles.
- **M3.** Begin after M1 with an authorized Ultra test course. Import or reuse the existing
  supported item export, add the setup as a text block, and place the parts together in order.
  Try one self-contained bank export with the setup embedded in the item. Check mixed matching
  and multiple choice using a short excerpt of the M2 tetrad group. Exit with an instructor
  preview and a graded attempt that confirm setup, order, scoring, and answer types for the
  supported workflow. Parallel-plan ready: yes, the fixed-test pilot can run during M2.

## Test and verification strategy

- Keep one focused importer regression for a group containing multiple choice and reusable
  matching answers. Assert one setup, the printed number span, and the letter keyed to each
  matching prompt. Include a text-only setup and an ordinary task path within focused checks.
- Use a small verification draw to recompute the chi-square result and all three tetrad
  classifications and distances from the printed data. Render the rebuilt Letter PDF outside
  the macOS sandbox and inspect the new groups for readable tables and answer rows. Use
  `source source_me.sh && python3` and the repository build scripts.
- Verify Ultra with the instructor preview and grading view. Check image presence, item scores,
  and whether the same matching choice can be used for several prompts. If a transfer drops
  part types or the grouping, use the supported item import and editor assembly and document
  the verified limitations. Record an unavailable live check as pending while print work ships.

## Migration and compatibility policy

Migrate existing task rows one group at a time. Keep numeric `group_size` support through
the migration so older task files still import. Once the current callers are migrated, search
both repositories for remaining users before retiring the visual-split path. Pass through the
existing individual-item exporter for supported Ultra types. Select complete draws before
assembling test variants, and use a fixed item order when the parts build on each other.

## Risk register

| Risk | Trigger and impact | Owner and response |
| --- | --- | --- |
| A draw is split or mixed | A setup and key refer to different values, or the output budget stops mid-group. | BPQ and importer validate the complete group before adding it. Check against independent recomputation. |
| Printed numbering diverges | A matching block is treated as one response or counted as points. | Print importer uses the existing response-span helper for ranges and keys. Fix the conversion before rollout. |
| Ultra changes question or page structure | The import loses the setup, repeating choices, sequence, or points. | Ultra pilot records the behavior and uses reviewed manual assembly or limits the export to verified items. |

## Rollout and release checklist

- [ ] Run the normal genetics final build twice and confirm different complete groups, matching
  keys, normal filenames, and output under `generated/`.
- [ ] Verify that ordinary BBQ tasks and older numeric group tasks still run.
- [ ] Record which Ultra steps work in an authorized test course before describing them as
  supported.

## Documentation close-out requirements

Update the usage guide with one generator example and the print and Ultra workflows that pass
verification. Record changes in both changelogs and move this plan to the archive at closeout.
