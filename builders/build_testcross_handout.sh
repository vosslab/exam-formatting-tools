#!/usr/bin/env bash
# Run from the repository root, outside the macOS sandbox.
source source_me.sh || exit 1
set -e

mkdir -p generated intermediate_files
build_dir="$(mktemp -d intermediate_files/testcross_handout.XXXXXX)"
stem="$build_dir/testcross_handout"
printf 'Working files are in %s\n' "$build_dir"

python3 converters/bbq_tasks_to_exam_yaml.py \
	--handout --title 'Fruit Fly Testcross Handout' \
	-i task_files/testcross_handout.csv -o "$stem.yaml"
python3 converters/yaml_to_exam_docx.py -i "$stem.yaml" -o "$stem.docx"
bash converters/docx_to_pdf.sh "$stem.docx" "$build_dir"
lockf -k intermediate_files/.testcross_handout.lock mv -f -- "$stem.docx" "$stem.pdf" "$stem-key.txt" generated/
