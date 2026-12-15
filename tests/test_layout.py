"""Choice selection checks measured widths against real tab slots."""

import pytest

import ef_tools.layout
import ef_tools.style_loader


#============================================
@pytest.mark.parametrize('widths,expected', [
	([110] * 5, (3, 3)),
	([125] * 4, (2, 2)),
	([300] * 2, (1, 1)),
])
def test_measured_layout_retains_balanced_rows(widths: list, expected: tuple) -> None:
	"""Unsafe dense layouts fall back to balanced rows or a vertical stack."""
	styles = ef_tools.style_loader.for_paper_size(ef_tools.style_loader.load_styles(), 'letter')
	assert ef_tools.layout.auto_layout_for_choices(widths, styles) == expected


#============================================
def test_each_column_and_last_column_are_checked() -> None:
	"""The rightmost slot and each answer's actual position determine fit."""
	styles = ef_tools.style_loader.for_paper_size(ef_tools.style_loader.load_styles(), 'letter')
	styles['layout_tab_stops'][3] = [1.0, 6.0]
	assert ef_tools.layout.auto_layout_for_choices([50, 200, 80], styles) == (3, 3)
	assert ef_tools.layout.auto_layout_for_choices([200, 50, 80], styles) == (1, 1)
	assert ef_tools.layout.auto_layout_for_choices([50, 50, 100], styles) == (1, 1)


#============================================
def test_paper_width_and_gap_change_fit() -> None:
	"""A borderline Letter layout cannot silently overrun narrower A4 slots."""
	styles = ef_tools.style_loader.load_styles()
	letter = ef_tools.style_loader.for_paper_size(styles, 'letter')
	a4 = ef_tools.style_loader.for_paper_size(styles, 'a4')
	assert ef_tools.layout.auto_layout_for_choices([248, 248], letter) == (2, 2)
	assert ef_tools.layout.auto_layout_for_choices([248, 248], a4) == (1, 1)


#============================================
@pytest.mark.parametrize('widths,rows', [
	([300, 100, 100, 300], [(1, 1)] * 4),
	([120, 120, 120, 190, 190], [(3, 3), (2, 2)]),
	([110, 110, 110, 110, 300], [(4, 4), (1, 1)]),
])
def test_choice_rows_keep_multi_column_choices_together(widths: list, rows: list) -> None:
	"""Allow adjacent groups and a final remainder, while avoiding buried choices."""
	styles = ef_tools.style_loader.for_paper_size(ef_tools.style_loader.load_styles(), 'letter')
	preferred, _ = ef_tools.layout.auto_layout_for_choices(widths, styles)
	assert ef_tools.layout.choice_rows(widths, styles, preferred) == rows


#============================================
@pytest.mark.parametrize('widths,preferred,rows', [
	([145, 145, 145, 180], 4, [(2, 2), (2, 2)]),
	([110, 110, 110, 110, 175], 4, [(3, 3), (2, 2)]),
])
def test_choice_rows_prefer_balance_over_a_singleton(widths: list, preferred: int, rows: list) -> None:
	"""Balance rows when a wider final choice prevents a single row."""
	styles = ef_tools.style_loader.for_paper_size(ef_tools.style_loader.load_styles(), 'letter')
	assert ef_tools.layout.choice_rows(widths, styles, preferred) == rows
