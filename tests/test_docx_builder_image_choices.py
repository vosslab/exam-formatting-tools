"""Test DOCX image choice tab-stop rendering (no tables)."""

import base64

import docx
import docx.shared
import docx.oxml.ns
import pytest

import converters.yaml_to_exam_docx
import ef_tools.docx_builder
import ef_tools.docx_choice_builder
import ef_tools.docx_images
import ef_tools.layout
import ef_tools.style_loader
import ef_tools.table_fonts


#============================================
def _make_styled_doc() -> object:
	"""Create a docx Document with the exam styles pre-loaded."""
	styles = ef_tools.style_loader.load_styles()
	doc = docx.Document()
	ef_tools.docx_builder.setup_styles(doc, styles)
	return doc


# Smallest valid 1x1 transparent PNG, base64-encoded.
_PNG_BYTES = base64.b64decode(
	"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="
)


#============================================
def _write_pngs(tmp_path: object, count: object) -> object:
	"""Write count tiny PNG files into tmp_path and return their paths."""
	paths = []
	for index in range(count):
		path = tmp_path / f"choice_{index}.png"
		path.write_bytes(_PNG_BYTES)
		paths.append(str(path))
	return paths


#============================================
@pytest.mark.parametrize('third_width,expected_counts', [
	(215, [2, 2, 1]),
	(420, [1, 1, 1, 1, 1]),
])
def test_numbered_matching_drawings_use_one_grid(
		tmp_path: object, third_width: int, expected_counts: list) -> None:
	"""A wide drawing makes the whole matching response block one column."""
	import PIL.Image
	widths = [200, 210, third_width, 220, 205]
	prompts = []
	for width in widths:
		path = tmp_path / f"diagram_{width}.png"
		PIL.Image.new("RGB", (width, 85)).save(path, dpi=(96, 96))
		prompts.append({'image': str(path)})
	doc = _make_styled_doc()
	styles = ef_tools.style_loader.for_paper_size(ef_tools.style_loader.load_styles(), 'letter')
	sizer = ef_tools.docx_images.DrawingSizer(1.0)
	ef_tools.docx_choice_builder.add_matching_prompts(doc, prompts, 74, styles, sizer)
	assert [p.text.count('______') for p in doc.paragraphs] == expected_counts
	assert [s.width for s in doc.inline_shapes] == [sizer.kwargs(p['image'])['width'] for p in prompts]


#============================================
def test_explicit_matching_grid_scales_captured_drawings_together(tmp_path: object) -> None:
	"""An explicit two-column layout fits every numbered drawing beside its blank."""
	import PIL.Image
	widths = [380, 440, 305, 330, 460]
	prompts = []
	for width in widths:
		path = tmp_path / f"diagram_{width}.png"
		PIL.Image.new("RGB", (width, 160)).save(path, dpi=(96, 96))
		prompts.append({'image': str(path), 'html_table': '<table></table>'})
	exam = {'sections': [{'questions': [{
		'statement': [{'text': 'Match each diagram.'}],
		'number': 66,
		'choices_list': ['A', 'B', 'C', 'D', 'E'],
		'prompts_list': prompts,
		'layout': 2,
	}]}]}
	output = tmp_path / 'matching_drawings.docx'
	converters.yaml_to_exam_docx.build_document(exam, str(output))
	doc = docx.Document(output)
	assert [p.text.strip() for p in doc.paragraphs if p.style.name == 'Matching Prompt'] == [
		'______ 66. \t______ 67.', '______ 68. \t______ 69.', '______ 70.',
	]
	assert len(doc.inline_shapes) == len(prompts)
	scales = [shape.width.inches / width for shape, width in zip(doc.inline_shapes, widths)]
	assert scales == pytest.approx([scales[0]] * len(widths), rel=1e-5)
	assert doc.inline_shapes[-1].width.inches < 3


#============================================
def test_wide_matching_text_uses_full_width_for_every_prompt() -> None:
	"""Check the rendered text width before assigning matching columns."""
	doc = _make_styled_doc()
	styles = ef_tools.style_loader.for_paper_size(ef_tools.style_loader.load_styles(), 'letter')
	long_prompt = 'A description that requires a full row to display beside its answer blank.'
	prompts = ['short term', 'a second term', long_prompt, 'last term']
	ef_tools.docx_choice_builder.add_matching_prompts(doc, prompts, 10, styles)
	assert [p.text for p in doc.paragraphs] == [
		f'______ {number}. {prompt}' for number, prompt in enumerate(prompts, 10)]


