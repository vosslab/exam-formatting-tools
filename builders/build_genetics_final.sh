#!/usr/bin/env bash
# Run from the repository root, outside the macOS sandbox.
source source_me.sh || exit 1
set -e

mkdir -p generated _temp
stage_dir="$(mktemp -d _temp/genetics_final.XXXXXX)"
trap 'rm -rf -- "$stage_dir"' EXIT
export TMPDIR="$PWD/$stage_dir"
stem=genetics_final_draft

# Exam mode screens individual questions for A-E. The editorial draft
# intentionally exceeds the 100-row limit for a finished ZipGrade form.
python3 converters/bbq_tasks_to_exam_yaml.py --exam \
	--title 'Genetics Final - Review Draft' \
	-i task_files/genetics_final.csv -o "$stage_dir/$stem.yaml"
python3 converters/yaml_to_exam_docx.py --keep-questions-together --paper-size letter \
	-i "$stage_dir/$stem.yaml" -o "$stage_dir/$stem.docx"
python3 builders/add_exam_fun_points_page.py "$stage_dir/$stem.docx" "$stage_dir/$stem-key.txt"
python3 converters/make_editable_exam_copy.py "$stage_dir/$stem.docx" "$stage_dir/${stem}_editable.docx"
bash converters/docx_to_pdf.sh "$stage_dir/$stem.docx" "$stage_dir" 300

if [[ -d "generated/${stem}_files" ]]; then
	mv "generated/${stem}_files" "$stage_dir/previous_media"
fi
mv "$stage_dir/${stem}_files" generated/
mv -f "$stage_dir/$stem".{yaml,docx,pdf} "$stage_dir/$stem-key.txt" generated/
mv -f "$stage_dir/${stem}_editable.docx" generated/
