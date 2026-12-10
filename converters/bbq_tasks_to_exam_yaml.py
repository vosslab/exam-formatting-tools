#!/usr/bin/env python3
"""Build exam YAML from a website-style bptools task CSV.

Each resolved task contributes one usable question or a complete group.
List-valued aliases create one task per script.
The local settings choose YMATCH for Matching and YWHICH for Which One? MC.
Quiz mode accepts MC, MA, MAT, and ORD of any size; exam mode keeps only
questions that fit a ZipGrade A-E bubble sheet. Drawing tables, RDKit canvases,
and supported MathML equations become PNG assets beside the YAML. The sibling
`<stem>-key.txt` holds the answers.
Tasks whose generator only emits skipped types (NUM, FIB, FIB_PLUS) or never
fits the mode are reported to stderr and left out.

Then run yaml_to_exam_docx.py on the YAML.
"""

# Standard Library
import os
import sys
import pathlib
import argparse
import datetime

# local repo modules
import ef_tools.bbq_parse
import ef_tools.bbq_tasks
import ef_tools.zip_grade
import ef_tools.cli_checks
import ef_tools.question_utils
import ef_tools.exam_yaml_writer
import ef_tools.html_renderer

# repo-root bbq_settings.yml mirrors the website's aliases
DEFAULT_SETTINGS_FILE = os.path.join(
	os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'bbq_settings.yml')


#============================================
def parse_args() -> argparse.Namespace:
	"""Parse command-line arguments."""
	parser = argparse.ArgumentParser(
		description="Generate exam YAML from a list of bptools tasks"
	)
	parser.add_argument(
		'-i', '--input', dest='input_file', required=True,
		help="Task CSV (subject,topic,script,flags,input,notes)"
	)
	parser.add_argument(
		'-s', '--settings', dest='settings_file', default=DEFAULT_SETTINGS_FILE,
		help="bbq_settings.yml with paths and script_aliases "
			"(default: the repo's bbq_settings.yml; the website copy also works)"
	)
	parser.add_argument(
		'-o', '--output', dest='output_file', default=None,
		help="Output YAML exam file. Defaults to <input-stem>.yml in CWD."
	)
	parser.add_argument(
		'-t', '--title', dest='exam_title', default=None,
		help="Exam title (default: Quiz or Exam by mode)"
	)
	parser.add_argument(
		'-p', '--points', dest='total_points', type=float, default=None,
		help="Total points override (default: 0.5 per matching prompt, 1 per MC/MA question)"
	)
	mode_group = parser.add_mutually_exclusive_group()
	mode_group.add_argument(
		'-e', '--exam', dest='mode', action='store_const', const='exam',
		help="Exam mode: keep only ZipGrade A-E compatible questions"
	)
	mode_group.add_argument(
		'--handout', dest='mode', action='store_const', const='handout',
		help='Handout mode: print NUM/FIB/FIB_PLUS with answer blanks.'
	)
	mode_group.add_argument(
		'-q', '--quiz', dest='mode', action='store_const', const='quiz',
		help="Quiz mode: any MC/MA/MAT/ORD question (default)"
	)
	parser.set_defaults(mode='quiz')
	args = parser.parse_args()
	return args


#============================================
def reject_quiz(question: dict) -> str:
	"""Quiz mode: every parsed question is printable."""
	return ''


#============================================
def reject_exam(question: dict) -> str:
	"""Exam mode: the ZipGrade A-E rules decide; '' means usable."""
	severity, _rule_id, message = ef_tools.zip_grade.classify_question(question)
	if severity is ef_tools.zip_grade.Severity.OK:
		return ''
	return message


#============================================
def chapter_label(topic: str) -> str:
	"""Format CSV topics, giving numbered headings an explicit Topic prefix."""
	label = topic.replace('_', ' ')
	if label.partition('. ')[0].isdigit():
		label = 'Topic ' + label
	return label[:1].upper() + label[1:]