#============================================
def test_add_image_choices_tabbed_emits_no_tables(tmp_path: object) -> None:
	"""The function must not create any docx tables."""
	image_paths = _write_pngs(tmp_path, 4)
	choices = [{"text": "curve", "image": path} for path in image_paths]
	doc = _make_styled_doc()
	ef_tools.docx_choice_builder.add_image_choices_tabbed(
		doc, choices, ef_tools.docx_images.FitSizer(1.0),
	)
	assert len(doc.tables) == 0


#============================================
def test_add_image_choices_tabbed_inlines_one_image_per_choice(tmp_path: object) -> None:
	"""Each choice with an image must produce one inline image in the doc."""
	image_paths = _write_pngs(tmp_path, 3)
	choices = [{"text": "", "image": path} for path in image_paths]
	doc = _make_styled_doc()
	ef_tools.docx_choice_builder.add_image_choices_tabbed(
		doc, choices, ef_tools.docx_images.FitSizer(1.0),
	)
	assert len(doc.inline_shapes) == 3


#============================================
def test_image_question_layout_override_uses_two_choice_rows(tmp_path: object) -> None:
	image_paths = _write_pngs(tmp_path, 4)
	exam = {'sections': [{'questions': [{
		'statement': [{'text': 'Which diagram matches?'}],
		'choices': [{'image': path} for path in image_paths],
		'layout': 2,
	}]}]}
	output = tmp_path / 'two_columns.docx'
	converters.yaml_to_exam_docx.build_document(exam, str(output))
	doc = docx.Document(output)
	rows = [paragraph.text for paragraph in doc.paragraphs
		if paragraph.style.name == 'Choices 2']
	assert rows == ['(A)\t(B)', '(C)\t(D)']
	assert len(doc.inline_shapes) == 4


#============================================
def test_wide_image_choices_stack_at_readable_width(tmp_path: object) -> None:
	"""Wide sequence strips use one full-width row per choice."""
	import PIL.Image
	image_paths = []
	for index in range(4):
		path = tmp_path / f"strip_{index}.png"
		PIL.Image.new("RGB", (1400, 80), color="white").save(path)
		image_paths.append(str(path))
	choices = [{"text": "Repeat count", "image": path} for path in image_paths]
	doc = _make_styled_doc()
	before = len(doc.paragraphs)
	ef_tools.docx_choice_builder.add_image_choices_tabbed(
		doc, choices, ef_tools.docx_images.FitSizer(1.49, 2.0),
		wide_sizer=ef_tools.docx_images.FitSizer(5.6, 2.0),
		wide_image_min_aspect=5.0,
	)
	assert len(doc.paragraphs) - before == 4
	assert len(doc.inline_shapes) == 4
	assert doc.paragraphs[before].text.count("(A)") == 1
	assert "Repeat count" in doc.paragraphs[before].text
	# 1400:80 at a 5.6in width is substantially larger than the old
	# 4-column cap; the test locks the layout decision, not a renderer pixel.
	assert all(shape.width.inches > 5.0 for shape in doc.inline_shapes)


#============================================
def test_add_image_choices_tabbed_renders_letter_prefixes(tmp_path: object) -> None:
	"""The paragraph must contain bold (A) (B) (C) prefix runs in order."""
	image_paths = _write_pngs(tmp_path, 3)
	choices = [{"text": "", "image": path} for path in image_paths]
	doc = _make_styled_doc()
	ef_tools.docx_choice_builder.add_image_choices_tabbed(
		doc, choices, ef_tools.docx_images.FitSizer(1.0),
	)
	# letter prefixes live in the same combined paragraph as the images;
	# search across all paragraphs for the bold-prefix carrier
	prefix_texts = []
	for paragraph in doc.paragraphs:
		texts = [run.text for run in paragraph.runs if run.text.startswith("(")]
		if texts:
			prefix_texts = texts
			break
	# image-bearing choices use no trailing space after the letter so the
	# bold "(A)" hugs the image edge below it
	assert "(A)" in prefix_texts
	assert "(B)" in prefix_texts
	assert "(C)" in prefix_texts


