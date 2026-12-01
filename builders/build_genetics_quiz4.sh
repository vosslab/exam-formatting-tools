#!/usr/bin/env bash
# Run from the repository root. Use a fresh directory for a new draw.
source source_me.sh || exit 1
set -e

export PATH="${VIRTUAL_ENV:+$VIRTUAL_ENV/bin:}$PATH"
OUTPUT_DIR="${1:-generated}"
python3 builders/make_genetics_quiz4.py -o "$OUTPUT_DIR/genetics_quiz4.yaml"
python3 converters/yaml_to_exam_docx.py -i "$OUTPUT_DIR/genetics_quiz4.yaml" \
	-o "$OUTPUT_DIR/genetics_quiz4.docx" --page-break-sections --keep-questions-together
bash converters/docx_to_pdf.sh "$OUTPUT_DIR/genetics_quiz4.docx" "$OUTPUT_DIR" 300
