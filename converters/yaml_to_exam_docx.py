#!/usr/bin/env python3
"""Generate a styled DOCX exam document from structured YAML input.

Uses python-docx to create a Word document with exam styles, auto-numbering,
bold choice prefixes, images, tables, and page headers. Reads the YAML exam
format (see assessment_styles/YAML_EXAM_FORMAT.md) and styles from assessment_styles/exam_styles.yaml.
"""

# Standard Library
import os
import sys
import argparse
import pathlib

# Pip Modules
import yaml
import docx
import docx.shared
import docx.enum.text
import docx.enum.table
import lxml.html

# Local Repo Modules
import ef_tools.choice_measurement
import ef_tools.layout
import ef_tools.zip_grade
import ef_tools.text_utils
import ef_tools.cli_checks
import ef_tools.style_loader
import ef_tools.exam_defaults
import ef_tools.question_utils
import ef_tools.docx_images
import ef_tools.docx_builder
import ef_tools.docx_fonts
import ef_tools.docx_duplex
import ef_tools.docx_choice_builder
import ef_tools.docx_table_builder
import ef_tools.statement_content
import ef_tools.compact
import ef_tools.bbq_parse
import ef_tools.table_fonts


#============================================
def parse_args() -> argparse.Namespace:
	"""Parse command-line arguments.

	Returns:
		Parsed argument namespace.
	"""
	parser = argparse.ArgumentParser(
		description="Generate a styled DOCX exam document from YAML input"
	)
	parser.add_argument(
		'-i', '--input', dest='input_file', required=True,
		help="Input YAML file with exam data"
	)
	parser.add_argument(
		'-o', '--output', dest='output_file', default=None,
		help="Output DOCX file path. Defaults to <input-stem>.docx in CWD."
	)
	parser.add_argument(
		'-z', '--zip-grade', dest='zip_grade', action='store_true',
		help="ZipGrade mode: exclude nonconforming questions from DOCX output."
	)
	parser.add_argument(
		'--native-tables', dest='native_tables', action='store_true',
		help="Render preserved HTML tables as native Word tables when supported."
	)
	parser.add_argument('--table-font-report', metavar='CSV',
		help='Write printed font sizes for captured HTML tables.')
	parser.add_argument(
		'-k', '--keep-questions-together', dest='keep_questions_together', action='store_true',
		help="Keep each question's stem, figures, and answers together when they fit on a page."
	)
	parser.add_argument(
		'-b', '--page-break-sections', dest='page_break_sections', action='store_true',
		help="Start each section after the first on a new page."
	)
	parser.add_argument(
		'--duplex-cut', action='store_true',
		help='For handouts with two questions per section, put one on each side of a center cut guide.'
	)
	parser.add_argument(
		'--paper-size', dest='paper_size', choices=('letter', 'a4'), default='letter',
		help='Paper size. US Letter is the default. A4 is deprecated.'
	)
	compact_group = parser.add_mutually_exclusive_group()
	compact_group.add_argument('--compact', dest='compact', action='store_true',
		help='Use compact paper formatting (default).')
	compact_group.add_argument('--no-compact', dest='compact', action='store_false',
		help='Keep recognized supporting prose and normal paragraph spacing.')
	parser.set_defaults(compact=True)
	args = parser.parse_args()
	return args


