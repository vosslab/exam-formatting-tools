#!/usr/bin/env bash
# Copy to build_<assessment>.sh; replace assessment_name and the title below.
# Run from the repository root, outside the macOS sandbox.
source source_me.sh || exit 1
set -e

mkdir -p generated intermediate_files
build_dir="$(mktemp -d intermediate_files/assessment_name.XXXXXX)"
stem="$build_dir/assessment_name"
printf 'Working files are in %s\n' "$build_dir"

# If needed, regenerate matching splits before drawing questions:
# python3 tools/split_matching_yaml.py -i task_files/matching_sets/assessment_name_split.json

# Select --quiz, --exam, or --handout for the assessment.
python3 converters/bbq_tasks_to_exam_yaml.py \
  --quiz --title 'Assessment title' \
  -i task_files/assessment_name.csv -o "$stem.yaml"

# For a ZipGrade exam, validate before formatting:
# python3 converters/validate_zip_grade_yaml.py -i "$stem.yaml"

python3 converters/yaml_to_exam_docx.py -i "$stem.yaml" -o "$stem.docx"
bash converters/docx_to_pdf.sh "$stem.docx" "$build_dir"
lockf -k intermediate_files/.assessment_name.lock mv -f -- \
  "$stem.docx" "$stem.pdf" "$stem-key.txt" generated/
