#!/usr/bin/env bash
# Run from the repository root, outside the macOS sandbox.
source source_me.sh || exit 1
set -e
paper_size="${1:-letter}"
case "$paper_size" in
  a4|letter) ;;
  *) echo "Usage: bash builders/build_genetics_exam1.sh [letter|a4] (a4 is deprecated)" >&2; exit 2 ;;
esac

mkdir -p generated intermediate_files
build_dir="$(mktemp -d intermediate_files/genetics_exam1.XXXXXX)"
stem="$build_dir/genetics_exam1"
lock_file=intermediate_files/.genetics_exam1.lock
printf 'Working files are in %s\n' "$build_dir"

(
  source ../biology-problems/source_me.sh
  python3 ../biology-problems/problems/inheritance-problems/large_crosses/unique_counts.py \
    --num-genes 4 --save-scenario "${stem}_large_cross.json"
)

# The task CSV references shared input paths. Keep them stable while it draws all four questions.
lockf -k "$lock_file" bash -e -c '
  python3 tools/split_matching_yaml.py -i task_files/matching_sets/genetics_terminology_split.json
  python3 tools/split_matching_yaml.py -i task_files/matching_sets/mendelian_genetics_terms_split.json
  cp -- "${1}_large_cross.json" intermediate_files/
  python3 converters/bbq_tasks_to_exam_yaml.py \
    --exam --title "Exam 1: Genetics (2026) - Draft" \
    -i task_files/genetics_exam1.csv -o "$1.yaml"
' bash "$stem"

python3 converters/validate_zip_grade_yaml.py -i "$stem.yaml"
python3 converters/yaml_to_exam_docx.py --keep-questions-together \
  --paper-size "$paper_size" -i "$stem.yaml" -o "$stem.docx"
bash converters/docx_to_pdf.sh "$stem.docx" "$build_dir" 150
lockf -k "$lock_file" mv -f -- "$stem.docx" "$stem.pdf" "$stem-key.txt" generated/
