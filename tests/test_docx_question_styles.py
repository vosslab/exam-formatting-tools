"""Tests for accessible question text and label formatting in DOCX output."""

import base64

import docx

import builders.add_exam_fun_points_page
import ef_tools.bbq_parse
import ef_tools.docx_builder
import ef_tools.style_loader
import ef_tools.zip_grade
import yaml_to_exam_docx


#============================================
def test_fun_points_preserve_emphasis_verse_and_one_answer_blank(tmp_path: object) -> None:
	"""Bonus stems render their markup and preserve the existing handout response space."""
	for kind, answer in (('NUM', '43\t0'), ('FIB', 'solution')):
		record = ef_tools.bbq_parse.parse_bbq_line(
			f'{kind}\t<p>First <strong>clue</strong>,<br/>second clue?</p>\t{answer}',
			handout=True)
		document = docx.Document()
		ef_tools.docx_builder.setup_styles(document, ef_tools.style_loader.load_styles())
		builders.add_exam_fun_points_page.add_generated_question(
			document, 4, 'Procedural puzzle.', record, tmp_path)
		assert document.paragraphs[0].runs[0].style.name == 'Question Number'
		text = '\n'.join(paragraph.text for paragraph in document.paragraphs)
		assert 'First clue,\nsecond clue?' in text
		assert '<strong>' not in text
		assert text.count('Answer: ____________________') == 1
		assert any(run.text == 'clue' and run.bold
			for paragraph in document.paragraphs for run in paragraph.runs)


#============================================
def test_bonus_illustrations_keep_distinct_source_files(tmp_path: object) -> None:
	"""A riddle image must survive saving the mental-rotation image beside it."""
	document = docx.Document()
	ef_tools.docx_builder.setup_styles(document, ef_tools.style_loader.load_styles())
	paths = []
	for code, label in (('1111_2222', 'riddle'), ('3333_4444', 'rotation')):
		svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="64px" height="24px" '
			f'viewBox="0 0 64 24"><text x="0" y="18">{label}</text></svg>')
		encoded = base64.b64encode(svg.encode()).decode()
		record = ef_tools.bbq_parse.parse_bbq_line(
			f'FIB\t<p>{code}</p><p><img src="data:image/svg+xml;base64,{encoded}"/></p>'
			'<p>Answer the question.</p>\tsolution', handout=True)
		builders.add_exam_fun_points_page.add_generated_question(
			document, len(paths) + 1, label, record, tmp_path / 'files')
		image = next(block['image'] for block in record['question']['statement'] if 'image' in block)
		paths.append(tmp_path / image)
	assert paths[0] != paths[1]
	assert '>riddle<' in paths[0].read_text()
	assert '>rotation<' in paths[1].read_text()


#============================================
def test_authored_short_answers_restart_numbering_on_their_own_page(tmp_path: object) -> None:
	exam = {'sections': [
		{'questions': [
			{'statement': [{'text': 'Choose a starting material.'}], 'choices': ['DNA', 'RNA']},
			{'statement': [{'text': 'Choose a product.'}], 'choices': ['Protein', 'Lipid']},
		]},
		{'heading': 'Short Answer', 'questions': [
			{'question_type': 'FIB', 'statement': [{'text': 'Name the process.'}]},
			{'question_type': 'FIB', 'statement': [{'text': 'Number of alleles: _____'}]},
		]},
	]}
	path = tmp_path / 'short_answer.docx'
	yaml_to_exam_docx.build_document(exam, str(path))
	document = docx.Document(path)
	labels = [run.text for p in document.paragraphs for run in p.runs
		if run.style.name == 'Question Number']
	assert labels == ['1.', '2.', '1.', '2.']
	heading = next(p for p in document.paragraphs if p.text == 'Short Answer')
	assert heading.paragraph_format.page_break_before
	assert [p.text for p in document.paragraphs if p.style.name == 'Answer Blank'] == [
		'Answer: ____________________']
	assert any('Number of alleles: _____' in p.text for p in document.paragraphs)
	assert ef_tools.zip_grade.validate(exam) == []
	assert ef_tools.zip_grade.filtered_total_rows(exam) == 2


#============================================
def test_greek_notation_uses_a_font_with_greek_glyphs() -> None:
	"""Greek glyphs use the fallback while surrounding colored text inherits its face."""
	doc = docx.Document()
	styles = ef_tools.style_loader.load_styles()
	ef_tools.docx_builder.setup_styles(doc, styles)
	paragraph = doc.add_paragraph()
	ef_tools.docx_builder.add_rich_text_runs(paragraph,
		'<span style="color: #a719db;">level of significance (&alpha;)</span> and chi-square (&chi;<sup>2</sup>)')
	assert paragraph.text == 'level of significance (\u03b1) and chi-square (\u03c72)'
	greek_runs = [run for run in paragraph.runs if run.style.name == 'Exam Symbols']
	assert [run.text for run in greek_runs] == ['\u03b1', '\u03c7']
	assert all(run.style.font.name == styles['fonts']['symbols'] for run in greek_runs)
	colored = [run.text for run in paragraph.runs if str(run.font.color.rgb) == 'A719DB']
	assert colored == ['level of significance (', '\u03b1', ')']
	assert any(run.text == '2' and run.font.superscript for run in paragraph.runs)


