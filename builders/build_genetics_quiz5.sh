#!/usr/bin/env bash
# Run from the repository root, outside the macOS sandbox.
source source_me.sh || exit 1
set -e

export PATH="${VIRTUAL_ENV:+$VIRTUAL_ENV/bin:}$PATH"
output_dir="${1:-generated}"

mkdir -p "$output_dir" intermediate_files
build_dir="$(mktemp -d intermediate_files/genetics_quiz5.XXXXXX)"
stem="$build_dir/genetics_quiz5"
printf 'Working files are in %s\n' "$build_dir"

TMPDIR="$PWD/$build_dir" python3 builders/make_genetics_quiz5.py -o "$stem.yaml"
python3 converters/yaml_to_exam_docx.py --keep-questions-together -i "$stem.yaml" -o "$stem.docx"
bash converters/docx_to_pdf.sh "$stem.docx" "$build_dir" 300
lockf -k intermediate_files/.genetics_quiz5.lock mv -f -- \
	"$stem.docx" "$stem.pdf" "$stem-key.txt" "$output_dir/"
printf 'Wrote Genetics Quiz 5 to %s\n' "$output_dir"
