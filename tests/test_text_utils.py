"""Test text_utils module."""

import ef_tools.text_utils


#============================================
def test_strip_number_prefix_parenthesis() -> None:
	"""Test stripping number with parenthesis prefix."""
	result = ef_tools.text_utils.strip_number_prefix("22) Which of the following")
	assert result == "Which of the following"


#============================================
def test_parse_rich_text_subscript() -> None:
	"""Test subscript tag parsing."""
	result = ef_tools.text_utils.parse_rich_text("H<sub>2</sub>O")
	assert result == [
		("H", frozenset()),
		("2", frozenset({"sub"})),
		("O", frozenset()),
	]


#============================================
def test_parse_rich_text_code_and_tt_use_monospace_tag() -> None:
	"""Code and legacy teletype markup share the monospace tag."""
	result = ef_tools.text_utils.parse_rich_text(
		"<code>ATGC</code> <tt>GCTA</tt>")
	assert result == [
		("ATGC", frozenset({"code"})),
		(" ", frozenset()),
		("GCTA", frozenset({"code"})),
	]


#============================================
def test_parse_rich_text_normalizes_bare_hex_color() -> None:
	"""Producer-side bare three-digit hex becomes canonical RGB color."""
	result = ef_tools.text_utils.parse_rich_text(
		'<span style="color: f03;">X</span>')
	assert result == [('X', frozenset({'color:#ff0033'}))]


#============================================
def test_parse_rich_text_break_tag() -> None:
	"""Test that HTML break tags become line break segments."""
	result = ef_tools.text_utils.parse_rich_text("one<br/>two")
	assert result == [
		("one", frozenset()),
		("\n", frozenset()),
		("two", frozenset()),
	]


#============================================
def test_choice_visible_text_strips_supported_inline_tags() -> None:
	"""Inline tags strip to their inner text without the markup."""
	result = ef_tools.text_utils.choice_visible_text("H<sub>2</sub>O")
	assert result == "H2O"


#============================================
def test_choice_visible_text_image_only_dict_returns_empty() -> None:
	"""An image-only choice contributes no visible text."""
	result = ef_tools.text_utils.choice_visible_text({"image": "image.png"})
	assert result == ""


#============================================
def test_choice_visible_width_relationships() -> None:
	"""Wide glyphs score higher than narrow ones; entities below raw len."""
	wide = ef_tools.text_utils.choice_visible_width("MMMM")
	narrow = ef_tools.text_utils.choice_visible_width("iiii")
	assert wide > narrow
	raw = "C &#8801; C"
	assert ef_tools.text_utils.choice_visible_width(raw) < len(raw)