#============================================
def _exam_data() -> dict:
	"""Build a regular question followed by a matching question range."""
	result = {
		"title": "Question Style Test",
		"date": "2026-09-22",
		"sections": [
			{
				"questions": [
					{
						"statement": [{"text": "Warm-up question."}],
						"choices": ["A", "B"],
					},
					{
						"number": 12,
						"statement": [{"text": (
							"Plain <code>ATGC</code> with <tt>GCTA</tt> and "
							"<b>explicit emphasis</b> and "
							"<strong><i><code>GCAT</code></i></strong>."
							"\nQuestion continuation."
						)}],
						"choices": ["A", "B"],
					},
					{
						"statement": [{"text": "Match the terms."}],
						"prompts_list": ["first", "second"],
						"choices_list": ["one", "two"],
					},
				],
			},
		],
	}
	return result


#============================================
def test_question_labels_are_boxed_and_question_text_uses_configured_emphasis(
		tmp_path: object) -> None:
	"""Question labels get a 2pt box; question prose uses accessible fonts."""
	output_path = tmp_path / "question_styles.docx"
	yaml_to_exam_docx.build_document(_exam_data(), str(output_path))
	doc = docx.Document(str(output_path))
	paragraphs = {para.text: para for para in doc.paragraphs}
	question_para = paragraphs[
		"12. Plain ATGC with GCTA and explicit emphasis and GCAT."]
	follow_para = paragraphs["Question continuation."]
	matching_para = paragraphs["Q13-14. Match the terms."]

	assert question_para.style.name == "Question Heading"
	assert follow_para.style.name == "Question Follow"
	assert matching_para.style.name == "Question Heading"
	question_heading_style = doc.styles["Question Heading"]
	question_follow_style = doc.styles["Question Follow"]
	assert question_heading_style.font.bold is False
	assert question_heading_style.font.italic is None
	assert question_follow_style.base_style == question_heading_style
	assert question_follow_style.font.bold is None
	assert question_follow_style.font.italic is None
	assert question_heading_style.paragraph_format.keep_with_next is True
	assert question_follow_style.paragraph_format.keep_with_next is True

	label_run = question_para.runs[0]
	assert label_run.text == "12."
	assert label_run.style.name == "Question Number"
	assert doc.styles["Question Number"].font.bold is False
	assert doc.styles["Question Number"].font.italic is False
	matching_label_run = matching_para.runs[0]
	assert matching_label_run.text == "Q13-14."
	assert matching_label_run.style.name == "Question Number"
	border = doc.styles["Question Number"].element.get_or_add_rPr().find(
		docx.oxml.ns.qn("w:bdr"))
	assert border is not None
	assert border.get(docx.oxml.ns.qn("w:val")) == "single"
	assert border.get(docx.oxml.ns.qn("w:sz")) == "16"
	assert border.get(docx.oxml.ns.qn("w:space")) == "2"

	for style_name in (
		"Normal", "Heading 1", "Exam Heading 2", "Chapter Heading", "Header",
		"Question Number",
	):
		assert doc.styles[style_name].font.name == "Atkinson Hyperlegible Next"
	code_runs = [run for run in question_para.runs if run.text in ("ATGC", "GCTA")]
	assert len(code_runs) == 2
	assert all(
		run.font.name == "Atkinson Hyperlegible Mono Regular"
		for run in code_runs)
	assert all(run.font.bold is None for run in code_runs)
	assert all(run.font.italic is False for run in code_runs)
	explicit_code_run = next(
		run for run in question_para.runs if run.text == "GCAT")
	assert explicit_code_run.font.name == "Atkinson Hyperlegible Mono Regular"
	assert explicit_code_run.bold is True
	assert explicit_code_run.italic is True
	explicit_bold_run = next(
		run for run in question_para.runs if run.text == "explicit emphasis")
	assert explicit_bold_run.bold is True

	prompt_para = next(para for para in doc.paragraphs if para.text.startswith("______ 13."))
	assert all(run.style.name != "Question Number" for run in prompt_para.runs)


#============================================
def test_duplex_cut_keeps_standard_title_and_question_styles(tmp_path: object) -> None:
	"""Each cut half keeps the usual title and numbered question formatting."""
	sections = []
	for number in (1, 2):
		sections.append({'questions': [
			{'number': number, 'statement': [{'text': f'Version {version}'}]}
			for version in 'AB'
		]})
	exam = {'title': 'Duplex handout', 'document_type': 'handout', 'sections': sections}
	output = tmp_path / 'duplex.docx'
	yaml_to_exam_docx.build_document(exam, str(output), duplex_cut=True)

	document = docx.Document(output)
	assert len(document.tables) == 2
	for number, table in enumerate(document.tables, 1):
		for version, cell in zip('AB', table.column_cells(0), strict=True):
			title, stem = cell.paragraphs
			assert title.style.name == 'Heading 1'
			assert title.text == 'Duplex handout'
			assert stem.style.name == 'Question Follow'
			assert stem.text == f'{number}. Version {version}'
			assert stem.runs[0].style.name == 'Question Number'
