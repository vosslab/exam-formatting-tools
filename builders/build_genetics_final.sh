#!/usr/bin/env bash
# Run from the repository root, outside the macOS sandbox.
source source_me.sh || exit 1
set -e

mkdir -p generated
stem=generated/genetics_final
rm -rf -- "${stem}_files"

# Exam mode screens individual questions for A-E. The editorial draft
# intentionally exceeds the 100-row limit for a finished ZipGrade form.
python3 converters/bbq_tasks_to_exam_yaml.py --exam \
	--title 'Genetics Final - Review Draft' \
	-i task_files/genetics_final.csv -o "$stem.yaml"
rm -f -- "$stem.docx"
python3 converters/yaml_to_exam_docx.py --keep-questions-together --paper-size letter \
	--table-font-report "$stem-table-fonts.csv" -i "$stem.yaml" -o "$stem.docx"
python3 builders/add_exam_fun_points_page.py "$stem.docx" "$stem-key.txt"
python3 converters/make_editable_exam_copy.py "$stem.docx" "${stem}_sharable.docx"
bash converters/docx_to_pdf.sh "$stem.docx" generated 300
