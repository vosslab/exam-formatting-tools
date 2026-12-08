#!/usr/bin/env python3
"""Draw every Genetics Quiz 5 question from the Biology Problems task list."""

# Standard Library
import argparse
import pathlib

# Local Repo Modules
import converters.bbq_tasks_to_exam_yaml
import ef_tools.bbq_tasks
import ef_tools.cli_checks


#============================================
def main() -> None:
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('-o', '--output', required=True, type=pathlib.Path)
	args = parser.parse_args()
	output = args.output
	ef_tools.cli_checks.require_extensions(str(output), ('.yaml', '.yml'), 'output')
	media_dir = output.with_name(output.stem + '_files')

	converter = converters.bbq_tasks_to_exam_yaml
	settings = ef_tools.bbq_tasks.load_settings(converter.DEFAULT_SETTINGS_FILE)
	tasks = ef_tools.bbq_tasks.load_tasks('task_files/genetics_quiz5.csv', settings)
	pythonpath = ef_tools.bbq_tasks.build_pythonpath(settings)
	sections, answers, sources, skipped = converter.collect_questions(
		tasks, pythonpath, converter.reject_quiz, str(media_dir))
	if skipped:
		raise ValueError('Quiz 5 requires all BPQ tasks:\n' + '\n'.join(skipped))
	answer_counts = [(answer['type'], len(answer['letters'])) for answer in answers]
	if answer_counts != [('MC', 1), ('MAT', 5)] + [('MC', 1)] * 7 + [('MA', 2)]:
		raise ValueError('Quiz 5 requires a five-prompt matching block in slot 2, '
			'eight single-answer questions, and a two-answer final question')

	quiz = {
		'title': 'Genetics Quiz 5',
		'date': '2026-12-08',
		'document_type': 'quiz',
		'scoring_sections': len(sections),
		'sections': sections,
	}
	converter.write_outputs(quiz, answers, sources, str(output))


if __name__ == '__main__':
	main()
