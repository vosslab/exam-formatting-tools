# File formats

This reference lists the source files accepted by the converters and the artifacts they write. The field-level exam YAML contract remains in [YAML_EXAM_FORMAT.md](../assessment_styles/YAML_EXAM_FORMAT.md).

## Input formats

- Cleaned Blackboard HTML uses `.html` or `.htm` and is read by [html_to_exam_yaml.py](../converters/html_to_exam_yaml.py).
- bptools BBQ text uses `.txt` and is read by [bbq_to_exam_yaml.py](../converters/bbq_to_exam_yaml.py).
- BPW task CSV uses `.csv` with `subject,topic,script,flags,input`. Use blank lines between
  groups. Optional `notes` record editorial decisions. Optional `layout` sets the number of
  choice columns from 1 to 5. The task converter resolves aliases from the settings file.
  [bbq_tasks_to_exam_yaml.py](../converters/bbq_tasks_to_exam_yaml.py) · [bbq_settings.yml](../bbq_settings.yml)
- Oklahoma exports use `.txt` and are read by [okla_to_exam_yaml.py](../converters/okla_to_exam_yaml.py).
- Existing exam DOCX files use `.docx` and are read by [docx_to_exam_yaml.py](../converters/docx_to_exam_yaml.py).
- Exam YAML uses `.yml` or `.yaml` and is read by [yaml_to_exam_docx.py](../converters/yaml_to_exam_docx.py) and [validate_zip_grade_yaml.py](../converters/validate_zip_grade_yaml.py).

## Generated outputs

- YAML converters write an exam YAML file and report its question count.
- BBQ converters also write `<stem>-key.txt` and `<stem>_files/` SVG/PNG assets for answer keys and captured visuals.
- The task-CSV converter writes skipped-task messages to stderr and keeps the successful questions in the YAML.
- [yaml_to_exam_docx.py](../converters/yaml_to_exam_docx.py) writes a printable `.docx` document.
- [docx_to_pdf.sh](../converters/docx_to_pdf.sh) exports PDF through LibreOffice and replaces the
  matching PDF in the supplied destination. It does not create an ODT intermediate.
- ZipGrade filtering writes a new YAML only when `-o` is provided; it never edits the source file.
- Generated DOCX files embed the bundled static Atkinson Hyperlegible Next and Mono families,
  plus Noto Sans for Greek notation. A sharing copy can add a removable Mac font-installation note.

## Path rules

- Image paths in YAML are relative to the YAML file. The DOCX builder resolves them against that file's directory.
- Generated media stays beside the YAML in `<stem>_files/` so a YAML file and its images can move together.
- Publish assessment deliverables under `generated/`. Keep build-only YAML and media under
  `intermediate_files/` and disposable scratch scripts under `_temp/`. Use a distinctive
  generated filename for a comparison copy.
- Overwrite policy depends on the command: HTML-to-YAML, YAML-to-DOCX, and filtered-YAML output
  reject existing destinations; shared BBQ YAML writing replaces its output. Assessment builders
  may explicitly remove their prior generated files or media directories before rebuilding.
- Generated DOCX, YAML, ODT, and output directories are ignored by Git. The tracked exception is [../assessment_styles/exam_styles.yaml](../assessment_styles/exam_styles.yaml).


## Document modes and formatting

- YAML `document_type` distinguishes exam, quiz, and handout presentation. Handouts omit grading
  fields and can include supported paper answer blanks.
- Questions store ordered text, image, and table blocks. Image blocks can also retain source
  `html_table` markup for the optional native-table path.
- Paragraph styles and tab geometry are configured by
  [../assessment_styles/exam_styles.yaml](../assessment_styles/exam_styles.yaml).
  Text choices use the measurements documented in [CHOICE_FORMATTING.md](CHOICE_FORMATTING.md).
- Explicit `layout: 2` through `layout: 5` applies the corresponding ordinary choice style to
  text or image choices. Setup images and tables wider than 3 inches center automatically; one
  very wide setup graphic fills the printable width unless comparable diagrams require shared scale.
- Specialized composition builders may additionally save scientific setup snapshots and
  explained answer keys. Keep assessment-specific outputs and regeneration instructions in
  the corresponding notes under [../assessment_styles/](../assessment_styles/).
