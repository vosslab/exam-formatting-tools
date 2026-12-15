# File structure

This map identifies the runtime code, assessment inputs, generated output, and
maintainer records. See [CODE_ARCHITECTURE.md](CODE_ARCHITECTURE.md) for the
component responsibilities and the Genetics Final data flow.

## Top-level layout

```text
exam-formatting-tools/
+- README.md
+- AGENTS.md
+- bbq_settings.yml
+- source_me.sh
+- assets/fonts/
+- assessment_styles/
+- builders/
+- converters/
+- devel/
+- docs/
+- ef_tools/
+- generated/
+- intermediate_files/
+- past-exams/
+- task_files/
+- tests/
`- tools/
```

| Path | Purpose |
| --- | --- |
| [../bbq_settings.yml](../bbq_settings.yml) | BPQ paths, aliases, and generator environment settings |
| [../source_me.sh](../source_me.sh) | Python environment setup and sibling-checkout import paths |
| [../assets/fonts/](../assets/fonts/) | Static editable font faces and licensing information |
| [../assessment_styles/](../assessment_styles/) | YAML format, document style settings, and assessment decisions |
| [../builders/](../builders/) | Course- and assessment-specific assembly recipes |
| [../converters/](../converters/) | General-purpose CLI converters, validators, and exports |
| [../ef_tools/](../ef_tools/) | Shared Python parsing, rendering, layout, media, and font modules |
| `generated/` | Local assessment deliverables and review output |
| `intermediate_files/` | Ignored build workspaces for YAML, media, and generated inputs |
| [../past-exams/](../past-exams/) | Tracked Markdown collection of the current corrected past-exam texts |
| [../task_files/](../task_files/) | Task CSV selections and matching-set maps |
| [../tests/](../tests/) | Unit, integration, repository, and explicit E2E checks |
| [../tools/](../tools/) | Standalone utilities that do not depend on repository packages |

## Key subtrees

### `builders/`

Builders coordinate a specific assessment rather than defining general document
behavior. [../builders/build_genetics_final.sh](../builders/build_genetics_final.sh)
is the Genetics Final recipe: it creates the editorial draft, appends the Fun
Points page through [../builders/add_exam_fun_points_page.py](../builders/add_exam_fun_points_page.py),
creates the colleague copy, and exports a PDF. Start a simple shell recipe from
[../builders/TEMPLATE.sh](../builders/TEMPLATE.sh); put reusable processing in
Python modules instead.

### `converters/` and `ef_tools/`

`converters/` is the CLI boundary. Its scripts can import `ef_tools/`; the
shared package never imports a converter. The core DOCX modules are
[../ef_tools/docx_builder.py](../ef_tools/docx_builder.py),
[../ef_tools/docx_choice_builder.py](../ef_tools/docx_choice_builder.py),
[../ef_tools/docx_images.py](../ef_tools/docx_images.py), and
[../ef_tools/docx_fonts.py](../ef_tools/docx_fonts.py).

### `task_files/` and external BPQ content

Task CSVs identify the generators and per-question options for a curated exam.
[../task_files/genetics_final.csv](../task_files/genetics_final.csv) is a
medium-level Genetics Final draft covering topics 01 through 09 and a small
topic-11 gene-tree component. The external BPQ bank remains the authority for
question content, including fun-point riddles, mental rotation, procedural
puzzles, matching data, and the riddle-train SVG.

`task_files/matching_sets/` contains local JSON maps used by
[../tools/split_matching_yaml.py](../tools/split_matching_yaml.py). Its generated
matching YAML belongs in `intermediate_files/matching_sets/`.

### `past-exams/`

[../past-exams/](../past-exams/) is a Git-tracked, searchable Markdown
collection of corrected current exam copies, with course indexes and a naming
contract. See [../past-exams/README.md](../past-exams/README.md) for the
`YEAR_semester_coursename_testname_part.md` convention. Local binary references
remain under ignored `ARTIFACTS/`; this collection is not a checksum archive of
superseded source copies.

### `tests/` and `devel/`

Fast tests live at the root of `tests/`; explicit real-generator checks live
under `tests/e2e/`. `devel/` holds maintainer utilities such as release,
documentation, and calibration helpers and is not in the normal build path.

## Generated artifacts

`generated/` is Git-ignored. Builders publish finished DOCX and PDF files,
instructor answer keys, and review reports here. Keep the working YAML and its
`<stem>_files/` media directory together in the build's `intermediate_files/`
subdirectory. Generated matching banks and other build inputs also live in
`intermediate_files/`.

`_temp/` is reserved for disposable scratch scripts, not staged exams or
rendered outputs. `ARTIFACTS/` is an ignored local reference collection for
binary past exams. The repository also ignores ordinary local products such as
PDF, DOCX, ODT, root `images/`, temporary output directories, and LibreOffice
lock files; see [../.gitignore](../.gitignore).

## Documentation map

| Document | Purpose |
| --- | --- |
| [../README.md](../README.md) | Repository overview and first successful workflow |
| [INSTALL.md](INSTALL.md) | Dependencies, sibling repositories, and installation checks |
| [USAGE.md](USAGE.md) | Converter and builder workflows |
| [FILE_FORMATS.md](FILE_FORMATS.md) | Input and output artifact reference |
| [CODE_ARCHITECTURE.md](CODE_ARCHITECTURE.md) | Components and end-to-end data flow |
| [CHOICE_FORMATTING.md](CHOICE_FORMATTING.md) | Choice measurement, layouts, and LibreOffice editing |
| [../assessment_styles/YAML_EXAM_FORMAT.md](../assessment_styles/YAML_EXAM_FORMAT.md) | Canonical exam YAML schema |
| [../assessment_styles/README.md](../assessment_styles/README.md) | Assessment-specific selection and presentation records |
| [../past-exams/README.md](../past-exams/README.md) | Past-exam naming and collection policy |
| [CHANGELOG.md](CHANGELOG.md) | Dated implementation history |
| [REPO_STYLE.md](REPO_STYLE.md) | Repository organization and naming rules |

## Where to add new work

| Adding... | Place it in... |
| --- | --- |
| Input-format converter | `converters/<format>_to_exam_yaml.py` |
| Assessment build recipe | `builders/build_<course>_<assessment>.sh` |
| Curated question selection | `task_files/<assessment>.csv` |
| New BPQ question, riddle, or bonus artwork | sibling `biology-problems` bank |
| Shared parser or DOCX behavior | `ef_tools/<module>.py` |
| Document-wide style value | `assessment_styles/exam_styles.yaml` |
| Assessment-specific decision record | `assessment_styles/<ASSESSMENT>.md` |
| Focused regression test | `tests/test_<module>.py` |
| Whole-workflow test | `tests/e2e/e2e_<name>.{sh,py}` |
| Tracked past-exam text | `past-exams/YEAR_semester_coursename_testname_part.md` |
| Durable maintainer documentation | `docs/<TOPIC>.md` |
