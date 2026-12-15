"""Protect the printed Disney matching orientation and answer key."""

import docx

import builders.add_exam_fun_points_page
import ef_tools.docx_builder
import ef_tools.style_loader


def test_disney_titles_are_choices_and_key_maps_numbered_clues() -> None:
	document = docx.Document()
	styles = ef_tools.style_loader.for_paper_size(ef_tools.style_loader.load_styles(), 'letter')
	ef_tools.docx_builder.setup_styles(document, styles)
	record = {
		'question': {'prompts_list': [f'Plot clue {i}' for i in range(10)],
			'choices_list': [f'Movie {i}' for i in range(10)]},
		'answer': {'letters': list('BCDEFGHIJA')},
	}
	letters = builders.add_exam_fun_points_page.add_disney_matching(document, record, styles)
	assert letters == list('BCDEFGHIJA')
	assert 'Get at least 8 of 10 correct' in document.paragraphs[0].text
	assert document.paragraphs[0].runs[0].style.name == 'Question Number'
	assert '(at least 8 of 10)' in builders.add_exam_fun_points_page.format_disney_key(letters)
	choices = [choice for p in document.paragraphs if p.style.name.startswith('Choices ')
		for choice in p.text.split('\t')]
	assert choices == [f'({letter}) Movie {i}' for i, letter in enumerate('ABCDEFGHIJ')]
	prompts = [prompt for p in document.paragraphs if p.style.name == 'Matching Prompt'
		for prompt in p.text.split('\t')]
	assert prompts == [f'______ {i + 1}. Plot clue {i}' for i in range(10)]
