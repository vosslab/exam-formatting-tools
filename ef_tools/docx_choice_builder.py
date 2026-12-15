"""Render answer choices and matching prompts in DOCX documents."""

import docx
import docx.shared

import ef_tools.choice_measurement
import ef_tools.style_loader
import ef_tools.docx_builder
import ef_tools.docx_images
import ef_tools.docx_table_builder
import ef_tools.layout
import ef_tools.text_utils


#============================================
def add_choice_content(para: object, choice: object, sizer: object = None,
		font_family: str = None) -> None:
	"""Add text and optional image content for one choice.

	Args:
		para: The paragraph to add content to.
		choice: Choice text or a structured text/image choice.
		sizer: Optional image sizing policy.
		font_family: Optional face override for text runs.
	"""
	choice_text = ef_tools.layout.choice_text(choice)
	if choice_text:
		ef_tools.docx_builder.add_rich_text_runs(
			para, choice_text, font_family=font_family)
	image_path = ef_tools.layout.choice_image(choice)
	if image_path:
		if choice_text:
			para.add_run().add_break()
		run = para.add_run()
		if sizer is None:
			ef_tools.docx_images.add_picture(run, image_path)
			return
		kwargs = sizer.kwargs(image_path)
		ef_tools.docx_images.place_inline_picture(run, image_path, kwargs)


#============================================
def add_matching_prompt(doc: object, prompt: object, prefix: str,
		sizer: object = None, native_tables: bool = False) -> None:
	"""Add one `______ N.` matching prompt row; the prompt may carry an image.

	A plain string prompt renders as text (hard breaks become paragraphs).
	A dict prompt ({'text', 'image'}) renders its text, then its image
	inline on the same row so a drawing (DNA strip, pedigree) sits next to
	the blank. The sizer owns how big that image prints, including the
	wide-strip height rule for ordinary images.
	"""
	if not isinstance(prompt, dict):
		ef_tools.docx_builder.add_rich_text_paragraphs(
			doc, 'Matching Prompt', prompt, prefix=prefix)
		return
	if (native_tables and prompt.get('html_table')
			and ef_tools.docx_table_builder.supports_html_table(prompt['html_table'])):
		para = doc.add_paragraph()
		para.style = doc.styles['Matching Prompt']
		para.add_run(prefix)
		prompt_text = ef_tools.layout.choice_text(prompt)
		if prompt_text:
			ef_tools.docx_builder.add_rich_text_runs(para, prompt_text)
		para.paragraph_format.keep_with_next = True
		ef_tools.docx_table_builder.add_html_table(doc, prompt['html_table'])
		return
	para = doc.add_paragraph()
	para.style = doc.styles['Matching Prompt']
	para.add_run(prefix)
	add_choice_content(para, prompt, sizer=sizer)


#============================================
def _matching_content_width(number: int, slot: float, styles: dict) -> float:
	"""Return the inches left in a column after the numbered blank and gap."""
	size = styles['sizes']['question']
	family = styles['fonts']['primary']
	prefix_width = ef_tools.choice_measurement.text_width(f"______ {number}. ", family, size)
	return slot - (prefix_width + size / 2) / 72


#============================================
def _matching_image(prompt: object, native_tables: bool) -> str | None:
	"""Return the path if this prompt can render as an inline image alone."""
	if not isinstance(prompt, dict) or prompt.get('text'):
		return None
	if (native_tables and prompt.get('html_table')
			and ef_tools.docx_table_builder.supports_html_table(prompt['html_table'])):
		return None
	return prompt.get('image')


#============================================
def _matching_prompt_fits(prompt: object, number: int, slot: float, styles: dict,
		sizer: object, native_tables: bool) -> bool:
	"""Check the printed width of a prompt and its numbered blank."""
	budget = _matching_content_width(number, slot, styles)
	if isinstance(prompt, str):
		if ef_tools.text_utils.contains_hard_break(prompt):
			return False
		width = ef_tools.choice_measurement.formatted_text_width(
			prompt, styles, styles['fonts']['primary'], size=styles['sizes']['question'])
		return width <= 72 * budget
	image = _matching_image(prompt, native_tables)
	return bool(image and sizer is not None and sizer.width_inches(image) <= budget)


