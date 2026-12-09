#!/usr/bin/env python3
"""Append a fresh Fun Points page and its answers to a generated exam."""

import argparse
from pathlib import Path

import docx
from docx.shared import Inches, Pt

import ef_tools.bbq_parse
import ef_tools.bbq_tasks
import ef_tools.docx_builder
import ef_tools.docx_images


def generate_record(script: str, arguments: list, pythonpath: str) -> dict:
	"""Use the same BPQ generation and parsing path as the exam questions."""
	task = {'script': script, 'args': arguments, 'label': Path(script).stem}
	line = ef_tools.bbq_tasks.generate_candidate(task, pythonpath)
	record = ef_tools.bbq_parse.parse_bbq_line(line, handout=True)
	return record


def add_paragraph(document: docx.Document, text: str, bold: bool = False) -> None:
	paragraph = document.add_paragraph()
	paragraph.paragraph_format.space_after = Pt(3)
	for index, line in enumerate(text.split('\n')):
		if index:
			paragraph.add_run().add_break()
		ef_tools.docx_builder.add_rich_text_runs(paragraph, line)
	for run in paragraph.runs:
		if bold:
			run.bold = True
		run.font.size = Pt(9)


def add_generated_question(document: docx.Document, heading: str, record: dict,
		media_dir: Path) -> None:
	"""Print a BPQ bonus item with an answer blank and native SVG artwork."""
	add_paragraph(document, heading, True)
	ef_tools.bbq_parse.render_record_tables(
		record, None, str(media_dir), f"fun_{record['answer']['code']}")
	for block in record['question']['statement']:
		if 'text' in block:
			add_paragraph(document, block['text'])
		elif 'image' in block:
			paragraph = document.add_paragraph()
			paragraph.paragraph_format.space_after = Pt(2)
			image_path = media_dir.parent / block['image']
			ef_tools.docx_images.add_picture(
				paragraph.add_run(), str(image_path), width=Inches(6.5))
	if record['answer']['type'] == 'MC':
		add_paragraph(document, 'Answer (A-D): ______')


def main() -> None:
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('document', type=Path)
	parser.add_argument('key', type=Path)
	args = parser.parse_args()

	settings = ef_tools.bbq_tasks.load_settings('bbq_settings.yml')
	paths = ef_tools.bbq_tasks.resolve_alias_map(settings['paths'])
	pythonpath = ef_tools.bbq_tasks.build_pythonpath(settings)
	record = generate_record(paths['bp_match'] + '/yaml_match_to_bbq.py',
		['-c', '4', '-y', paths['bp_match'] + '/bonus_content/disney_movies.yml'], pythonpath)
	question = record['question']
	bonus_root = paths['bp_root'] + '/bonus-problems/'
	riddle = generate_record(bonus_root + 'riddles.py', [], pythonpath)
	rotation = generate_record(bonus_root + 'mental_rotation.py', [], pythonpath)
	procedural = generate_record(bonus_root + 'procedural_puzzles.py', [], pythonpath)

	document = docx.Document(args.document)
	heading = document.add_paragraph('Fun Points (1 point each; maximum 1 point; you may answer all)')
	heading.style = document.styles['Chapter Heading']
	heading.paragraph_format.page_break_before = True
	add_paragraph(document, 'The section is only worth a MAXIMUM of 1 point. If you get all questions '
		'correct, you get 1 point. If you get one question correct, you get 1 point. There is no '
		'penalty for answering a question wrong. It is supposed to be fun, so do not let it take '
		'away time or mental power from answering questions on the rest of the exam that counts.')

	add_paragraph(document, '1. Match the Disney and Pixar movies to the plot clues. '
		'Get at least three of four correct for the point.', True)
	for index, choice in enumerate(question['choices_list']):
		add_paragraph(document, f"({chr(65 + index)}) {choice}")
	for index, prompt in enumerate(question['prompts_list']):
		paragraph = document.add_paragraph()
		paragraph.paragraph_format.space_after = Pt(1)
		paragraph.add_run(f'_____ {index + 1}. ').font.size = Pt(9)
		ef_tools.docx_builder.add_rich_text_runs(paragraph, prompt)

	media_dir = args.document.parent / (args.document.stem + '_files')
	add_generated_question(document, '2. Solve the riddle.', riddle, media_dir)
	add_generated_question(document, '3. Mental rotation.', rotation, media_dir)
	add_generated_question(document, '4. Procedural puzzle.', procedural, media_dir)
	document.save(args.document)

	with args.key.open('a') as handle:
		handle.write('\nFun Points (maximum 1 point)\n')
		handle.write('1. Disney matching (at least 3 of 4): '
			+ ', '.join(f'{index + 1}={letter}' for index, letter
				in enumerate(record['answer']['letters'])) + '\n')
		handle.write(f"2. {riddle['answer']['answer_text']}\n")
		handle.write(f"3. Object {rotation['answer']['letters'][0]}\n")
		handle.write(f"4. {float(procedural['answer']['answer_text']):g}\n")


if __name__ == '__main__':
	main()
