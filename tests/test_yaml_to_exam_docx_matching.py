"""Smoke test for matching-question rendering in yaml_to_exam_docx.

Exercises the prompts_list/choices_list path end-to-end by feeding a tiny
synthetic YAML structure through build_document and inspecting the output.
"""

import pytest
import docx

import yaml_to_exam_docx


#============================================
def _matching_yaml() -> dict:
	"""Synthetic exam_data with a single 3-prompt matching question."""
	exam_data = {
		'title': 'Test Exam',
		'date': '2026-05-06',
		'sections': [
			{
				'heading': 'Section A',
				'questions': [
					{
						'statement': [{'text': 'Match each term with its definition.'}],
						'prompts_list': [
							'<b>alpha</b>',
							'<b>beta</b>',
							'<b>gamma</b>',
						],
						'choices_list': [
							'first definition',
							'second definition',
							'third definition',
						],
					},
				],
			},
		],
	}
	return exam_data


#============================================
def test_matching_renders_choices_before_prompts(tmp_path: object) -> None:
	"""Lettered choices_list must render before numbered prompt blanks.

	Compares paragraph indices (not character offsets) so a stray '(A)'
	or '______ 1.' in the question statement cannot give a false positive.
	"""
	exam_data = _matching_yaml()
	output_path = tmp_path / "matching_order.docx"
	yaml_to_exam_docx.build_document(exam_data, str(output_path))
	doc = docx.Document(str(output_path))
	# index of the first paragraph that starts with the choices block
	choices_para = next(i for i, p in enumerate(doc.paragraphs) if p.text.startswith('(A)'))
	# index of the first numbered prompt blank
	prompt_para = next(i for i, p in enumerate(doc.paragraphs) if p.text.startswith('______ 1.'))
	assert choices_para < prompt_para
	choice_text = '\n'.join(p.text for p in doc.paragraphs[choices_para:prompt_para])
	assert all(label in choice_text for label in ('(A)', '(B)', '(C)', 'first definition'))
	assert any('/ 1.5 pts' in p.text for p in doc.paragraphs)


#============================================
def test_plain_matching_prompts_share_two_columns(tmp_path: object) -> None:
	"""Simple numbered blanks pair on one row, with an odd final prompt below."""
	exam_data = _matching_yaml()
	output_path = tmp_path / "matching_two_columns.docx"
	yaml_to_exam_docx.build_document(exam_data, str(output_path))
	doc = docx.Document(str(output_path))
	prompt_paras = [
		paragraph for paragraph in doc.paragraphs
		if paragraph.style.name == 'Matching Prompt'
	]
	assert len(prompt_paras) == 2
	assert '______ 1.' in prompt_paras[0].text
	assert '______ 2.' in prompt_paras[0].text
	assert '______ 3.' in prompt_paras[1].text
	assert '\t' in prompt_paras[0].text
	assert prompt_paras[0].paragraph_format.keep_with_next is True
	assert prompt_paras[1].paragraph_format.keep_with_next is False


#============================================
def test_question_statement_follow_paragraph_uses_compact_style(tmp_path: object) -> None:
	"""A hard-break continuation of a stem uses Question Follow."""
	exam_data = _matching_yaml()
	exam_data['sections'][0]['questions'].insert(0, {
		'statement': [{'text': 'A preceding question.'}],
		'choices': ['one', 'two', 'three'],
	})
	exam_data['sections'][0]['questions'][1]['statement'] = [{
		'text': 'Match each term.<br/>Use each answer once.'}]
	output_path = tmp_path / "matching_follow.docx"
	yaml_to_exam_docx.build_document(exam_data, str(output_path))
	doc = docx.Document(str(output_path))
	question_paras = [
		paragraph for paragraph in doc.paragraphs
		if paragraph.text.startswith('Q2-4.') or paragraph.text == 'Use each answer once.'
	]
	assert [paragraph.style.name for paragraph in question_paras[:2]] == [
		'Question Heading', 'Question Follow']


#============================================
def test_legacy_matching_terms_key_raises(tmp_path: object) -> None:
	"""Legacy `matching_terms` schema must error loudly, not silently render."""
	exam_data = {
		'title': 'Legacy',
		'date': '2026-05-06',
		'sections': [{
			'heading': 'Section A',
			'questions': [{
				'statement': [{'text': 'Match.'}],
				'matching_terms': ['a', 'b'],
			}],
		}],
	}
	output_path = tmp_path / "legacy.docx"
	with pytest.raises(ValueError, match="matching_terms"):
		yaml_to_exam_docx.build_document(exam_data, str(output_path))


