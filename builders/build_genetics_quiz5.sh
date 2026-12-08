#!/usr/bin/env bash
# Run from the repository root, outside the macOS sandbox.
source source_me.sh || exit 1
set -e

export PATH="${VIRTUAL_ENV:+$VIRTUAL_ENV/bin:}$PATH"
OUTPUT_DIR="${1:-generated}"
mkdir -p _temp
STAGE_DIR="$(mktemp -d _temp/genetics_quiz5.XXXXXX)"
trap 'rm -rf -- "$STAGE_DIR"' EXIT

TMPDIR="$PWD/$STAGE_DIR" python3 builders/make_genetics_quiz5.py -o "$STAGE_DIR/genetics_quiz5.yaml"
python3 converters/validate_zip_grade_yaml.py -i "$STAGE_DIR/genetics_quiz5.yaml"
python3 converters/yaml_to_exam_docx.py -i "$STAGE_DIR/genetics_quiz5.yaml" \
	-o "$STAGE_DIR/genetics_quiz5.docx" --keep-questions-together

# Use the installed assessment fonts in headless LibreOffice.
if [[ -z "${FONTCONFIG_FILE:-}" ]] && command -v brew >/dev/null; then
	BREW_FONT_CONFIG="$(brew --prefix)/etc/fonts/fonts.conf"
	if [[ -r "$BREW_FONT_CONFIG" ]]; then
		export FONTCONFIG_FILE="$BREW_FONT_CONFIG"
	fi
fi
bash converters/docx_to_pdf.sh "$STAGE_DIR/genetics_quiz5.docx" "$STAGE_DIR" 300

mkdir -p "$OUTPUT_DIR"
cp -R -- "$STAGE_DIR/genetics_quiz5_files" "$OUTPUT_DIR/"
mv -f -- "$STAGE_DIR"/genetics_quiz5.{yaml,docx,pdf} "$STAGE_DIR/genetics_quiz5-key.txt" "$OUTPUT_DIR/"
printf 'Wrote Genetics Quiz 5 to %s\n' "$OUTPUT_DIR"