#============================================
def test_add_image_choices_tabbed_mixed_text_and_images(tmp_path: object) -> None:
	"""Choices with no image must not produce an inline shape but still hold a column."""
	image_paths = _write_pngs(tmp_path, 2)
	choices = [
		{"text": "first", "image": image_paths[0]},
		{"text": "no picture", "image": None},
		{"text": "third", "image": image_paths[1]},
	]
	doc = _make_styled_doc()
	ef_tools.docx_choice_builder.add_image_choices_tabbed(
		doc, choices, ef_tools.docx_images.FitSizer(1.0),
	)
	# only the choices that supplied an image are embedded
	assert len(doc.inline_shapes) == 2
	# all three letter columns are still present in the caption paragraph;
	# its index depends on whether an alt-text paragraph was emitted, so
	# search across all paragraphs for the bold-prefix carrier
	prefix_texts = []
	for paragraph in doc.paragraphs:
		texts = [run.text for run in paragraph.runs if run.text.startswith("(")]
		if texts:
			prefix_texts = texts
			break
	# image-bearing choices render "(A)" without trailing space; the
	# text-only choice (B) keeps "(B) " with trailing space before its text
	assert {"(A)", "(B) ", "(C)"}.issubset(set(prefix_texts))


#============================================
def test_wide_mixed_choices_keep_text_only_options(tmp_path: object) -> None:
	"""The wide-image fallback must render plain-text members of a mixed list."""
	import PIL.Image
	wide_path = tmp_path / 'wide_drawing.png'
	PIL.Image.new('RGB', (2240, 272), color='white').save(
		wide_path, dpi=(192, 192))
	choices = [
		{'text': '', 'image': str(wide_path)},
		'plain-text answer',
		{'text': '', 'image': str(wide_path)},
	]
	doc = _make_styled_doc()
	ef_tools.docx_choice_builder.add_image_choices_tabbed(
		doc, choices, ef_tools.docx_images.DrawingSizer(0.7))
	assert len(doc.inline_shapes) == 2
	paragraph_text = [paragraph.text for paragraph in doc.paragraphs]
	assert any('(B) plain-text answer' in text for text in paragraph_text)


#============================================
def test_captioned_mixed_choices_keep_text_only_options(tmp_path: object) -> None:
	"""Long image captions can stack beside ordinary text choices."""
	image_path = _write_pngs(tmp_path, 1)[0]
	caption = 'A long descriptive caption that needs its own choice row.'
	choices = [
		{'text': caption, 'image': image_path},
		'plain-text answer',
	]
	doc = _make_styled_doc()
	ef_tools.docx_choice_builder.add_image_choices_tabbed(
		doc, choices, ef_tools.docx_images.FitSizer(3.4, 2.0))
	assert len(doc.inline_shapes) == 1
	paragraph_text = [paragraph.text for paragraph in doc.paragraphs]
	assert any('(B) plain-text answer' in text for text in paragraph_text)
	assert any(caption in text for text in paragraph_text)


#============================================
def test_image_choice_max_width_per_cols_clamps_5col(tmp_path: object) -> None:
	"""5-col rows must be clamped to IMAGE_CHOICE_MAX_WIDTH_BY_COLS[5]
	even when the caller passes a much larger image_width. Without this
	cap, image E in a 5-col row pushes the cursor past its tab stop and
	the trailing image wraps to a new line."""
	image_paths = _write_pngs(tmp_path, 5)
	choices = [{"text": "", "image": path} for path in image_paths]
	doc = _make_styled_doc()
	# request 3.0" wide images; the per-col cap should clamp to 0.96"
	ef_tools.docx_choice_builder.add_image_choices_tabbed(
		doc, choices, ef_tools.docx_images.FitSizer(3.0, 3.0),
	)
	cap_5col = ef_tools.docx_images.IMAGE_CHOICE_MAX_WIDTH_BY_COLS[5]
	for shape in doc.inline_shapes:
		# rendered width must not exceed the per-col cap (with a small
		# tolerance for the height-bound aspect-preserve path)
		assert shape.width.inches <= cap_5col + 0.01


#============================================
def test_zero_inline_image_margins_sets_dist_attrs_to_zero(tmp_path: object) -> None:
	"""Every inline image emitted by add_image_choices_tabbed must have
	distT/distB/distL/distR set to '0' on its <wp:inline> element. The
	default ~0.125" padding around each image steals visible width and
	breaks the tight column packing this layout relies on."""
	image_paths = _write_pngs(tmp_path, 3)
	choices = [{"text": "", "image": path} for path in image_paths]
	doc = _make_styled_doc()
	ef_tools.docx_choice_builder.add_image_choices_tabbed(
		doc, choices, ef_tools.docx_images.FitSizer(1.0),
	)
	WP = 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
	inline_count = 0
	for shape in doc.inline_shapes:
		for inline in shape._inline.iter('{%s}inline' % WP):
			inline_count += 1
			for attr in ('distT', 'distB', 'distL', 'distR'):
				assert inline.get(attr) == '0', f"{attr}={inline.get(attr)!r}"
	assert inline_count >= 1