#============================================
def test_matching_question_advances_counter_by_prompt_span(tmp_path: object) -> None:
	"""A 3-prompt matching block followed by a question numbers the next as 4."""
	exam_data = _matching_yaml()
	exam_data['sections'][0]['questions'].append({
		'statement': [{'text': 'A regular MC question.'}],
		'choices': ['one', 'two', 'three', 'four'],
	})
	output_path = tmp_path / "matching_counter.docx"
	yaml_to_exam_docx.build_document(exam_data, str(output_path))
	doc = docx.Document(str(output_path))
	body_text = "\n".join(p.text for p in doc.paragraphs)
	assert 'Q1-3.' in body_text
	# next question after the 3-prompt span must be numbered 4
	assert '4. A regular MC question.' in body_text


#============================================
def test_builder_rejects_scalar_statement_schema(tmp_path: object) -> None:
	"""The renderer refuses obsolete scalar statements instead of guessing."""
	exam_data = {
		'title': 'Invalid schema',
		'date': '2026-09-22',
		'sections': [{'questions': [{
			'statement': 'This question uses the obsolete scalar shape.',
			'choices': ['yes', 'no'],
		}]}],
	}
	with pytest.raises(TypeError, match='ordered list'):
		yaml_to_exam_docx.build_document(exam_data, str(tmp_path / 'invalid.docx'))


#============================================
def _short_document(document_type: str = 'exam', sections: list | None = None) -> dict:
	"""Return a tiny document whose chrome is easy to inspect."""
	if sections is None:
		sections = [{
			'heading': 'Practice section',
			'chapter': 'Unordered tetrads',
			'questions': [{'statement': [{'text': 'Solve this practice problem.'}]}],
		}]
	return {
		'title': 'Unordered Tetrads Handout',
		'date': '2026-10-30',
		'document_type': document_type,
		'sections': sections,
	}


#============================================
def test_handout_omits_student_score_and_single_section_chrome(tmp_path: object) -> None:
	"""A one-section handout has its title and questions but no grading boilerplate."""
	output_path = tmp_path / 'handout.docx'
	yaml_to_exam_docx.build_document(_short_document('handout'), str(output_path))
	doc = docx.Document(str(output_path))
	body_text = '\n'.join(paragraph.text for paragraph in doc.paragraphs)
	header_text = '\n'.join(paragraph.text for paragraph in doc.sections[0].header.paragraphs)
	assert 'Unordered Tetrads Handout' in body_text
	assert 'Solve this practice problem.' in body_text
	assert 'Full Name:' not in body_text
	assert 'Final Score' not in body_text
	assert 'First Name:' not in header_text
	assert 'Practice section' not in body_text
	assert 'Unordered tetrads' not in body_text


#============================================
def test_multi_section_handout_keeps_section_labels(tmp_path: object) -> None:
	"""Handouts suppress only a lone section label, not useful multi-section structure."""
	sections = [
		{'heading': 'Part one', 'questions': [{'statement': [{'text': 'First.'}]}]},
		{'chapter': 'Part two', 'questions': [{'statement': [{'text': 'Second.'}]}]},
	]
	output_path = tmp_path / 'multi_handout.docx'
	yaml_to_exam_docx.build_document(_short_document('handout', sections), str(output_path))
	body_text = '\n'.join(paragraph.text for paragraph in docx.Document(str(output_path)).paragraphs)
	assert 'Part one' in body_text
	assert 'Part two' in body_text


#============================================
def test_exam_document_retains_grading_chrome_and_single_section_label(tmp_path: object) -> None:
	"""Default exam documents retain their long-standing title and section treatment."""
	output_path = tmp_path / 'exam.docx'
	yaml_to_exam_docx.build_document(_short_document(), str(output_path))
	doc = docx.Document(str(output_path))
	body_text = '\n'.join(paragraph.text for paragraph in doc.paragraphs)
	header_text = '\n'.join(paragraph.text for paragraph in doc.sections[0].header.paragraphs)
	assert 'Full Name:' in body_text
	assert 'Final Score' in body_text
	assert 'First Name:' in header_text
	assert 'Practice section' in body_text
	assert 'Unordered tetrads' in body_text
