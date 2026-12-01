"""Place standard handout content in two cut-apart halves on each sheet side."""

# Standard Library
import copy

# Pip Modules
import docx.oxml
import docx.table
import docx.shared
import docx.document
import docx.enum.table


#============================================
def validate_sections(document_type: str, sections: list) -> None:
	"""Require one ordinary pair of questions per printed side."""
	if document_type != 'handout' or not sections:
		raise ValueError('--duplex-cut requires a handout')
	for section in sections:
		questions = section.get('questions', [])
		if (len(questions) != 2 or any('statement' not in question for question in questions)
				or any(section.get(key) for key in ('heading', 'chapter', 'setup'))):
			raise ValueError(
				'--duplex-cut requires exactly two questions per section with no section headings or setup')


#============================================
def add_cut_table(document: docx.document.Document, new_page: bool) -> docx.table.Table:
	"""Add two layout cells with a cut rule at the physical page midpoint."""
	lead = document.add_paragraph()
	lead.paragraph_format.page_break_before = new_page
	lead.paragraph_format.keep_with_next = True
	lead.paragraph_format.line_spacing = docx.shared.Pt(1)
	lead.paragraph_format.space_after = docx.shared.Pt(0)
	section = document.sections[0]
	table = document.add_table(rows=2, cols=1)
	table.autofit = False
	table.rows[0].height = int(section.page_height / 2) - section.top_margin - docx.shared.Pt(1)
	table.rows[0].height_rule = docx.enum.table.WD_ROW_HEIGHT_RULE.AT_LEAST
	for row in table.rows:
		row._tr.get_or_add_trPr().append(docx.oxml.OxmlElement('w:cantSplit'))

	borders = docx.oxml.OxmlElement('w:tcBorders')
	rule = docx.oxml.OxmlElement('w:bottom')
	for name, value in (('val', 'single'), ('sz', '4'), ('color', 'B7B7B7')):
		rule.set(docx.oxml.ns.qn(f'w:{name}'), value)
	borders.append(rule)
	table.cell(0, 0)._tc.get_or_add_tcPr().append(borders)

	# Preserve the normal page text alignment inside the layout cells.
	for index, cell in enumerate(table.column_cells(0)):
		margins = docx.oxml.OxmlElement('w:tcMar')
		for side, width in (('top', 400 * index), ('left', 0), ('right', 0)):
			margin = docx.oxml.OxmlElement(f'w:{side}')
			margin.set(docx.oxml.ns.qn('w:w'), str(width))
			margin.set(docx.oxml.ns.qn('w:type'), 'dxa')
			margins.append(margin)
		cell._tc.get_or_add_tcPr().append(margins)
	return table


#============================================
def apply_cut_layout(document: docx.document.Document, starts: list[int]) -> None:
	"""Move the converter's styled title and question blocks into each half."""
	body = document.element.body
	blocks = list(body)[:-1]
	title = blocks[0]
	for block in blocks:
		body.remove(block)
	ends = starts[1:] + [len(blocks)]
	for index, (start, end) in enumerate(zip(starts, ends, strict=True)):
		if index % 2 == 0:
			table = add_cut_table(document, new_page=index > 0)
		cell = table.cell(index % 2, 0)
		empty = cell.paragraphs[0]._p
		cell._tc.remove(empty)
		cell._tc.append(copy.deepcopy(title))
		cell._tc.extend(blocks[start:end])
		# Word cells must end in a paragraph, including questions ending in a table.
		if cell._tc[-1].tag != docx.oxml.ns.qn('w:p'):
			cell.add_paragraph()