#============================================
def apply_zip_grade_filter(exam_data: dict, source_path: str) -> dict:
	"""Filter exam_data for ZipGrade compatibility before DOCX build.

	Prints the mode banner, the per-question removal report (line-anchored),
	and a summary line showing post-filter row count. Emits a stderr WARNING
	when the post-filter row total still exceeds the ZipGrade form capacity
	(100 rows), but still returns the filtered exam so the build proceeds.

	Drops both ERROR and FIXABLE questions per the contract: a 6-choice
	question is not safe to truncate automatically. Use the
	validate_zipgrade_yaml.py linter to surface FIXABLE candidates and
	hand-edit them before re-running without the flag.

	Args:
		exam_data: Parsed exam YAML.
		source_path: Path to the input YAML file (used as report prefix).

	Returns:
		Filtered exam dict with non-OK questions removed.
	"""
	# mode banner so authors know -z is mutating output
	print("ZipGrade mode enabled: excluding nonconforming questions from DOCX output.")
	filtered, issues = ef_tools.zip_grade.filter_exam(exam_data)
	# per-question removal report (line-anchored)
	if issues:
		report_text = ef_tools.zip_grade.format_report(issues, source_path=source_path)
		print(report_text)
	# count what was dropped (per-question issues only; whole-exam issue
	# does not represent a removed question)
	dropped = sum(1 for issue in issues if issue.question_number is not None)
	kept_rows = ef_tools.zip_grade.filtered_total_rows(filtered)
	print(f"ZipGrade filter: dropped {dropped} questions; {kept_rows} rows -> DOCX")
	# warn but build when post-filter overflow remains
	if kept_rows > ef_tools.zip_grade.MAX_TOTAL_ROWS:
		warning = (f"WARNING: {kept_rows} rows after filtering; "
			f"rows {ef_tools.zip_grade.MAX_TOTAL_ROWS + 1}-{kept_rows} "
			f"won't fit on a {ef_tools.zip_grade.MAX_TOTAL_ROWS}-row ZipGrade form.")
		print(warning, file=sys.stderr)
	return filtered


#============================================
def add_text_choices(doc: object, question: dict, choices: list, styles: dict) -> None:
	"""Emit ordered rows using the instructor grid or the measured row widths."""
	font = question.get('choice_font')
	columns = question.get('layout')
	if columns is not None:
		ef_tools.docx_choice_builder.add_choices_paragraph(
			doc, choices, columns, columns, font_family=font)
		return
	widths = ef_tools.choice_measurement.choice_widths(choices, styles, font)
	preferred, _ = ef_tools.layout.auto_layout_for_choices(widths, styles)
	rows = ef_tools.layout.choice_rows(widths, styles, preferred)
	start = 0
	for count, columns in rows:
		ef_tools.docx_choice_builder.add_choices_paragraph(
			doc, choices[start:start + count], columns, columns, font_family=font, start=start)
		start += count


#============================================
def resolve_media_path(path: str, base_dir: str) -> str:
	"""Resolve an image path from exam YAML against the YAML file's directory.

	Absolute paths pass through; relative paths are joined to base_dir so a
	YAML file and its `<stem>_files/` folder can move together.
	"""
	if os.path.isabs(path):
		return path
	resolved = os.path.normpath(os.path.join(base_dir, path))
	return resolved


#============================================
def has_image_choice(choices: list) -> bool:
	"""Return whether any choice is a dict carrying an image path."""
	found = any(isinstance(choice, dict) and choice.get('image', None) for choice in choices)
	return found


#============================================
def pick_sizer(items: list, drawing_sizer: object, fit_sizer: object) -> object:
	"""Choose the sizing model these items need.

	A `html_table` key marks an image the table renderer produced, whose
	printed size must come from its own pixels at the shared scale. Anything
	else is an ordinary picture that gets fitted into its slot.
	"""
	is_drawing = any(
		isinstance(item, dict) and item.get('html_table')
		for item in items)
	if is_drawing:
		return drawing_sizer
	return fit_sizer


#============================================
def try_add_native_table_choices(doc: object, choices: list,
		native_tables: bool) -> bool:
	"""Render supported table choices and report whether the path succeeded."""
	if not (native_tables and choices
			and all(ef_tools.docx_table_builder.has_native_table_choice(choice)
				for choice in choices)):
		return False
	if not all(ef_tools.docx_table_builder.supports_html_table(
			choice['html_table']) for choice in choices):
		return False
	ef_tools.docx_table_builder.add_native_table_choices_stacked(doc, choices)
	return True


#============================================
def resolve_choice_images(choices: list, base_dir: str) -> list:
	"""Return a copy of choices with dict `image` paths resolved to base_dir."""
	resolved = []
	for choice in choices:
		if isinstance(choice, dict) and choice.get('image', None):
			updated = dict(choice)
			updated['image'] = resolve_media_path(choice['image'], base_dir)
			resolved.append(updated)
		else:
			resolved.append(choice)
	return resolved