#============================================
def test_alt_text_paragraph_skipped_for_placeholder_image_text(tmp_path: object) -> None:
	"""When every choice carries the literal placeholder text 'image',
	the alt-text paragraph must be suppressed -- otherwise the row
	below the images becomes 'image image image image image' which is
	noise. This is the Q26 (histidine) shape in the real exam."""
	image_paths = _write_pngs(tmp_path, 5)
	choices = [{"text": "image", "image": path} for path in image_paths]
	doc = _make_styled_doc()
	before = len(doc.paragraphs)
	ef_tools.docx_choice_builder.add_image_choices_tabbed(
		doc, choices, ef_tools.docx_images.FitSizer(1.0),
	)
	# only the combined paragraph was added; no alt-text paragraph
	assert len(doc.paragraphs) - before == 1


#============================================
def test_alt_text_paragraph_emitted_for_meaningful_alt_text(tmp_path: object) -> None:
	"""When choices carry real captions ('right peak', 'down to up plot',
	etc.), the alt-text paragraph must be emitted below the image row.
	This is the Q80 (enzyme curves) shape in the real exam."""
	image_paths = _write_pngs(tmp_path, 5)
	captions = ["right peak", "down to up", "left peak", "up to down", "middle peak"]
	choices = [
		{"text": cap, "image": path}
		for cap, path in zip(captions, image_paths)
	]
	doc = _make_styled_doc()
	before = len(doc.paragraphs)
	ef_tools.docx_choice_builder.add_image_choices_tabbed(
		doc, choices, ef_tools.docx_images.FitSizer(1.0),
	)
	# combined paragraph + alt-text paragraph = 2 new paragraphs
	assert len(doc.paragraphs) - before == 2
	# the second new paragraph must contain the captions
	alt_para = doc.paragraphs[before + 1]
	alt_text = " ".join(run.text for run in alt_para.runs)
	for cap in captions:
		assert cap in alt_text


#============================================
def test_captioned_images_fill_rows_at_existing_print_size(tmp_path: object) -> None:
	"""Caption and artwork share the same grid and keep their single-choice print size."""
	image_paths = _write_pngs(tmp_path, 5)
	caption = 'Visual representation of test reactions: OO%O'
	choices = [{"text": caption, "image": path} for path in image_paths]
	doc = _make_styled_doc()
	ef_tools.docx_choice_builder.add_image_choices_tabbed(
		doc, choices, ef_tools.docx_images.FitSizer(3.4, 2.0),
	)
	assert [p.text for p in doc.paragraphs] == [
		'(A)\t(B)', caption + '\t' + caption, '(C)\t(D)', caption + '\t' + caption, '(E)', caption]
	assert all(abs(shape.width.inches - 2.0) < 0.001 for shape in doc.inline_shapes)
	assert len(doc.inline_shapes) == 5
	assert all(
		paragraph.style.name == 'Choices 2'
		for paragraph in doc.paragraphs)


#============================================
def test_table_images_share_one_inches_per_pixel(tmp_path: object) -> None:
	"""The relative-precision contract: drawings of different pixel widths
	must all print at the same inches-per-pixel. Fitting them to a box
	instead normalizes their widths, which silently gives each image its
	own text size -- the defect fixed-scale sizing exists to prevent."""
	import PIL.Image
	sizer = ef_tools.docx_images.DrawingSizer(0.7)
	ratios = []
	for pixel_width in (254, 504, 924, 1090):
		png_path = tmp_path / f"table_{pixel_width}.png"
		PIL.Image.new("RGB", (pixel_width, 48), color="white").save(
			png_path, dpi=(192, 192))
		kwargs = sizer.kwargs(str(png_path))
		ratios.append(kwargs['width'].inches / pixel_width)
	assert max(ratios) - min(ratios) < 1e-6
	# 924 px at 192 dpi is 4.8125 in, and 0.7 of that is 3.36875 in
	assert abs(ratios[2] * 924 - 3.36875) < 1e-4