#============================================
def add_matching_prompts(doc: object, prompts: list, start_number: int, styles: dict,
		sizer: object = None, native_tables: bool = False, two_columns: bool = False) -> None:
	"""Use the same two columns for every pair, or give every prompt a full row."""
	column = styles['matching_prompt_tab_stops'][-1]
	page = styles['page']
	printable_width = page['width'] - 2 * page['margin']
	spacing = styles['spacing']
	left_slot = column - spacing['matching_prompt_indent'] - spacing['matching_prompt_hanging']
	right_slot = printable_width - column
	widths = []
	if isinstance(sizer, ef_tools.docx_images.DrawingSizer) and len(prompts) > 1:
		images = [_matching_image(prompt, native_tables) for prompt in prompts]
		if all(images):
			widths = [sizer.width_inches(image) for image in images]
	if widths and (two_columns or max(widths) <= printable_width / 2):
		# Drawings that fit in half a line can give up space for their blanks together.
		slots = (left_slot, right_slot)
		scale_factors = [
			_matching_content_width(start_number + i, slots[i % 2], styles)
			/ width for i, width in enumerate(widths)]
		sizer = ef_tools.docx_images.DrawingSizer(sizer.scale * min(1, *scale_factors))
		paired = True
	else:
		paired = all(
			isinstance(prompts[i], str) == isinstance(prompts[i + 1], str)
			and _matching_prompt_fits(prompts[i], start_number + i, left_slot, styles, sizer, native_tables)
			and _matching_prompt_fits(
				prompts[i + 1], start_number + i + 1, right_slot, styles, sizer, native_tables)
			for i in range(0, len(prompts) - 1, 2))
	for index in range(0, len(prompts), 2 if paired else 1):
		prompt = prompts[index]
		number = start_number + index
		if paired and index + 1 < len(prompts):
			para = doc.add_paragraph()
			para.style = doc.styles['Matching Prompt']
			para.add_run(f"______ {number}. ")
			add_choice_content(para, prompt, sizer=sizer)
			para.add_run(f"\t______ {number + 1}. ")
			add_choice_content(para, prompts[index + 1], sizer=sizer)
			para.paragraph_format.keep_with_next = index + 2 < len(prompts)
			continue
		add_matching_prompt(
			doc, prompt, f"______ {start_number + index}. ",
			sizer=sizer, native_tables=native_tables)
		# Hard-break prompts can emit more than one paragraph; only the final
		# paragraph needs to chain to the next prompt.
		if doc.paragraphs:
			doc.paragraphs[-1].paragraph_format.keep_with_next = (
				index + 1 < len(prompts))


# Wide table drawings such as DNA sequence strips are readable when stacked
# at page width, but become illegible when forced into the ordinary 4/5-column
# image-choice row. The threshold is supplied by assessment_styles/exam_styles.yaml.
# It is deliberately an aspect-ratio rule rather than a filename rule so the
# same layout works for any generator's strip drawing. The per-column width
# budgets live in ef_tools.docx_images.


#============================================
def _is_meaningful_alt(choice: object) -> bool:
	"""True when a choice's text adds information beyond a placeholder.

	Skips empty strings and the literal "image" so a row of placeholder
	alt text does not render as a redundant caption line. Used to decide
	whether an alt-text paragraph is emitted under an image-choice row.
	"""
	if not ef_tools.layout.choice_image(choice):
		return False
	text = (ef_tools.layout.choice_text(choice) or '').strip().lower()
	if not text or text == 'image':
		return False
	return True


