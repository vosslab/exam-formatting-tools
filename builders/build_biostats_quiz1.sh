#!/usr/bin/env bash
# Run from the repository root, outside the macOS sandbox.
source source_me.sh || exit 1
set -e

mkdir -p generated intermediate_files
build_dir="$(mktemp -d intermediate_files/biostats_quiz1.XXXXXX)"
stem="$build_dir/biostats_quiz1"
printf 'Working files are in %s\n' "$build_dir"

python3 converters/bbq_tasks_to_exam_yaml.py \
	--quiz --title 'BIOL 318/418 Quiz 1' --points 9.5 \
	-i task_files/biostats_quiz1.csv -o "$stem.yaml"
python3 converters/yaml_to_exam_docx.py --page-break-sections -i "$stem.yaml" -o "$stem.docx"
bash converters/docx_to_pdf.sh "$stem.docx" "$build_dir"
lockf -k intermediate_files/.biostats_quiz1.lock mv -f -- "$stem.docx" "$stem.pdf" "$stem-key.txt" generated/