#============================================
def setup_image_sizer(block: dict, image_path: str, styles: dict, drawing_sizer: object,
		statement_fit: object, full_width_fit: object, shared_image_scale: bool) -> object:
	"""Fit a setup graphic without stretching it or oversizing table text.

	Args:
		block: Statement image entry, including any authored width override.
		image_path: Resolved path to the captured image.
		styles: Exam styles with target question and table font sizes.
		drawing_sizer: Baseline scale for captured drawings in this question.
		statement_fit: Fit box for ordinary images.
		full_width_fit: Fit box spanning the printable page.
		shared_image_scale: Whether to suppress wide enlargement for related graphics.
	"""
	if 'width_inches' in block:
		return statement_fit.narrowed(block['width_inches'])
	pixel_width, pixel_height = ef_tools.docx_images.image_pixel_size(image_path)
	can_enlarge = not shared_image_scale and pixel_width / pixel_height > 23 / 9
	extension = pathlib.Path(image_path).suffix.lower()
	font_sizes = None
	if extension in ('.png', '.svg'):
		data = pathlib.Path(image_path).read_bytes()
		# Measuring at one inch gives the point sizes per inch of placed width.
		font_sizes = ef_tools.table_fonts.print_font_sizes(data, 1)
	if block.get('html_table') or font_sizes is not None:
		base_width = drawing_sizer.width_inches(image_path)
		max_width = min(full_width_fit.max_width, base_width * (2 if can_enlarge else 1))
		if font_sizes and font_sizes[2]:
			grouped, smallest_per_inch, largest_per_inch = font_sizes
			# Older captures mark presentation-table wrappers as single tables.
			table_html = block.get('html_table')
			if not grouped and table_html:
				root = lxml.html.fragment_fromstring(table_html, create_parent=True)
				grouped = bool(root.xpath('.//table//table'))
			if grouped:
				max_width = min(max_width, styles['sizes']['grouped_table_maximum'] / largest_per_inch)
			elif can_enlarge and max_width < full_width_fit.max_width:
				readable_width = styles['sizes']['question'] / largest_per_inch
				if smallest_per_inch:
					readable_width = max(readable_width, styles['sizes']['table_minimum'] / smallest_per_inch)
				max_width = min(max_width, max(base_width, readable_width))
		return full_width_fit.narrowed(max_width)
	if can_enlarge or extension == '.svg':
		density = ef_tools.docx_images.drawing_resolution(image_path, default_dpi=96)
		fit = full_width_fit if can_enlarge else statement_fit
		return fit.narrowed(2 * pixel_width / density)
	return statement_fit