#============================================
def _choice_label_width(index: int, styles: dict, family: str, has_image: bool) -> float:
	label = f'({chr(ord("A") + index)})'
	if not has_image:
		label += ' '
	return ef_tools.choice_measurement.text_width(label, family, styles['sizes']['choice'], bold=True)


#============================================
def fit_drawing_choice_pairs(choices: list, sizer: ef_tools.docx_images.DrawingSizer,
		styles: dict, font_family: str = None) -> ef_tools.docx_images.DrawingSizer:
	"""Give half-page answer drawings room for their labels at one shared scale."""
	if len(choices) < 2 or not all(
			isinstance(choice, dict) and choice.get('html_table') and choice.get('image')
			for choice in choices):
		return sizer
	widths = [sizer.width_inches(choice['image']) for choice in choices]
	page = styles['page']
	if max(widths) > (page['width'] - 2 * page['margin']) / 2:
		return sizer
	slots = ef_tools.layout.slot_widths(2, styles)
	family = font_family or styles['fonts']['primary']
	scale = 1.0
	for index, (choice, width) in enumerate(zip(choices, widths, strict=True)):
		slot = slots[index % 2]
		if _is_meaningful_alt(choice) and ef_tools.choice_measurement.formatted_text_width(
				ef_tools.layout.choice_text(choice), styles, family) > slot:
			return sizer
		budget = slot - _choice_label_width(index, styles, family, True)
		if budget <= 0:
			return sizer
		scale = min(scale, budget / (72 * width))
	if scale < 1:
		return ef_tools.docx_images.DrawingSizer(sizer.scale * scale)
	return sizer


#============================================
def _has_long_image_caption(choices: list) -> bool:
	"""Identify artwork previously sized with the long-caption print box."""
	return any(
		_is_meaningful_alt(choice)
		and ef_tools.text_utils.choice_visible_width(choice)
			> ef_tools.layout.DEFAULT_MAX_CHARS_5
		for choice in choices)


#============================================
def _add_wide_image_choices_stacked(doc: docx.Document, choices: list,
		sizer: object) -> None:
	"""Render wide image choices one per row at a readable page width."""
	style_name = ef_tools.layout.choices_style_name(1)
	for index, choice in enumerate(choices):
		para = doc.add_paragraph()
		para.style = doc.styles[style_name]
		letter = chr(ord('A') + index)
		prefix = para.add_run(f"({letter})")
		prefix.style = 'Choice Label'
		image_path = ef_tools.layout.choice_image(choice)
		choice_text = ef_tools.layout.choice_text(choice)
		if choice_text and (not image_path or _is_meaningful_alt(choice)):
			para.add_run(' ')
			ef_tools.docx_builder.add_rich_text_runs(para, choice_text)
			if image_path:
				para.add_run().add_break()
		if image_path:
			image_run = para.add_run()
			ef_tools.docx_images.place_inline_picture(
				image_run, image_path, sizer.kwargs(image_path))


