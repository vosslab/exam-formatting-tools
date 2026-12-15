#!/usr/bin/env python3
"""Append a fresh Fun Points page and its answers to a generated exam."""

import argparse
from pathlib import Path

import docx
import docx.enum.text
import docx.enum.style
import docx.oxml
import docx.oxml.ns
from docx.shared import Inches, Pt

import ef_tools.bbq_parse
import ef_tools.bbq_tasks
import ef_tools.docx_choice_builder
import ef_tools.docx_builder
import ef_tools.docx_images
import ef_tools.svg_media

DISNEY_MATCH_COUNT = 10
DISNEY_REQUIRED_CORRECT = 8


def generate_record(script: str, arguments: list, pythonpath: str) -> dict:
	"""Use the same BPQ generation and parsing path as the exam questions."""
	task = {'script': script, 'args': arguments, 'label': Path(script).stem}
	line = ef_tools.bbq_tasks.generate_candidate(task, pythonpath)
	record = ef_tools.bbq_parse.parse_bbq_line(line, handout=True)
	return record


def add_paragraph(document: docx.Document, text: str) -> object:
	paragraph = document.add_paragraph()
	paragraph.paragraph_format.space_after = Pt(3)
	for index, line in enumerate(text.split('\n')):
		if index:
			paragraph.add_run().add_break()
		ef_tools.docx_builder.add_rich_text_runs(paragraph, line)
	for run in paragraph.runs:
		run.font.size = Pt(9)
	return paragraph


def add_bonus_heading(document: docx.Document, number: int, text: str) -> object:
	paragraph = ef_tools.docx_builder.add_rich_text_paragraphs(
		document, 'Normal', text, prefix=f'{number}. ', boxed_prefix=True)
	paragraph.paragraph_format.space_after = Pt(3)
	for run in paragraph.runs[1:]:
		run.bold = True
		run.font.size = Pt(9)
	return paragraph


def format_fun_points_notice(document: docx.Document, paragraph: object) -> None:
	"""Make the bonus disclaimer prominent through one editable paragraph style."""
	name = 'Fun Points Notice'
	if name not in document.styles:
		style = document.styles.add_style(name, docx.enum.style.WD_STYLE_TYPE.PARAGRAPH)
		style.base_style = document.styles['Normal']
		style.font.size = Pt(11)
		style.font.color.rgb = docx.shared.RGBColor.from_string('FFFFFF')
		style.paragraph_format.keep_together = True
		properties = style.element.get_or_add_pPr()
		borders = docx.oxml.OxmlElement('w:pBdr')
		for side in ('top', 'left', 'bottom', 'right'):
			border = docx.oxml.OxmlElement('w:' + side)
			for key, value in {'val': 'single', 'sz': '8', 'color': '000000'}.items():
				border.set(docx.oxml.ns.qn('w:' + key), value)
			borders.append(border)
		properties.append(borders)
		shading = docx.oxml.OxmlElement('w:shd')
		shading.set(docx.oxml.ns.qn('w:fill'), '000000')
		properties.append(shading)
	style = document.styles[name]
	style.paragraph_format.space_before = Pt(3)
	style.paragraph_format.space_after = Pt(4)
	style.paragraph_format.line_spacing = 1.0
	for border in style.element.xpath('./w:pPr/w:pBdr/*'):
		border.set(docx.oxml.ns.qn('w:space'), '3')
	paragraph.style = style
	paragraph.paragraph_format.space_after = None
	for run in paragraph.runs:
		run.font.size = None
		run.font.color.rgb = None


def add_generated_question(document: docx.Document, number: int, heading: str, record: dict,
		media_dir: Path) -> None:
	"""Print a BPQ bonus item with an answer blank and native SVG artwork."""
	add_bonus_heading(document, number, heading)
	ef_tools.bbq_parse.render_record_tables(
		record, None, str(media_dir), f"fun_{record['answer']['code']}")
	choices = record['question'].get('choices', [])
	image_choices = bool(choices) and all(isinstance(c, dict) and c.get('image') for c in choices)
	for block in record['question']['statement']:
		if 'text' in block:
			add_paragraph(document, block['text'])
		elif 'image' in block:
			paragraph = document.add_paragraph()
			paragraph.paragraph_format.space_after = Pt(2)
			paragraph.alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.CENTER
			image_path = media_dir.parent / block['image']
			width = 1.49
			if not image_choices:
				pixels = ef_tools.docx_images.image_pixel_size(str(image_path))[0]
				dpi = ef_tools.docx_images.drawing_resolution(str(image_path), default_dpi=96)
				width = min(6.5, pixels / dpi)
			ef_tools.docx_images.add_picture(paragraph.add_run(), str(image_path), width=Inches(width))
	if image_choices:
		resolved = [dict(c, image=str(media_dir.parent / c['image'])) for c in choices]
		ef_tools.docx_choice_builder.add_image_choices_tabbed(
			document, resolved, ef_tools.docx_images.FitSizer(1.49), columns=4)
	if record['answer']['type'] == 'MC':
		add_paragraph(document, 'Answer (A-D): ______')