#============================================
def build_document(exam_data: dict, output_path: str, base_dir: str = '.',
		native_tables: bool = False, keep_questions_together: bool = False,
		page_break_sections: bool = False, paper_size: str = 'letter', compact: bool = True,
		duplex_cut: bool = False) -> int:
	"""Build a complete DOCX exam document from YAML data.

	Creates all styles, page layout, headers, and body content.
	Refuses to overwrite an existing file.

	Args:
		exam_data: Dict from YAML input with exam structure.
		output_path: Path for the output DOCX file.
		base_dir: Directory that relative image paths in exam_data are
		resolved against (the input YAML's directory).
		native_tables: Render preserved simple HTML tables as native Word tables
		instead of their rasterized fallback when possible.
		keep_questions_together: Keep question blocks on one page when they fit.
		page_break_sections: Start later sections on a new page.
		paper_size: Use letter (default) or a4 page dimensions and horizontal positions.
		duplex_cut: Place each handout section on a sheet side with two cut-apart halves.
	"""
	# enforce .docx extension
	if not output_path.endswith('.docx'):
		raise ValueError(f"Output file must have .docx extension, got: {output_path}")
	# safety check: never overwrite existing files
	if os.path.exists(output_path):
		raise FileExistsError(f"Output file already exists: {output_path}")

	doc = docx.Document()

	# load style definitions from YAML
	styles = ef_tools.style_loader.load_styles()
	styles = ef_tools.style_loader.for_paper_size(styles, paper_size)

	# setup styles from YAML definitions
	ef_tools.docx_builder.setup_styles(doc, styles)

	# page layout: margins from YAML
	page_margin = styles['page']['margin']
	section = doc.sections[0]
	section.page_width = docx.shared.Inches(styles['page']['width'])
	section.page_height = docx.shared.Inches(styles['page']['height'])
	section.top_margin = docx.shared.Inches(page_margin)
	section.bottom_margin = docx.shared.Inches(page_margin)
	section.left_margin = docx.shared.Inches(page_margin)
	section.right_margin = docx.shared.Inches(page_margin)

	# setup page header (empty on first page, name/date on graded body pages)
	date_str = exam_data.get('date', '')
	document_type = exam_data.get('document_type', 'exam')
	ef_tools.docx_builder.setup_header(doc, section, date_str, styles, document_type)

	# --- first page boilerplate ---
	title = exam_data.get('title', 'Exam')
	name_line = exam_data.get('student_line', ef_tools.exam_defaults.DEFAULT_NAME_LINE)
	sections = exam_data.get('sections', [])
	if duplex_cut:
		ef_tools.docx_duplex.validate_sections(document_type, sections)
	total_points = exam_data.get('total_points', None)
	if total_points is None:
		total_points = ef_tools.question_utils.count_total_points(sections)
	num_sections = exam_data.get('scoring_sections', ef_tools.exam_defaults.DEFAULT_SCORING_SECTIONS)
	score_line = ef_tools.exam_defaults.format_score_line(total_points, num_sections)
	ef_tools.docx_builder.add_first_page_heading(
		doc, title, name_line, score_line, styles, document_type)

	# Preserved HTML table captures share a scale based on their recorded resolution.
	drawing_sizer = ef_tools.docx_images.DrawingSizer(
		styles['page']['table_image_scale'])
	# Bounding boxes for ordinary images, which have no meaningful intrinsic
	# size and are scaled to fill their slot.
	statement_fit = ef_tools.docx_images.FitSizer(
		styles['page']['image_max_width'])
	full_width_fit = ef_tools.docx_images.FitSizer(
		(section.page_width - section.left_margin - section.right_margin) / 914400)
	choice_fit = ef_tools.docx_images.FitSizer(
		styles['page']['choice_image_max_width'],
		styles['page']['choice_image_max_height'])
	prompt_fit = ef_tools.docx_images.FitSizer(
		styles['page']['image_max_width'],
		styles['page']['prompt_image_max_height'],
		strip_height=styles['page']['prompt_strip_max_height'],
		strip_min_aspect=styles['page']['prompt_strip_min_aspect'])
	choice_strip_fit = ef_tools.docx_images.FitSizer(
		styles['page']['choice_strip_max_width'],
		styles['page']['choice_image_max_height'])
	choice_strip_min_aspect = styles['page']['choice_strip_min_aspect']
	# load style flags for table header alignment
	flags = styles['style_flags']

	# --- sections and questions ---
	question_counter = 1
	question_total = 0
	question_starts = []
	prev_element = 'chapter'
	hide_single_handout_section = document_type == 'handout' and len(sections) == 1
	for section_index, section_data in enumerate(sections):
		first_section_paragraph = len(doc.paragraphs)
		questions = section_data.get('questions', [])
		short_answer_section = document_type == 'exam' and any(
			question.get('question_type') == 'FIB' for question in questions)
		if short_answer_section:
			if any(question.get('question_type') != 'FIB' for question in questions):
				raise ValueError('Put FIB questions in their own Short Answer section')
			question_counter = 1
		# major section heading (Heading 2 level)
		heading = section_data.get('heading', 'Short Answer' if short_answer_section else '')
		if heading and not hide_single_handout_section:
			para = doc.add_paragraph()
			para.style = doc.styles['Exam Heading 2']
			if short_answer_section and section_index:
				para.paragraph_format.page_break_before = True
			ef_tools.docx_builder.add_rich_text_runs(para, heading)
			prev_element = 'chapter'
		# chapter heading (purple, level 3)
		chapter = section_data.get('chapter', '')
		if chapter and not hide_single_handout_section:
			para = doc.add_paragraph()
			para.style = doc.styles['Chapter Heading']
			ef_tools.docx_builder.add_rich_text_runs(para, chapter)
			prev_element = 'chapter'
		# questions
		if section_data.get('setup'):
			questions = [{'statement': section_data['setup'], 'shared_setup': True}] + questions
		for question in questions:
			# inline chapter heading: a YAML question-list entry of the form
			# `- chapter: "..."` is not a real question; render it as a
			# Chapter Heading paragraph and skip the question pipeline so
			# the question counter does not advance.
			if 'chapter' in question and 'statement' not in question:
				chapter_text = question['chapter']
				para = doc.add_paragraph()
				para.style = doc.styles['Chapter Heading']
				ef_tools.docx_builder.add_rich_text_runs(para, chapter_text)
				prev_element = 'chapter'
				continue
			# Hard-switch guard: matching schema migrated from `matching_terms`
			# to `prompts_list`/`choices_list`. Refuse legacy YAML loudly so
			# stale inputs don't render as malformed exams with empty prompts.
			if 'matching_terms' in question:
				raise ValueError(
					"Question contains legacy 'matching_terms' key; "
					"replace with 'prompts_list' and 'choices_list' "
					"(see assessment_styles/YAML_EXAM_FORMAT.md)."
				)
			# New body blocks are inserted immediately before the final sectPr.
			first_question_block = len(doc.element.body) - 1
			if duplex_cut:
				question_starts.append(first_question_block)
				# Each cut half begins with the repeated handout title.
				prev_element = 'chapter'
			# get explicit number if provided, otherwise use counter
			if 'number' in question:
				question_counter = question['number']
			question_number = question_counter
			# matching items use bptools-style prompts_list/choices_list:
			# prompts_list drives the question-number span and the numbered
			# blanks; choices_list is the lettered (A)/(B)/... options.
			prompts_list = question.get('prompts_list', [])
			choice_font = question.get('choice_font')
			shared_setup = question.get('shared_setup', False)
			question_span = 0 if shared_setup else ef_tools.question_utils.question_span(question)
			question_total += question_span
			if question_span > 1:
				question_prefix = f"Q{question_number}-{question_number + question_span - 1}. "
			else:
				question_prefix = f"{question_number}. "
			if shared_setup:
				question_prefix = ''
			# The statement list is the single ordered source for question prose,
			# images, rendered source tables, and structured data tables.
			statement = ef_tools.compact.statement(question.get('statement', []), compact)
			ef_tools.statement_content.validate(statement)
			choices = resolve_choice_images(question.get('choices') or [], base_dir)
			choices_list = resolve_choice_images(question.get('choices_list', []), base_dir)
			image_choices = choices if 'choices' in question else choices_list
			shared_image_scale = (
				has_image_choice(image_choices)
				or sum('image' in block for block in statement) > 1)
			question_drawing_sizer = drawing_sizer
			layout = question.get('layout')
			if layout is None and not native_tables:
				question_drawing_sizer = ef_tools.docx_choice_builder.fit_drawing_choice_pairs(
					image_choices, drawing_sizer, styles, choice_font)
			elif layout in (1, 2):
				widths = [drawing_sizer.width_inches(choice['image'])
					for choice in image_choices if isinstance(choice, dict)
					and choice.get('image') and choice.get('html_table')]
				budget = ef_tools.docx_images.IMAGE_CHOICE_MAX_WIDTH_BY_COLS[2]
				if layout == 1:
					spacing = styles['spacing']
					inset = spacing['choice_indent'] + spacing['choice_first_line_indent']
					font = choice_font or styles['fonts']['primary']
					label = ef_tools.choice_measurement.text_width(
						'(A) ', font, styles['sizes']['choice'], bold=True) / 72
					budget = full_width_fit.max_width - inset - label
				if widths and max(widths) > budget:
					question_drawing_sizer = ef_tools.docx_images.DrawingSizer(
						drawing_sizer.scale * budget / max(widths))
			fib_plus_writing = question.get('question_type') == 'FIB_PLUS'
			needs_answer_blank = short_answer_section and not shared_setup and not any(
				'_____' in ef_tools.text_utils.choice_visible_text(block['text'])
				for block in statement if 'text' in block)
			heading_written = False
			for block in statement:
				if 'text' in block:
					text = block['text']
					if not text.strip():
						continue
					if not heading_written:
						text = ef_tools.text_utils.strip_number_prefix(text)
						style_name = ef_tools.question_utils.select_question_style(prev_element)
						prefix = question_prefix
						heading_written = True
					else:
						style_name = 'Question Follow'
						prefix = ''
					paragraph_start = len(doc.paragraphs)
					ef_tools.docx_builder.add_rich_text_paragraphs(
						doc, style_name, text, prefix=prefix, boxed_prefix=bool(prefix))
					if fib_plus_writing and ef_tools.bbq_parse.HANDOUT_BLANK in text:
						for paragraph in doc.paragraphs[paragraph_start:]:
							if ef_tools.bbq_parse.HANDOUT_BLANK in paragraph.text:
								paragraph.style = doc.styles[paragraph.style.name + ' Writing']
					prev_element = 'question'
					continue
				if not heading_written:
					style_name = ef_tools.question_utils.select_question_style(prev_element)
					ef_tools.docx_builder.add_rich_text_paragraphs(
						doc, style_name, '', prefix=question_prefix, boxed_prefix=True)
					heading_written = True
					prev_element = 'question'
				if 'table' in block:
					table_data = block['table']
					table_bg = styles['colors']['table_header_bg'].lstrip('#')
					center_header = flags['table_header_centered']
					table = ef_tools.docx_builder.add_table(
						doc, table_data['columns'], table_data['rows'],
						header_bg=table_bg, center_header=center_header)
					if sum(column.width for column in table.columns) > docx.shared.Inches(3):
						table.alignment = docx.enum.table.WD_TABLE_ALIGNMENT.CENTER
					prev_element = 'table'
					continue
				table_html = block.get('html_table')
				if (native_tables and table_html
						and ef_tools.docx_table_builder.supports_html_table(table_html)):
					table = ef_tools.docx_table_builder.add_html_table(doc, table_html)
					if sum(column.width for column in table.columns) > docx.shared.Inches(3):
						table.alignment = docx.enum.table.WD_TABLE_ALIGNMENT.CENTER
					prev_element = 'table'
					continue
				resolved_image_path = resolve_media_path(block['image'], base_dir)
				if os.path.isfile(resolved_image_path):
					paragraph = doc.add_paragraph()
					paragraph.style = doc.styles['Normal']
					statement_sizer = setup_image_sizer(block, resolved_image_path, styles,
						question_drawing_sizer, statement_fit, full_width_fit, shared_image_scale)
					if statement_sizer.width_inches(resolved_image_path) > 3:
						paragraph.alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.CENTER
					ef_tools.docx_images.add_picture(
						paragraph.add_run(), resolved_image_path,
						**statement_sizer.kwargs(resolved_image_path))
					prev_element = 'image'
			if needs_answer_blank:
				ef_tools.docx_builder.add_rich_text_paragraphs(
					doc, 'Answer Blank', f'Answer: {ef_tools.bbq_parse.HANDOUT_BLANK}')
				prev_element = 'question'
			# matching layout matches reference artifacts in ARTIFACTS/:
			# lettered (A)/(B)/... choices come FIRST as the answer key,
			# then numbered blanks the student fills in.
			choice_sizer = pick_sizer(choices_list, question_drawing_sizer, choice_fit)
			if try_add_native_table_choices(doc, choices_list, native_tables):
				prev_element = 'choices'
			elif choices_list and has_image_choice(choices_list):
				ef_tools.docx_choice_builder.add_image_choices_tabbed(
					doc, choices_list, choice_sizer,
					wide_sizer=pick_sizer(
						choices_list, question_drawing_sizer, choice_strip_fit),
					wide_image_min_aspect=choice_strip_min_aspect,
					columns=question.get('layout'), styles=styles, font_family=choice_font,
				)
				prev_element = 'choices'
			elif choices_list:
				add_text_choices(doc, question, choices_list, styles)
				prev_element = 'choices'
			if prompts_list:
				resolved_prompts = resolve_choice_images(prompts_list, base_dir)
				ef_tools.docx_choice_builder.add_matching_prompts(
					doc, resolved_prompts, question_number, styles,
					sizer=pick_sizer(resolved_prompts, question_drawing_sizer, prompt_fit),
					native_tables=native_tables, two_columns=question.get('layout') == 2)
				prev_element = 'choices'
			if choices:
				choice_sizer = pick_sizer(choices, question_drawing_sizer, choice_fit)
				if try_add_native_table_choices(doc, choices, native_tables):
					prev_element = 'choices'
				elif has_image_choice(choices):
					ef_tools.docx_choice_builder.add_image_choices_tabbed(
						doc, choices, choice_sizer,
						wide_sizer=pick_sizer(
							choices, question_drawing_sizer, choice_strip_fit),
						wide_image_min_aspect=choice_strip_min_aspect,
						columns=question.get('layout'), styles=styles, font_family=choice_font,
					)
					prev_element = 'choices'
				else:
					add_text_choices(doc, question, choices, styles)
					prev_element = 'choices'
			if keep_questions_together or duplex_cut or needs_answer_blank:
				ef_tools.docx_builder.keep_question_together(doc, first_question_block)
			# increment question counter
			question_counter += question_span
		if (section_index > 0 and page_break_sections and not duplex_cut
				and len(doc.paragraphs) > first_section_paragraph):
			doc.paragraphs[first_section_paragraph].paragraph_format.page_break_before = True

	# save document
	if duplex_cut:
		ef_tools.docx_duplex.apply_cut_layout(doc, question_starts)
	ef_tools.docx_builder.remove_temporary_code_style(doc)
	ef_tools.docx_fonts.embed_fonts(doc, styles['fonts'])
	doc.save(output_path)
	return question_total