#============================================
def add_image_choices_tabbed(doc: docx.Document, choices: list,
		sizer: object, wide_sizer: object = None,
		wide_image_min_aspect: float = None, columns: int | None = None,
		styles: dict = None, font_family: str = None) -> None:
	"""Add image-based choices in a horizontal tab-stop layout.

	Letter prefix and image render on the same line for each column.
	When at least one choice carries meaningful alt text (per
	`_is_meaningful_alt`), a second paragraph below holds the alt-text
	row. Tab stops are inherited from the Choices N paragraph style; no
	paragraph-level tab stops are added (style stops at the same column
	positions cause Word to see two close-but-not-equal stops per column
	and images drift off-grid). No docx tables are created.

	Args:
		doc: The Document to add the paragraph to.
		choices: List of structured choice dicts with text and/or image keys.
		sizer: Decides how big each image prints.
		wide_sizer: Sizer used when every choice is a wide strip and the row
			is stacked at page width instead.
		wide_image_min_aspect: Aspect-ratio threshold for the wide-strip path.
		columns: Explicit choices per row from the question layout, if set.
	"""
	if not choices:
		return
	if columns == 1:
		_add_wide_image_choices_stacked(doc, choices, wide_sizer or sizer)
		return
	num_cols = columns or len(choices)
	wide_strips = columns is None and wide_sizer and wide_image_min_aspect and all(
			ef_tools.docx_images.is_wide_image_choice(choice, wide_image_min_aspect)
			for choice in choices)
	if wide_strips:
		sizer = wide_sizer
		num_cols = 1
	elif columns is None and _has_long_image_caption(choices):
		# Keep the established print size for captioned artwork.
		sizer = sizer.narrowed(ef_tools.docx_images.CAPTIONED_IMAGE_CHOICE_MAX_WIDTH)
		num_cols = 1
	elif not sizer.fits_columns(choices, num_cols):
		if columns is not None:
			_add_wide_image_choices_stacked(doc, choices, sizer)
			return
		num_cols = 1
	else:
		cap = ef_tools.docx_images.IMAGE_CHOICE_MAX_WIDTH_BY_COLS[min(5, max(2, num_cols))]
		sizer = sizer.narrowed(cap)

	# Freeze the extents before assigning rows. Moving a panel beside a taller
	# or shorter neighbor must not change its size relative to the setup.
	pictures = []
	for start in range(0, len(choices), num_cols):
		row = choices[start:start + num_cols]
		height = sizer.row_height(row) if num_cols > 1 else None
		for choice in row:
			path = ef_tools.layout.choice_image(choice)
			if not path:
				pictures.append(None)
			elif height is None:
				pictures.append(sizer.kwargs(path))
			else:
				pictures.append({'height': docx.shared.Inches(height)})
	if columns is not None:
		rows = [(min(columns, len(choices) - i), columns) for i in range(0, len(choices), columns)]
	else:
		if styles is None:
			styles = ef_tools.style_loader.for_paper_size(ef_tools.style_loader.load_styles(), 'letter')
		family = font_family or styles['fonts']['primary']
		widths = []
		for i, (choice, picture) in enumerate(zip(choices, pictures)):
			text = ef_tools.layout.choice_text(choice)
			text_width = ef_tools.choice_measurement.formatted_text_width(text, styles, family)
			label_width = _choice_label_width(i, styles, family, bool(picture))
			if picture:
				path = ef_tools.layout.choice_image(choice)
				width = label_width + 72 * ef_tools.docx_images.rendered_width_inches(path, picture)
				widths.append(max(width, text_width if _is_meaningful_alt(choice) else 0))
			else:
				widths.append(label_width + text_width)
		rows = ef_tools.layout.choice_rows(widths, styles, num_cols)
		if wide_strips and all(count == 1 for count, _ in rows):
			_add_wide_image_choices_stacked(doc, choices, sizer)
			return
	start = 0
	for count, grid in rows:
		stop = start + count
		_add_image_choice_row(doc, choices[start:stop], ef_tools.layout.choices_style_name(grid),
			pictures[start:stop], start, font_family)
		start = stop