def add_riddle(document: docx.Document, record: dict, media_dir: Path) -> None:
	"""Resolve the generated riddle artwork and add it to the exam."""
	ef_tools.bbq_parse.render_record_tables(
		record, None, str(media_dir), f"fun_{record['answer']['code']}")
	image, = [block['image'] for block in record['question']['statement'] if 'image' in block]
	add_riddle_layout(document, media_dir.parent / image)


def add_riddle_layout(document: docx.Document, path: Path) -> None:
	"""Print the full-width riddle with an editable answer line under the bubble."""
	heading = add_bonus_heading(document, 2, 'Solve the Riddle. The answer is a single word.')
	heading.paragraph_format.keep_with_next = True
	section = document.sections[-1]
	printable_width = section.page_width - section.left_margin - section.right_margin
	artwork = document.add_paragraph()
	artwork.paragraph_format.space_after = Pt(0)
	artwork.paragraph_format.keep_with_next = True
	ef_tools.docx_images.add_picture(artwork.add_run(), str(path), width=printable_width)
	root = ef_tools.svg_media.svg_root(path.read_bytes())
	text = root.find('.//*[@id="riddle-text"]')[0]
	viewbox_width = float(root.get('viewBox').split()[2])
	answer = add_paragraph(document, 'Single word answer: ' + '_' * 42)
	answer.paragraph_format.left_indent = round(printable_width * float(text.get('x')) / viewbox_width)


def fun_points_matching_style(document: docx.Document) -> str:
	"""Use the exam's matching line spacing at the bonus page's text size."""
	name = 'Fun Points Matching Prompt'
	if name not in document.styles:
		style = document.styles.add_style(name, docx.enum.style.WD_STYLE_TYPE.PARAGRAPH)
		style.base_style = document.styles['Matching Prompt']
		style.font.size = Pt(9)
		style.paragraph_format.space_before = Pt(0)
		style.paragraph_format.space_after = Pt(1)
	return name


def add_disney_matching(document: docx.Document, record: dict) -> list:
	"""Print the Disney titles as choices and return their letters in clue order."""
	question = record['question']
	titles = question['choices_list']
	clues = question['prompts_list']
	add_bonus_heading(document, 1, 'Match the plot clues to the Disney and Pixar movies. '
		f'Get at least {DISNEY_REQUIRED_CORRECT} of {DISNEY_MATCH_COUNT} correct for the point.')
	ef_tools.docx_choice_builder.add_choices_paragraph(document, titles, 2, 2)
	style = fun_points_matching_style(document)
	for number, clue in enumerate(clues, 1):
		ef_tools.docx_builder.add_rich_text_paragraphs(document, style, clue, prefix=f'______ {number}. ')
	return record['answer']['letters']


def format_disney_key(letters: list[str]) -> str:
	matches = ', '.join(f'{number}={letter}' for number, letter in enumerate(letters, 1))
	return f'1. Disney matching (at least {DISNEY_REQUIRED_CORRECT} of {DISNEY_MATCH_COUNT}): {matches}\n'


