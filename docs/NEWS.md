# News

## v26.12 - 2026-12-09

### Highlights

- Generate a fresh, editorial Genetics Final draft from Biology Problems tasks, with its
  booklet, instructor key, editable sharing copy, PDF, and media written directly to `generated/`.
- Add a reusable Fun Points page with Disney matching, a sinister riddle train, mental rotation,
  and procedural puzzles.
- Embed editable Atkinson Hyperlegible Next and Mono faces in generated DOCX exams, with Noto
  Sans used when Greek characters need a fallback.
- Consolidate 45 corrected, searchable past-exam companions under `past-exams/` with consistent
  course-aware names.

## v26.11 - 2026-11-04

### Highlights

- Make DOCX paragraph styles authoritative, so changing a style in LibreOffice preserves the
  intended exam layout.
- Select tabbed answer-choice columns from measured formatted width to keep long responses in
  their actual slots.
- Remove image side spacing and add the [CHOICE_FORMATTING.md](CHOICE_FORMATTING.md) reference
  for editing and troubleshooting layouts.

## v26.09 - 2026-09-21

### Highlights

- Build a quiz or exam from a website task CSV with one generated question per resolved task.
- Keep table drawings, pedigrees, sequence strips, and other matching-prompt images in the YAML-to-DOCX workflow.
- Produce answer keys and consistent question numbering for BBQ, MAT, ORD, and matching blocks.
- Use the same conservative ZipGrade rules for validation and exam-mode candidate acceptance.

### Upgrade notes

- Converter scripts moved under `launchers/` in this release. Current commands use
  `python3 converters/<script>.py`; dedicated assessment recipes are in `builders/`.
- Task-CSV conversion uses the repository [../bbq_settings.yml](../bbq_settings.yml) by default; pass `-s` only when using another settings file.
