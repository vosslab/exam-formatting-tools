"""Protect the printed Disney matching orientation and answer key."""

import docx

import builders.add_exam_fun_points_page
import ef_tools.docx_builder
import ef_tools.style_loader


def test_disney_titles_are_choices_and_key_maps_numbered_clues() -> None:
	document = docx.Document()
	ef_tools.docx_builder.setup_styles(document, ef_tools.style_loader.load_styles())
	record = {
		'question': {'prompts_list': [f'Plot clue {i}' for i in range(12)],
			'choices_list': [f'Movie {i}' for i in range(12)]},
		'answer': {'letters': list('BCDEFGHIJKLA')},
	}
	letters = builders.add_exam_fun_points_page.add_disney_matching(document, record)
	assert letters == list('BCDEFGHIJKLA')
	choices = [p.text for p in document.paragraphs if p.style.name == 'Choices 2']
	assert len(choices) == 6
	assert choices[0] == '(A) Movie 0\t(B) Movie 1'
	style = document.styles['Fun Points Matching Prompt']
	assert style.base_style.name == 'Matching Prompt'
	assert style.paragraph_format.line_spacing is None
	assert [p.text for p in document.paragraphs if p.style == style] == [
		f'______ {i + 1}. Plot clue {i}' for i in range(12)]
