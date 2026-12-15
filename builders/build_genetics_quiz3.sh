#!/usr/bin/env bash
# Run from the repository root, outside the macOS sandbox.
source source_me.sh || exit 1
set -e

mkdir -p generated intermediate_files
build_dir="$(mktemp -d intermediate_files/genetics_quiz3.XXXXXX)"
stem="$build_dir/genetics_quiz3"
printf 'Working files are in %s\n' "$build_dir"

python3 builders/make_genetics_quiz3.py -o "$stem.yaml"
python3 converters/yaml_to_exam_docx.py --page-break-sections --keep-questions-together \
	-i "$stem.yaml" -o "$stem.docx"
bash converters/docx_to_pdf.sh "$stem.docx" "$build_dir" 300
lockf -k intermediate_files/.genetics_quiz3.lock bash -e -c '
	for artifact in generated/genetics_quiz3{.docx,.pdf,-key.txt}; do
		if [[ -e "$artifact" ]]; then
			printf "Existing quiz artifact: %s\n" "$artifact" >&2
			exit 1
		fi
	done
	mv -- "$1.docx" "$1.pdf" "$1-key.txt" generated/
' bash "$stem"