#============================================
def test_table_image_wider_than_column_is_not_clamped(tmp_path: object) -> None:
	"""An oversize drawing overflows the text column on purpose. Clamping
	it would break the shared scale for that one image; the instructor
	resizes those few by hand instead."""
	import PIL.Image
	wide_png = tmp_path / "wide_map.png"
	PIL.Image.new("RGB", (2240, 272), color="white").save(
		wide_png, dpi=(192, 192))
	kwargs = ef_tools.docx_images.DrawingSizer(0.7).kwargs(str(wide_png))
	# 2240 / 192 * 0.7 = 8.1666..., well past the 5.6 in text column
	assert kwargs['width'].inches > 5.6


#============================================
def test_drawing_size_comes_from_the_png_resolution(tmp_path: object) -> None:
	"""A drawing is sized by the resolution it records, so no configured
	value can drift out of sync with the renderer."""
	import PIL.Image
	png_path = tmp_path / "stamped.png"
	PIL.Image.new("RGB", (384, 48), color="white").save(
		png_path, dpi=(192, 192))
	kwargs = ef_tools.docx_images.DrawingSizer(1.0).kwargs(str(png_path))
	# PNG stores resolution in pixels per metre, so 192 dpi round-trips as
	# 191.9986. The residue is far below one EMU of rendered width.
	assert abs(kwargs['width'].inches - 2.0) < 1e-3


#============================================
def test_drawing_without_recorded_resolution_is_rejected(
		tmp_path: object) -> None:
	"""Silently assuming a resolution is what let the DOCX side believe
	96 px/in while the renderer produced 192. A drawing that declares none
	is an error, not a default."""
	import PIL.Image
	png_path = tmp_path / "unstamped.png"
	PIL.Image.new("RGB", (384, 48), color="white").save(png_path)
	with pytest.raises(ValueError):
		ef_tools.docx_images.DrawingSizer(1.0).kwargs(str(png_path))


#============================================
def test_drawings_too_wide_for_their_columns_do_not_fit(
		tmp_path: object) -> None:
	"""A drawing cannot be squeezed into a column, so an oversize row
	reports that it does not fit and the caller stacks it instead."""
	import PIL.Image
	sizer = ef_tools.docx_images.DrawingSizer(0.7)
	choices = []
	for index in range(5):
		png_path = tmp_path / f"panel_{index}.png"
		# 592 px at 192 dpi and 0.7 is 2.16 in, past the 1.13 in 5-col budget
		PIL.Image.new("RGB", (592, 314), color="white").save(
			png_path, dpi=(192, 192))
		choices.append({"text": "", "image": str(png_path)})
	assert sizer.fits_columns(choices, 5) is False
	# a fitted image is scaled into whatever column it gets, so it always fits
	assert ef_tools.docx_images.FitSizer(1.13).fits_columns(choices, 5) is True


#============================================
def test_inline_picture_is_lowered_onto_the_text_midline() -> None:
	"""An inline picture rests its BOTTOM on the baseline, so centering it
	means moving it DOWN by half its height. Raising it instead lifts the
	picture clear of the line and drops the letter prefix to its bottom
	edge, which is the failure this guards."""
	doc = _make_styled_doc()
	run = doc.add_paragraph().add_run()
	ef_tools.docx_images.set_run_baseline_center(run, 1.0, font_size_pt=10.0)
	values = [
		element.get(docx.oxml.ns.qn('w:val'))
		for element in run._element.iter(docx.oxml.ns.qn('w:position'))
	]
	assert len(values) == 1
	# 0.30 * 10pt - (1.0 in * 72 / 2) = 3 - 36 = -33pt = -66 half-points
	assert int(values[0]) == -66


#============================================
def test_row_image_height_picks_smallest_binding_height(tmp_path: object) -> None:
	"""row_image_height must return the minimum rendered height across
	all images so the row stays uniform when source aspect ratios differ.
	Construct two images whose rendered heights DIFFER so a buggy max()
	or `return max_height` cannot pass: the wide image (width-bound)
	produces 0.25, the tall image (height-bound) produces 1.0; the
	correct minimum is 0.25."""
	import PIL.Image
	# wide image (w:h = 4:1): width-bound -> h_at_max_w = 1.0 * 1/4 = 0.25
	wide_png = tmp_path / "wide.png"
	PIL.Image.new("RGB", (400, 100), color="white").save(wide_png)
	# tall image (w:h = 1:4): height-bound -> capped at max_height = 1.0
	tall_png = tmp_path / "tall.png"
	PIL.Image.new("RGB", (100, 400), color="white").save(tall_png)
	choices = [
		{"text": "", "image": str(wide_png)},
		{"text": "", "image": str(tall_png)},
	]
	# the wide image is the binding constraint; min(0.25, 1.0) = 0.25
	result = ef_tools.docx_images.FitSizer(1.0, 1.0).row_height(choices)
	assert abs(result - 0.25) < 0.001