#============================================
def _add_image_choice_row(doc: docx.Document, choices: list, style_name: str,
		pictures: list, start: int, font_family: str = None) -> None:
	combined_para = doc.add_paragraph()
	combined_para.style = doc.styles[style_name]
	for index, choice in enumerate(choices):
		if index > 0:
			combined_para.add_run("\t")
		letter = chr(ord('A') + start + index)
		image_path = ef_tools.layout.choice_image(choice)
		# Image-bearing choices: bold "(A)" sits on the same line as the
		# image, no trailing space. Text-only choices: bold "(A) " plus
		# caption text on the same line, separator space.
		prefix_text = f"({letter})" if image_path else f"({letter}) "
		prefix = combined_para.add_run(prefix_text)
		prefix.style = 'Choice Label'
		if font_family:
			prefix.font.name = font_family
		if image_path:
			image_run = combined_para.add_run()
			ef_tools.docx_images.place_inline_picture(image_run, image_path, pictures[index])
		else:
			choice_text = ef_tools.layout.choice_text(choice)
			if choice_text:
				ef_tools.docx_builder.add_rich_text_runs(
					combined_para, choice_text, font_family=font_family)

	# alt-text paragraph: rendered only when at least one image-bearing
	# choice carries non-trivial text. Skipping the row when every alt is
	# just "image" or empty avoids a redundant line of placeholder text.
	if any(_is_meaningful_alt(choice) for choice in choices):
		alt_para = doc.add_paragraph()
		alt_para.style = doc.styles[style_name]
		for index, choice in enumerate(choices):
			if index > 0:
				alt_para.add_run("\t")
			if _is_meaningful_alt(choice):
				choice_text = ef_tools.layout.choice_text(choice)
				if choice_text:
					ef_tools.docx_builder.add_rich_text_runs(
						alt_para, choice_text, font_family=font_family)


#============================================
def add_text_choices(doc: object, question: dict, choices: list, styles: dict) -> None:
	"""Emit ordered rows using the instructor grid or the measured row widths."""
	font = question.get('choice_font')
	columns = question.get('layout')
	if columns is not None:
		add_choices_paragraph(doc, choices, columns, columns, font_family=font)
		return
	widths = ef_tools.choice_measurement.choice_widths(choices, styles, font)
	preferred, _ = ef_tools.layout.auto_layout_for_choices(widths, styles)
	rows = ef_tools.layout.choice_rows(widths, styles, preferred)
	start = 0
	for count, columns in rows:
		add_choices_paragraph(
			doc, choices[start:start + count], columns, columns, font_family=font, start=start)
		start += count


#============================================
def add_choices_paragraph(doc: docx.Document, choices: list,
		tab_style: int, items_per_row: int, sizer: object = None,
		font_family: str = None, start: int = 0) -> None:
	"""Add a tab-separated choices paragraph with bold letter prefixes.

	Creates a paragraph with (A) (B) (C) format, using tab characters
	to align columns. The tab_style selects tab stop positions (3, 4, 5)
	and items_per_row controls how many choices per line.

	Args:
		doc: The Document to add the paragraph to.
		choices: List of choice text strings or dicts with text/image keys.
		tab_style: Tab stop layout (3, 4, or 5) from CHOICES_TAB_STOPS.
		items_per_row: Number of choices per line (may differ from tab_style).
		sizer: Decides how big any choice image prints.
		font_family: Optional face override for choice text and letter labels.
	"""
	# any image in the list forces a vertical stack so the image and
	# its caption stay on one line per choice
	has_images = any(ef_tools.layout.choice_image(choice) for choice in choices)
	if has_images:
		items_per_row = 1
		tab_style = 1
	# select the appropriate style via the central resolver, which
	# always returns a concrete Choices N (never the bare Choice base)
	style_name = ef_tools.layout.choices_style_name(tab_style)
	# group choices into rows so each row becomes its own paragraph
	# (hard breaks). items_per_row<=1 means one choice per row.
	row_size = max(1, items_per_row)
	rows = [choices[start:start + row_size]
		for start in range(0, len(choices), row_size)]
	for row_index, row_choices in enumerate(rows):
		para = doc.add_paragraph()
		para.style = doc.styles[style_name]
		for col_index, choice in enumerate(row_choices):
			# global letter index across all rows
			letter = chr(ord('A') + start + row_index * row_size + col_index)
			# tab before this choice (except first in each row)
			if col_index > 0:
				para.add_run("\t")
			# bold letter prefix (only run-level override needed)
			bold_run = para.add_run(f"({letter}) ")
			bold_run.style = 'Choice Label'
			if font_family:
				bold_run.font.name = font_family
			# choice content inherits font size from style
			add_choice_content(
				para, choice, sizer=sizer, font_family=font_family)