def add_rotation_row(document: docx.Document, paths: list[Path]) -> None:
	"""Use centered tabs for five pictures and the arrow, with aligned choice labels."""
	section = document.sections[-1]
	printable_width = section.page_width - section.left_margin - section.right_margin
	arrow_width = Inches(0.38)
	cell_width = (printable_width - arrow_width) // 5
	sizes = [ef_tools.docx_images.image_pixel_size(path) for path in paths]
	scale = min((cell_width - Inches(0.18)) / max(w for w, _ in sizes),
		Inches(0.88) / max(h for _, h in sizes))
	style = document.styles.add_style('Mental Rotation Choices', docx.enum.style.WD_STYLE_TYPE.PARAGRAPH)
	style.base_style = document.styles['Choices 5']
	formatting = style.paragraph_format
	formatting.left_indent = formatting.first_line_indent = Pt(0)
	tabs = formatting.tab_stops
	alignment = docx.enum.text.WD_TAB_ALIGNMENT
	for stop in style.base_style.paragraph_format.tab_stops:
		tabs.add_tab_stop(stop.position, alignment.CLEAR)
	stops = [cell_width // 2, cell_width + arrow_width // 2]
	stops.extend(arrow_width + (2 * index + 1) * cell_width // 2 for index in range(1, 5))
	for stop in stops:
		tabs.add_tab_stop(stop, alignment.CENTER)

	images = document.add_paragraph(style=style)
	images.paragraph_format.keep_with_next = True
	labels = document.add_paragraph(style=style)
	for index, (path, (width, _height)) in enumerate(zip(paths, sizes, strict=True)):
		if index == 1:
			arrow = images.add_run('\t\u2192')
			arrow.font.size = Pt(15)
			rise = docx.oxml.OxmlElement('w:position')
			height_pt = max(h for _, h in sizes) * scale / Pt(1)
			rise.set(docx.oxml.ns.qn('w:val'), str(round(height_pt - 10)))
			arrow._r.get_or_add_rPr().append(rise)
			labels.add_run('\t')
		images.add_run('\t')
		ef_tools.docx_images.add_picture(images.add_run(), str(path), width=round(width * scale))
		label = 'Target' if index == 0 else f'({chr(ord("A") + index - 1)})'
		labels.add_run('\t' + label).bold = True


def add_mental_rotation(document: docx.Document, record: dict, media_dir: Path) -> None:
	"""Print the directions and circleable choices together."""
	ef_tools.bbq_parse.render_record_tables(
		record, None, str(media_dir), f"fun_{record['answer']['code']}")
	question = record['question']
	add_bonus_heading(document, 3, 'Mental rotation.').paragraph_format.keep_with_next = True
	target, = [block['image'] for block in question['statement'] if 'image' in block]
	for block in question['statement']:
		if 'text' in block:
			add_paragraph(document, block['text'] + ' Circle your answer.').paragraph_format.keep_with_next = True
	paths = [media_dir.parent / target]
	paths.extend(media_dir.parent / choice['image'] for choice in question['choices'])
	add_rotation_row(document, paths)


def main() -> None:
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('document', type=Path)
	parser.add_argument('key', type=Path)
	args = parser.parse_args()

	settings = ef_tools.bbq_tasks.load_settings('bbq_settings.yml')
	paths = ef_tools.bbq_tasks.resolve_alias_map(settings['paths'])
	pythonpath = ef_tools.bbq_tasks.build_pythonpath(settings)
	record = generate_record(paths['bp_match'] + '/yaml_match_to_bbq.py',
		['-c', str(DISNEY_MATCH_COUNT), '-y', paths['bp_match'] + '/bonus_content/disney_movies.yml'],
		pythonpath)
	bonus_root = paths['bp_root'] + '/bonus-problems/'
	riddle = generate_record(bonus_root + 'riddles.py', [], pythonpath)
	rotation = generate_record(bonus_root + 'mental_rotation.py', [], pythonpath)
	procedural = generate_record(bonus_root + 'procedural_puzzles.py', [], pythonpath)

	document = docx.Document(args.document)
	heading = document.add_paragraph('Fun Points (1 point each; maximum 1 point; you may answer all)')
	heading.style = document.styles['Chapter Heading']
	heading.paragraph_format.page_break_before = True
	notice = add_paragraph(document, 'The section is only worth a MAXIMUM of 1 point. If you get all questions '
		'correct, you get 1 point. If you get one question correct, you get 1 point. There is no '
		'penalty for answering a question wrong. It is supposed to be fun, so do not let it take '
		'away time or mental power from answering questions on the rest of the exam that counts.')
	format_fun_points_notice(document, notice)

	disney_letters = add_disney_matching(document, record)

	media_dir = args.document.parent / (args.document.stem + '_files')
	add_riddle(document, riddle, media_dir)
	add_mental_rotation(document, rotation, media_dir)
	add_generated_question(document, 4, 'Procedural puzzle.', procedural, media_dir)
	document.save(args.document)

	with args.key.open('a') as handle:
		handle.write('\nFun Points (maximum 1 point)\n')
		handle.write(format_disney_key(disney_letters))
		handle.write(f"2. {riddle['answer']['answer_text']}\n")
		handle.write(f"3. Object {rotation['answer']['letters'][0]}\n")
		handle.write(f"4. {float(procedural['answer']['answer_text']):g}\n")


if __name__ == '__main__':
	main()