#============================================
def test_drawing_sizer_declines_to_unify_row_heights(tmp_path: object) -> None:
	"""A uniform row height would rescale each drawing by a different
	factor, reintroducing per-image text sizes. The drawing sizer reports
	no row height so each drawing keeps its own size."""
	import PIL.Image
	choices = []
	for pixel_width in (300, 900):
		png_path = tmp_path / f"strip_{pixel_width}.png"
		PIL.Image.new("RGB", (pixel_width, 48), color="white").save(
			png_path, dpi=(192, 192))
		choices.append({"text": "", "image": str(png_path)})
	assert ef_tools.docx_images.DrawingSizer(0.7).row_height(choices) is None


#============================================
def test_direct_picture_insertion_zeroes_distances(tmp_path: object) -> None:
	"""Statement and unsized images must receive the same zero margins as choices."""
	doc = _make_styled_doc()
	image_path = _write_pngs(tmp_path, 1)[0]
	ef_tools.docx_images.add_picture(doc.add_paragraph().add_run(), image_path)
	assert all(doc.inline_shapes[0]._inline.get(name) == '0'
		for name in ('distT', 'distB', 'distL', 'distR'))


#============================================
def test_wide_setup_enlargement_respects_print_scale_and_margins(tmp_path: object) -> None:
	"""Compact setups stop at double size, while large diagrams reach the page margins."""
	import PIL.Image
	capture = tmp_path / 'capture.svg'
	capture.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="192px" height="36px"/>')
	icon = tmp_path / 'icon.png'
	PIL.Image.new('RGB', (96, 20)).save(icon)
	map_image = tmp_path / 'map.png'
	PIL.Image.new('RGB', (1200, 160)).save(map_image, dpi=(150, 150))
	blocks = [
		{'image': str(capture), 'html_table': '<table></table>'},
		{'image': str(icon)}, {'image': str(map_image)}]
	questions = [{'statement': [{'text': 'Read the diagram.'}, block]} for block in blocks]
	path = tmp_path / 'widths.docx'
	converters.yaml_to_exam_docx.build_document({'sections': [{'questions': questions}]}, str(path))
	doc = docx.Document(path)
	page = doc.sections[0]
	printable = (page.page_width - page.left_margin - page.right_margin) / 914400
	scale = ef_tools.style_loader.load_styles()['page']['table_image_scale']
	assert [shape.width.inches for shape in doc.inline_shapes] == pytest.approx(
		[2 * 2 * scale, 2, printable])


#============================================
def test_paired_setup_tables_use_body_size_and_report_placed_fonts(tmp_path: object) -> None:
	"""Table font checks use the size in the Word document after layout."""
	capture = tmp_path / 'tables.svg'
	capture.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="480px" height="180px" '
		'data-ef-table-fonts="1 12 16"/>')
	compact = tmp_path / 'compact.svg'
	compact.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="192px" height="36px" '
		'data-ef-table-fonts="0 12 20"/>')
	path = tmp_path / 'exam.docx'
	data = {'sections': [{'questions': [
		{'statement': [{'text': 'Read both tables.'}, {'image': str(capture)}]},
		{'statement': [{'text': 'Read the compact table.'},
			{'image': str(compact), 'html_table': '<table></table>'}]},
		{'statement': [{'text': 'Read the data tables.'},
			{'image': str(capture), 'data_table': True}]}]}]}
	converters.yaml_to_exam_docx.build_document(data, str(path))
	sizes = ef_tools.style_loader.load_styles()['sizes']
	normal_size = sizes['normal']
	data_minimum = sizes['data_table_minimum']
	widths = [shape.width.inches for shape in docx.Document(path).inline_shapes]
	assert widths == pytest.approx([480 * normal_size / (16 * 72), 2,
		480 * data_minimum / (12 * 72)])
	report = tmp_path / 'font-sizes.csv'
	assert ef_tools.table_fonts.write_report(str(path), str(report), 9) == 1
	assert f'1,tables.svg,{normal_size * 12 / 16:.1f},{normal_size:.1f},below 9 pt' in report.read_text()
