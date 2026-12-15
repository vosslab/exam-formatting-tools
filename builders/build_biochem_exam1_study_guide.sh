#!/usr/bin/env bash
# Run from the repository root, outside the macOS sandbox.
source source_me.sh || exit 1
set -e

mkdir -p generated intermediate_files
build_dir="$(mktemp -d intermediate_files/biochem_exam1_study_guide.XXXXXX)"
stem="$build_dir/biochem_exam1_study_guide"
printf 'Working files are in %s\n' "$build_dir"

python3 converters/bbq_tasks_to_exam_yaml.py \
	--quiz --title 'Biochem Exam 1 Study Guide (2026)' \
	-i task_files/biochem_exam1.csv -o "$stem.yaml"
python3 converters/yaml_to_exam_docx.py -i "$stem.yaml" -o "$stem.docx"
bash converters/docx_to_pdf.sh "$stem.docx" "$build_dir"
lockf -k intermediate_files/.biochem_exam1_study_guide.lock mv -f -- "$stem.docx" "$stem.pdf" "$stem-key.txt" generated/
