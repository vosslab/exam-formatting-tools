"""Measure the same text and formatting that the DOCX choice emitter uses."""

import docx
import ef_tools.docx_builder
import ef_tools.docx_choice_builder
import ef_tools.choice_measurement
import ef_tools.style_loader


#============================================
def test_complete_formatted_answer_measurement(monkeypatch: object) -> None:
	"""Labels, decoded entities, bold, italic, code, and small text reach measurement."""
	calls = []

	def measure(text: str, family: str, size: float,
			bold: bool = False, italic: bool = False) -> float:
		calls.append((text, family, size, bold, italic))
		return len(text) * size

	monkeypatch.setattr(ef_tools.choice_measurement, 'text_width', measure)
	styles = ef_tools.style_loader.load_styles()
	widths = ef_tools.choice_measurement.choice_widths([
		'<b>W&amp;</b><i>x</i><code>AT</code><small>tiny</small>'], styles, 'Condensed')
	assert widths == [122]
	assert calls[0] == ('(A) ', 'Condensed', 10, True, False)
	assert ('W&', 'Condensed', 10, True, False) in calls
	assert ('x', 'Condensed', 10, False, True) in calls
	assert ('AT', styles['fonts']['monospace'], 10, False, False) in calls
	assert ('tiny', 'Condensed', 8, False, False) in calls
	assert ef_tools.choice_measurement.choice_widths([
		'<span style="color: #ff0000;">abc</span>'], styles) == [70]


#============================================
def test_explicit_layout_bypasses_measurement() -> None:
	"""Instructor layout choices remain authoritative, including a vertical stack."""
	document = docx.Document()
	styles = ef_tools.style_loader.for_paper_size(ef_tools.style_loader.load_styles(), 'letter')
	ef_tools.docx_builder.setup_styles(document, styles)
	ef_tools.docx_choice_builder.add_text_choices(document, {'layout': 1}, ['short', 'short'], {})
	assert [p.text for p in document.paragraphs] == ['(A) short', '(B) short']


def test_long_final_option_uses_its_own_row() -> None:
	"""A long distractor can use the full width after a row of four short answers."""
	document = docx.Document()
	styles = ef_tools.style_loader.for_paper_size(ef_tools.style_loader.load_styles(), 'letter')
	ef_tools.docx_builder.setup_styles(document, styles)
	long_answer = 'A longer explanation for the final alternative. ' * 2
	ef_tools.docx_choice_builder.add_text_choices(
		document, {}, ['one', 'two', 'three', 'four', long_answer], styles)
	assert [p.text for p in document.paragraphs] == [
		'(A) one\t(B) two\t(C) three\t(D) four', '(E) ' + long_answer]
	assert document.paragraphs[0].style.name == 'Choices 4'


#============================================
def test_lone_pair_in_vertical_bank_uses_one_shared_left_edge() -> None:
	"""A single right-column choice can be missed among full-width definitions."""
	document = docx.Document()
	styles = ef_tools.style_loader.for_paper_size(ef_tools.style_loader.load_styles(), 'letter')
	ef_tools.docx_builder.setup_styles(document, styles)
	choices = [
		'a distinct variant of a character of an organism, such as short or long stems in plants',
		'presence of two different gene copies',
		'this allele is hidden by another allele when both alleles are present',
		'variants of a gene, for example A or a',
		'the manifestation of DNA as all observable traits',
	]
	ef_tools.docx_choice_builder.add_text_choices(document, {}, choices, styles)
	assert [p.text for p in document.paragraphs] == [
		f'({letter}) {choice}' for letter, choice in zip('ABCDE', choices)]


#============================================
def test_font_resolution_preserves_variable_instance(monkeypatch: object) -> None:
	"""Measuring the default variable face instead of its bold instance undercounts width."""
	calls = []

	def resolve(command: list, text: bool) -> str:
		calls.append(command)
		return '/installed/font.ttf\n393216'

	def open_font(path: str, size: int, index: int) -> tuple:
		return path, size, index

	monkeypatch.setattr(ef_tools.choice_measurement.subprocess, 'check_output', resolve)
	monkeypatch.setattr(ef_tools.choice_measurement.PIL.ImageFont, 'truetype', open_font)
	ef_tools.choice_measurement.load_font.cache_clear()
	font = ef_tools.choice_measurement.load_font('Example Face', True, False)
	assert font == ('/installed/font.ttf', 1000, 393216)
	assert calls[0][-1] == 'Example Face:weight=bold:slant=roman'
	ef_tools.choice_measurement.load_font.cache_clear()
