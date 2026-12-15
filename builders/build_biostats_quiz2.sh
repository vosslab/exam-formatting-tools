#!/usr/bin/env bash
# Run from the repository root, outside the macOS sandbox.
source source_me.sh || exit 1
set -e

mkdir -p generated intermediate_files
build_dir="$(mktemp -d intermediate_files/biostats_quiz2.XXXXXX)"
stem="$build_dir/biostats_quiz2"
printf 'Working files are in %s\n' "$build_dir"

python3 tools/split_matching_yaml.py -i task_files/matching_sets/hypothesis_testing_terms_split.json
python3 converters/bbq_tasks_to_exam_yaml.py \
	--quiz --title 'BIOL 318/418 Quiz 2' \
	-i task_files/biostats_quiz2.csv -o "$stem.yaml"
python3 converters/yaml_to_exam_docx.py --page-break-sections -i "$stem.yaml" -o "$stem.docx"
bash converters/docx_to_pdf.sh "$stem.docx" "$build_dir"
lockf -k intermediate_files/.biostats_quiz2.lock mv -f -- "$stem.docx" "$stem.pdf" "$stem-key.txt" generated/