#============================================
def collect_questions(tasks: list, pythonpath: str, reject_fn: object, media_dir: str,
		handout: bool = False) -> tuple:
	"""Generate single questions or shared-setup groups in task order.

	Returns:
		(sections, answers, sources, skipped): exam YAML sections grouped by
		topic, plus parallel answer and source lists, plus skip reasons.
	"""
	sections = []
	answers = []
	sources = []
	skipped = []
	current_topic = None
	with ef_tools.html_renderer.HtmlRenderer() as renderer:
		for index, task in enumerate(tasks, start=1):
			print(f"[{index}/{len(tasks)}] {task['label']}", file=sys.stderr)
			group_size = task.get('group_size')
			is_chain = task.get('generator_format') == 'chain'
			if is_chain:
				chain = ef_tools.bbq_tasks.generate_chain(task, pythonpath)
				base_url = pathlib.Path(task['script']).parent.as_uri() + '/'
				chain_code, setup_record, records = ef_tools.bbq_parse.parse_chain(
					chain, task['label'], reject_fn, renderer, base_url)
			elif group_size:
				records = ef_tools.bbq_tasks.generate_group(
					task, pythonpath, reject_fn, renderer, handout=handout)
			else:
				kwargs = {'handout': True} if handout else {}
				record, reason = ef_tools.bbq_tasks.generate_question(
					task, pythonpath, reject_fn, math_renderer=renderer, **kwargs)
				if record is None:
					skipped.append(reason)
					continue
				records = [record]
			for part_number, record in enumerate(records, start=1):
				question = record['question']
				for field in ('choice_font', 'layout'):
					if field in task:
						question[field] = task[field]
				try:
					ef_tools.bbq_parse.render_record_tables(
						record, renderer, media_dir, record['answer']['code'])
				except (OSError, ValueError, RuntimeError) as exc:
					if not is_chain:
						raise
					raise ValueError(f"{task['label']}: part {part_number}: {exc}") from exc
			setup = []
			if is_chain:
				try:
					ef_tools.bbq_parse.render_record_tables(
						setup_record, renderer, media_dir, f'{chain_code}_setup')
				except (OSError, ValueError, RuntimeError) as exc:
					raise ValueError(f"{task['label']}: setup: {exc}") from exc
				setup = setup_record['question']['statement']
			elif group_size:
				first = records[0]['question']
				setup, stem = first['statement'][:-1], first['statement'][-1:]
				if not setup or 'image' not in setup[-1] or not stem[0].get('text'):
					raise ValueError(f"{task['label']}: group setup must end with a visual before the first stem")
				first['statement'] = stem
			if task.get('data_table_images'):
				statement = setup or records[0]['question']['statement']
				images = [block for block in statement if 'image' in block]
				for position in task['data_table_images']:
					if position > len(images):
						raise ValueError(f"{task['label']}: data table image {position} is missing")
					images[position - 1]['data_table'] = True
			new_topic = task['topic'] != current_topic
			if new_topic or not sections or setup or 'setup' in sections[-1]:
				section = {'questions': []}
				if new_topic and task['topic']:
					section['chapter'] = chapter_label(task['topic'])
				sections.append(section)
				current_topic = task['topic']
			if setup:
				start = ef_tools.question_utils.count_total_questions(sections) + 1
				stop = start + sum(ef_tools.question_utils.question_span(r['question']) for r in records) - 1
				sections[-1]['setup'] = [{'text': f'<strong>Questions {start}&ndash;{stop}</strong>'}, *setup]
			for record in records:
				sections[-1]['questions'].append(record['question'])
				answers.append(record['answer'])
				sources.append(task['label'])
	return sections, answers, sources, skipped


#============================================
def write_outputs(exam_dict: dict, answers: list, sources: list, output_file: str) -> None:
	"""Write the exam YAML and its sibling answer key."""
	ef_tools.exam_yaml_writer.write_exam_yaml(exam_dict, output_file)
	questions = []
	for section in exam_dict['sections']:
		questions.extend(section['questions'])
	key_text = ef_tools.bbq_parse.format_answer_key(questions, answers, sources)
	key_path = os.path.splitext(output_file)[0] + '-key.txt'
	with open(key_path, 'w') as handle:
		handle.write(key_text)


#============================================
def main() -> None:
	"""Main entry point."""
	args = parse_args()
	ef_tools.cli_checks.require_extensions(args.input_file, ('.csv',), 'input')
	output_file = args.output_file
	if output_file is None:
		output_file = ef_tools.cli_checks.default_output_path(args.input_file, '.yml')
	ef_tools.cli_checks.require_extensions(output_file, ('.yml', '.yaml'), 'output')
	if args.mode == 'exam':
		reject_fn = reject_exam
		default_title = 'Exam'
	elif args.mode == 'handout':
		reject_fn = reject_quiz
		default_title = 'Handout'
	else:
		reject_fn = reject_quiz
		default_title = 'Quiz'
	title = args.exam_title if args.exam_title is not None else default_title

	settings = ef_tools.bbq_tasks.load_settings(args.settings_file)
	tasks = ef_tools.bbq_tasks.load_tasks(args.input_file, settings)
	pythonpath = ef_tools.bbq_tasks.build_pythonpath(settings)
	stem = os.path.splitext(os.path.basename(output_file))[0]
	media_dir = os.path.join(os.path.dirname(os.path.abspath(output_file)), f"{stem}_files")

	sections, answers, sources, skipped = collect_questions(
		tasks, pythonpath, reject_fn, media_dir, handout=args.mode == 'handout')
	if not answers:
		raise ValueError(f"no usable questions from {len(tasks)} tasks")
	exam_dict = {
		'title': title,
		'date': datetime.date.today().isoformat(),
		'sections': sections,
	}
	if args.mode == 'handout':
		exam_dict['document_type'] = 'handout'
	if args.total_points is not None:
		exam_dict['total_points'] = args.total_points
	write_outputs(exam_dict, answers, sources, output_file)

	for reason in skipped:
		print(f"SKIPPED {reason}", file=sys.stderr)
	question_count = ef_tools.question_utils.count_total_questions(sections)
	print(f"Exam YAML written to {output_file} "
		f"({question_count} questions, {len(skipped)} tasks skipped)")


#============================================
if __name__ == '__main__':
	main()
