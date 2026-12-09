# File structure

This map shows where runtime code, converter entry points, generated artifacts, tests, and documentation belong. See [CODE_ARCHITECTURE.md](CODE_ARCHITECTURE.md) for responsibilities and data flow.

## Top-level layout

```text
exam-formatting-tools/
+- README.md
+- AGENTS.md
+- CLAUDE.md
+- VERSION
+- REPO_TYPE
+- bbq_settings.yml
+- LICENSE.LGPL-3.0
+- LICENSE.CC-BY-4.0
+- source_me.sh
+- pip_requirements*.txt
+- Brewfile
+- ef_tools/
+- builders/
+- converters/
+- task_files/
+- assessment_styles/
+- assets/fonts/
+- past-exams/
+- tests/
+- devel/
+- tools/
`- docs/
```

| Path | Purpose |
| --- | --- |
| [../bbq_settings.yml](../bbq_settings.yml) | Default paths and script aliases for website task CSVs |
| [../source_me.sh](../source_me.sh) | Bash bootstrap and sibling-checkout `PYTHONPATH` setup |
| [../ef_tools/](../ef_tools/) | Shared parsing, validation, layout, and rendering modules |
| [../builders/](../builders/) | Dedicated shell recipes for individual assessments |
| [../converters/](../converters/) | General-purpose format converters and validators |
| [../task_files/](../task_files/) | Assessment task CSV selections |
| [../assessment_styles/](../assessment_styles/) | Assessment creation, styling, planning, and decision documents plus formatting YAML |
| [../past-exams/](../past-exams/) | Searchable Markdown and course indexes for current corrected past exams; binary sources stay in ignored `ARTIFACTS/` |
| [../assets/fonts/README.md](../assets/fonts/README.md) | Bundled editable fonts and licenses for DOCX embedding |
| [../tests/](../tests/) | Fast tests, explicit E2E checks, and repository gates |
| [../devel/](../devel/) | Maintainer, calibration, changelog, and release scripts |
| [../tools/](../tools/) | Standalone utilities; keep repo-package imports out of this directory |
| [docs](.) | User, maintainer, and repository guidance |

## Key subtrees

### `converters/`

General-purpose Python CLIs provide converters and validators. Run them through
`source source_me.sh && python3 converters/<script>.py`; see [USAGE.md](USAGE.md) for examples.

These application-facing commands may import `ef_tools/`. The separate `tools/` directory
remains for standalone utilities independent of repository-local packages.

### `builders/`

Builders are either task-CSV wrappers or custom composition scripts. Both write canonical YAML,
then call the shared DOCX renderer and optional [docx_to_pdf.sh](../converters/docx_to_pdf.sh)
export. The root retains `source_me.sh` for environment setup. Current assessment-specific
selection and presentation decisions belong in [../assessment_styles/](../assessment_styles/).

Start new shell recipes from [TEMPLATE.sh](../builders/TEMPLATE.sh). Keep them as flat command
sequences; put processing, validation, and reusable behavior in Python. Use distinctive assessment
filenames directly under `generated/`, rather than creating a folder for every assessment.

[../builders/make_genetics_quiz3.py](../builders/make_genetics_quiz3.py) is an example custom
composition script; it is an alternative to task-CSV input, not a separate document pipeline.

### `task_files/`

Task CSVs select the question generators for each course and assessment. Dedicated build scripts
refer to these files explicitly; `bbq_settings.yml` resolves their source paths and aliases.
Keep curated assessment selections here; reference full BPW catalogs directly under
`~/nsh/PROBLEMS/biology-problems-website/task_files/`. Handout selections use the same directory
and are rendered by the common pipeline with `document_type: handout`.

`task_files/matching_sets/` holds JSON split mappings. Their YAML outputs go under
`generated/matching_sets/`.
Curate wording in the original BPQ banks and group membership or metadata in the JSON maps.
[split_matching_yaml.py](../tools/split_matching_yaml.py) refreshes the outputs; assessment recipes
run it before drawing questions. Review upstream changes using the source and comparison revision
in each JSON map. See [SPLITTING_MATCHING_BANKS.md](SPLITTING_MATCHING_BANKS.md).

### `ef_tools/`

Modules are single-purpose and imported directly. Add a matching test named `tests/test_<module>.py` when a new stable behavior warrants permanent coverage.

DOCX assembly and shared text formatting live in `docx_builder.py`; answer choices and matching prompts live in `docx_choice_builder.py`; image sizing and native table conversion each have their own modules.
[../ef_tools/choice_measurement.py](../ef_tools/choice_measurement.py) measures formatted text choices, while
[../ef_tools/layout.py](../ef_tools/layout.py) tests each measurement against the configured tab slot and chooses a named choice style.

### `tests/`

Fast unit and integration tests live at the top level, including a synthetic
HTML-to-YAML-to-DOCX pipeline. The real-generator workflow runs through
[../tests/e2e/e2e_bbq_tasks_quiz.py](../tests/e2e/e2e_bbq_tasks_quiz.py), outside
the ordinary pytest lane. Browser-specific tests belong under `tests/playwright/`.

### `devel/`

Maintainer scripts include changelog rotation and release preparation, version helpers, Playwright setup, Markdown diagnostics, and image-choice calibration. They are not the runtime path for exam conversion.

## Generated artifacts

The following outputs are ignored by Git and should not be used as committed fixtures:

- `ARTIFACTS/` for local reference DOCX/ODT samples.
- `generated/ASSESSMENT.*` for assessment YAML, DOCX, PDF, keys, and setup snapshots, using
  distinctive assessment prefixes.
- `generated/matching_sets/` for matching banks created from local JSON maps.
- Existing `output*/` directories for historical or smoke-test runs; new assessment builders use `generated/`.
- `*.docx`, `*.yaml`, and `*.odt` for local artifacts, except the tracked style YAML under `assessment_styles/`.
- Root `images/`, `report_*.txt`, and LibreOffice lock files.

Converters may create `<stem>_files/` media directories beside YAML. Put those outputs under
`generated/`, alongside the assessment YAML, unless the media is intentionally tracked. The
repository does not use a blanket `<stem>_files/` ignore. Python cache contents are local
byproducts; `.pytest_cache/` carries its own nested ignore file, while `__pycache__/` is not a
repository `.gitignore` rule.

Tracked configuration is the exception to the broad YAML ignore: [../assessment_styles/exam_styles.yaml](../assessment_styles/exam_styles.yaml) remains committed.

To clean generated assessment files, remove `generated/` or one assessment's prefixed files and
its media folder. Shared folders such as `generated/matching_sets/` are appropriate; a separate
folder for each assessment or handout is unnecessary.
Build recipes recreate their outputs and required split banks. Save any manually edited documents
or fixed classroom versions elsewhere before cleanup.

## Documentation map

| Document | Audience and purpose |
| --- | --- |
| [README.md](../README.md) | Newcomer overview and first successful workflow |
| [INSTALL.md](INSTALL.md) | Dependencies, sibling repositories, and install verification |
| [USAGE.md](USAGE.md) | CLI workflows and examples |
| [FILE_FORMATS.md](FILE_FORMATS.md) | Input and output artifact reference |
| [YAML_EXAM_FORMAT.md](../assessment_styles/YAML_EXAM_FORMAT.md) | Canonical exam YAML schema |
| [EXAM_STYLE.md](../assessment_styles/EXAM_STYLE.md) | Exam presentation, ZipGrade rules, and shared DOCX formatting |
| [QUIZ_STYLE.md](../assessment_styles/QUIZ_STYLE.md) | Subject-independent quiz presentation and scoring conventions |
| [CHOICE_FORMATTING.md](CHOICE_FORMATTING.md) | Named choice styles, formatted-answer measurement, tab slots, and LibreOffice editing |
| [assessment_styles/README.md](../assessment_styles/README.md) | Assessment-specific selection, coverage, and presentation records |
| [CODE_ARCHITECTURE.md](CODE_ARCHITECTURE.md) | Components and data flow |
| [WORKFLOW_LOGIC_AUDIT.md](WORKFLOW_LOGIC_AUDIT.md) | Converter ownership, output publication, and follow-up priorities |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | Symptoms, causes, and recovery steps |
| [FAQ.md](FAQ.md) | Short answers to recurring workflow questions |
| [DEVELOPMENT.md](DEVELOPMENT.md) | Test, documentation, and release workflows |
| [ROADMAP.md](ROADMAP.md) | Forward-looking work and scope boundaries |
| [RELATED_PROJECTS.md](RELATED_PROJECTS.md) | Upstream content and companion tooling |
| [NEWS.md](NEWS.md) | Curated release highlights |
| [RELEASE_HISTORY.md](RELEASE_HISTORY.md) | Detailed release record |
| [CHANGELOG.md](CHANGELOG.md) | Dated implementation history |
| [REPO_STYLE.md](REPO_STYLE.md) | Repository organization and naming rules |
| [PYTHON_STYLE.md](PYTHON_STYLE.md) | Python coding conventions |
| [PYTEST_STYLE.md](PYTEST_STYLE.md) | Permanent-test policy and pytest lanes |
| [MARKDOWN_STYLE.md](MARKDOWN_STYLE.md) | Markdown formatting conventions |

## Where to add new work

| Adding... | Place it in... |
| --- | --- |
| Input-format converter | `converters/<format>_to_exam_yaml.py` |
| Course build recipe | `builders/build_<course>_<assessment>.sh` |
| Assessment question selection | `task_files/<selection>.csv` |
| Assessment selection/coverage notes | `assessment_styles/<ASSESSMENT>.md` |
| Shared parser or renderer | `ef_tools/<module>.py` |
| DOCX style value | [../assessment_styles/exam_styles.yaml](../assessment_styles/exam_styles.yaml) |
| Focused unit test | `tests/test_<module>.py` |
| Whole-system test | `tests/e2e/e2e_<name>.{sh,py}` |
| Maintainer or calibration script | `devel/<script>.py` |
| Durable documentation | `docs/<TOPIC>.md` using uppercase underscores |