#============================================
def main() -> None:
	"""Main entry point for DOCX exam builder."""
	args = parse_args()
	# validate input extension and resolve default output
	ef_tools.cli_checks.require_extensions(args.input_file, ('.yml', '.yaml'), 'input')
	output_file = args.output_file
	if output_file is None:
		output_file = ef_tools.cli_checks.default_output_path(args.input_file, '.docx')
	ef_tools.cli_checks.require_extensions(output_file, ('.docx',), 'output')
	# load YAML; use the line-tracking loader when --zip-grade is set so
	# the removal report can anchor each dropped question to a source line
	if args.zip_grade:
		with open(args.input_file, 'r') as f:
			# LineTrackingLoader extends yaml.SafeLoader, so this is safe
			exam_data = yaml.load(f, Loader=ef_tools.zip_grade.LineTrackingLoader)  # nosec B506
		exam_data = apply_zip_grade_filter(exam_data, args.input_file)
	else:
		with open(args.input_file, 'r') as f:
			exam_data = yaml.safe_load(f)
	# build document; relative image paths resolve against the YAML's folder
	base_dir = os.path.dirname(os.path.abspath(args.input_file))
	question_count = build_document(
		exam_data, output_file, base_dir, native_tables=args.native_tables,
		keep_questions_together=args.keep_questions_together,
		page_break_sections=args.page_break_sections, paper_size=args.paper_size,
		compact=args.compact, duplex_cut=args.duplex_cut)
	print(f"Exam DOCX written to {output_file} ({question_count} questions)")
	if args.table_font_report:
		minimum = ef_tools.style_loader.load_styles()['sizes']['table_minimum']
		count = ef_tools.table_fonts.write_report(output_file, args.table_font_report, minimum)
		print(f"Table font report written to {args.table_font_report} ({count} below {minimum:g} pt)")


#============================================
if __name__ == '__main__':
	main()
