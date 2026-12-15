"""Protect synthetic BBQ-to-YAML workflows without QPM rendering."""

import io
import json
import pathlib
import sys
import types

import docx
import PIL.Image
import pytest
import yaml

import bbq_to_exam_yaml
import bbq_tasks_to_exam_yaml
import ef_tools.bbq_parse
import ef_tools.bbq_tasks
import ef_tools.question_utils
import yaml_to_exam_docx


#============================================
class FakeRenderer:
	"""Context-manager renderer double for converter integration tests."""

	def __init__(self) -> None:
		self.calls = []

	def __enter__(self) -> 'FakeRenderer':
		return self

	def __exit__(self, exc_type: object, exc_value: object,
			traceback: object) -> bool:
		return False

	def render(self, html: str, targets: dict, base_url: str = '',
			label: str = 'HTML') -> dict:
		self.calls.append((html, targets, base_url, label))
		buffer = io.BytesIO()
		PIL.Image.new('RGB', (1200, 600), color='white').save(
			buffer, format='PNG', dpi=(600, 600))
		return {selector: buffer.getvalue() for selector in targets}


#============================================
def test_task_csv_aliases_reach_exam_yaml_and_docx(
		tmp_path: pathlib.Path, monkeypatch: object) -> None:
	"""YMATCH and YWHICH each become one rendered question from a fake bank."""
	problem_root = tmp_path / 'biology-problems' / 'problems'
	matching_script = problem_root / 'matching_sets' / 'yaml_match_to_bbq.py'
	which_script = problem_root / 'matching_sets' / 'yaml_which_one_mc_to_bbq.py'
	matching_script.parent.mkdir(parents=True)
	matching_script.write_text('# synthetic generator')
	which_script.write_text('# synthetic generator')
	task_csv = tmp_path / 'tasks.csv'
	task_csv.write_text(
		'subject,topic,script,flags,input,layout\n'
		'genetics,genetic_disorders,YMATCH,,,\n'
		'genetics,genetic_disorders,YWHICH,,,1\n',
		encoding='utf-8')
	settings_path = tmp_path / 'settings.yml'
	settings_path.write_text(yaml.safe_dump({
		'paths': {'bp_root': str(problem_root)},
		'script_aliases': {'YMATCH': str(matching_script), 'YWHICH': str(which_script)},
	}), encoding='utf-8')
	lines = {
		'yaml_match_to_bbq.py': 'MAT\t<p>Match the terms.</p>\tFirst prompt\tFirst answer\tSecond prompt\tSecond answer',
		'yaml_which_one_mc_to_bbq.py': (
			'MC\t<p>Which statement is correct?</p>\tCorrect choice\tCorrect\tOther choice\tIncorrect'),
	}
	def fake_generate_question(task: dict, pythonpath: str, reject_fn: object,
			math_renderer: object = None, handout: bool = False) -> tuple:
		return ef_tools.bbq_parse.parse_bbq_line(lines[pathlib.Path(task['script']).name], math_renderer), ''
	renderer = FakeRenderer()
	monkeypatch.setattr(bbq_tasks_to_exam_yaml.ef_tools.html_renderer,
		'HtmlRenderer', lambda: renderer)
	monkeypatch.setattr(ef_tools.bbq_tasks, 'generate_question', fake_generate_question)
	monkeypatch.setattr(ef_tools.bbq_parse.random, 'sample',
		lambda population, count: list(population)[:count])
	yaml_path = tmp_path / 'quiz.yml'
	monkeypatch.setattr(sys, 'argv', [
		'bbq_tasks_to_exam_yaml.py', '-i', str(task_csv), '-s', str(settings_path),
		'-o', str(yaml_path), '--quiz', '--title', 'Synthetic task quiz', '--points', '2.5'])
	bbq_tasks_to_exam_yaml.main()
	exam_data = yaml.safe_load(yaml_path.read_text(encoding='utf-8'))
	questions = exam_data['sections'][0]['questions']
	assert exam_data['total_points'] == 2.5
	assert questions[0]['prompts_list'] == ['First prompt', 'Second prompt']
	assert questions[1]['choices'] == ['Correct choice', 'Other choice']
	assert questions[1]['layout'] == 1
	docx_path = tmp_path / 'quiz.docx'
	yaml_to_exam_docx.build_document(exam_data, str(docx_path), base_dir=str(tmp_path))
	assert any('Match the terms.' in paragraph.text for paragraph in docx.Document(docx_path).paragraphs)


#============================================
def test_both_bbq_entry_points_use_native_renderer_for_visual_media(
		tmp_path: pathlib.Path, monkeypatch: object) -> None:
	"""Task CSV and saved BBQ input both save native-renderer PNG captures."""
	line = ('MC\t<p>ef90</p><p>Choose.</p>'
		'\t<table><tr><td>diagram</td></tr></table>\tCorrect\tOther\tIncorrect')
	renderer = FakeRenderer()
	def fake_generate_question(task: dict, pythonpath: str, reject_fn: object,
			math_renderer: object = None, handout: bool = False) -> tuple:
		return ef_tools.bbq_parse.parse_bbq_line(line, math_renderer), ''
	monkeypatch.setattr(bbq_tasks_to_exam_yaml.ef_tools.html_renderer,
		'HtmlRenderer', lambda: renderer)
	monkeypatch.setattr(ef_tools.bbq_tasks, 'generate_question', fake_generate_question)
	sections, _answers, _sources, skipped = bbq_tasks_to_exam_yaml.collect_questions(
		[{'label': 'diagram.py', 'topic': 'drawings'}], '', lambda question: '',
		str(tmp_path / 'task_files'))
	choice_path = sections[0]['questions'][0]['choices'][0]['image']
	with PIL.Image.open(tmp_path / choice_path) as image:
		assert abs(image.info['dpi'][0] - 600) < 0.1
	assert skipped == []
	input_path = tmp_path / 'saved.txt'
	input_path.write_text(line, encoding='utf-8')
	yaml_path = tmp_path / 'saved.yml'
	monkeypatch.setattr(bbq_to_exam_yaml.ef_tools.html_renderer,
		'HtmlRenderer', lambda: renderer)
	monkeypatch.setattr(sys, 'argv', ['bbq_to_exam_yaml.py', '-i', str(input_path), '-o', str(yaml_path)])
	bbq_to_exam_yaml.main()
	exam_data = yaml.safe_load(yaml_path.read_text(encoding='utf-8'))
	image_path = exam_data['sections'][0]['questions'][0]['choices'][0]['image']
	with PIL.Image.open(tmp_path / image_path) as image:
		assert abs(image.info['dpi'][0] - 600) < 0.1
	assert len(renderer.calls) == 2


#============================================
def test_saved_bbq_handout_marks_document_type() -> None:
	"""The saved-BBQ handout flag persists its document rendering intent in YAML."""
	exam_data = bbq_to_exam_yaml.build_exam_dict([], 'Practice', handout=True)
	assert exam_data['document_type'] == 'handout'


#============================================
@pytest.mark.parametrize('setup_table', ['', '<table><tr><td>Shared data.</td></tr></table>'])
def test_chain_preserves_setup_and_keyed_parts(
		tmp_path: pathlib.Path, monkeypatch: object, setup_table: str) -> None:
	"""An explicit setup and ordered answer bank reach print as one keyed section."""
	genotype = (
		'<span style="font-family: monospace;">'
		'<span style="color: #004d00;">AB</span>cd</span>')
	chain = {
		'setup_html': '<p>Shared evidence.</p>' + setup_table + '<p>Read all of the evidence.</p>',
		'parts': [
			{'kind': 'MC', 'stem_html': '<p>Choose one.</p>',
				'choices_html': [genotype, 'Second'], 'answer_indices': [1]},
			{'kind': 'MATCH', 'stem_html': '<p>Match these.</p>',
				'choices_html': [
					'Option A', '<table><tr><td>Distractor diagram</td></tr></table>', 'Option C'],
				'prompts_html': ['Prompt one', 'Prompt two', 'Prompt three'], 'answer_indices': [2, 0, 2]},
			{'kind': 'MA', 'stem_html': '<p>Choose all that apply.</p>',
				'choices_html': ['One', 'Two', 'Three'], 'answer_indices': [0, 2]},
		],
	}
	settings = {'paths': {'bp_root': str(tmp_path)}, 'script_aliases': {}}
	for script in ('before.py', 'cross.py', 'after.py'):
		(tmp_path / script).touch()
	csv_path = tmp_path / 'tasks.csv'
	csv_path.write_text(
		'subject,topic,script,flags,input\n'
		'genetics,crosses,before.py,,\n'
		'genetics,crosses,cross.py,,\n'
		'genetics,crosses,after.py,,\n', encoding='utf-8')

	def fake_run(command: list, *, cwd: str, **kwargs: object) -> types.SimpleNamespace:
		script = pathlib.Path(command[1]).stem
		if script == 'cross':
			artifact = {'schema_version': 1, 'chains': [chain]}
			(pathlib.Path(cwd) / 'bpq-cross-chains.json').write_text(
				json.dumps(artifact), encoding='utf-8')
		else:
			(pathlib.Path(cwd) / f'bbq-{script}-questions.txt').write_text(
				f'MC\t<p>{script.title()}?</p>\tYes\tCorrect\tNo\tIncorrect', encoding='utf-8')
		return types.SimpleNamespace(returncode=0)

	monkeypatch.setattr(ef_tools.bbq_tasks, 'subprocess', types.SimpleNamespace(run=fake_run))
	monkeypatch.setattr(bbq_tasks_to_exam_yaml.ef_tools.html_renderer, 'HtmlRenderer', FakeRenderer)
	tasks = ef_tools.bbq_tasks.load_tasks(str(csv_path), settings)
	sections, answers, sources, skipped = bbq_tasks_to_exam_yaml.collect_questions(
		tasks, '', bbq_tasks_to_exam_yaml.reject_exam, str(tmp_path / 'exam_files'))
	assert not skipped
	assert [len(section['questions']) for section in sections] == [1, 3, 1]
	assert sources == ['before.py', 'cross.py', 'cross.py', 'cross.py', 'after.py']
	setup = sections[1]['setup']
	assert setup[0] == {'text': '<strong>Questions 2&ndash;6</strong>'}
	assert [line for block in setup[1:] for line in block.get('text', '').splitlines()] == [
		'Shared evidence.', 'Read all of the evidence.']
	if setup_table:
		assert (tmp_path / setup[2]['image']).is_file()
		assert setup[3] == {'text': 'Read all of the evidence.'}
	mc, match, ma = sections[1]['questions']
	assert mc['choices'] == [genotype, 'Second']
	assert ma['choices'] == ['One', 'Two', 'Three']
	assert match['prompts_list'] == ['Prompt one', 'Prompt two', 'Prompt three']
	assert match['choices_list'][::2] == ['Option A', 'Option C']
	assert 'Distractor diagram' in match['choices_list'][1]['html_table']
	assert pathlib.Path(match['choices_list'][1]['image']).name.startswith(answers[2]['code'])
	assert (tmp_path / match['choices_list'][1]['image']).is_file()
	assert ef_tools.question_utils.count_total_questions(sections) == 7
	assert ef_tools.question_utils.count_total_points(sections) == 5.5
	yaml_path = tmp_path / 'exam.yml'
	exam = {'title': 'Chain exam', 'sections': sections}
	bbq_tasks_to_exam_yaml.write_outputs(exam, answers, sources, str(yaml_path))
	key_lines = (tmp_path / 'exam-key.txt').read_text().splitlines()
	assert [line.split('   ')[0] for line in key_lines] == [
		'1. A', '2. B', 'Q3-5. 3=C 4=A 5=C', '6. A,C', '7. A']
	docx_path = tmp_path / 'exam.docx'
	assert yaml_to_exam_docx.build_document(exam, str(docx_path), base_dir=str(tmp_path)) == 7
	document = docx.Document(docx_path)
	paragraphs = [paragraph.text for paragraph in document.paragraphs]
	assert paragraphs.count('Shared evidence.') == 1
	assert '2. Choose one.' in paragraphs
	assert '7. After?' in paragraphs
	runs = {run.text: run for paragraph in document.paragraphs for run in paragraph.runs
		if run.text in ('AB', 'cd', 'Second')}
	assert runs['AB'].font.name == runs['cd'].font.name == 'Atkinson Hyperlegible Mono Regular'
	assert str(runs['AB'].font.color.rgb) == '004D00'
	assert runs['Second'].font.name is None


#============================================
def test_chain_part_failure_writes_no_group_media(
		tmp_path: pathlib.Path, monkeypatch: object) -> None:
	"""A later invalid part reports its position before the chain writes output."""
	chain = {
		'setup_html': '<table><tr><td>Shared data.</td></tr></table>',
		'parts': [
			{'kind': 'MC', 'stem_html': 'Question one?',
				'choices_html': ['One', 'Two'], 'answer_indices': [0]},
			{'kind': 'MC', 'stem_html': 'Question two?',
				'choices_html': ['One', 'Two', 'Three', 'Four', 'Five', 'Six'],
				'answer_indices': [0]},
		],
	}
	monkeypatch.setattr(ef_tools.bbq_tasks, 'generate_question',
		lambda *args, **kwargs: ({'chain': chain}, ''))
	monkeypatch.setattr(bbq_tasks_to_exam_yaml.ef_tools.html_renderer, 'HtmlRenderer', FakeRenderer)
	task = {'label': 'chain.py', 'script': str(tmp_path / 'chain.py'), 'topic': 'crosses'}
	media_path = tmp_path / 'exam_files'
	with pytest.raises(ValueError, match=r'chain\.py: part 2: .*ZipGrade'):
		bbq_tasks_to_exam_yaml.collect_questions(
			[task], '', bbq_tasks_to_exam_yaml.reject_exam, str(media_path))
	assert not media_path.exists()


#============================================
@pytest.mark.parametrize(('setup_html', 'choice_html', 'location'), [
	('<p><strong>&nbsp;</strong></p>', 'One', 'setup'),
	('<p>Use the evidence.</p>', '<p>&ZeroWidthSpace;</p>', 'part 1: choice 1'),
])
def test_chain_rejects_blank_print_entries(setup_html: str, choice_html: str, location: str) -> None:
	"""Nonempty HTML can still leave a setup or keyed response blank in print."""
	part = {'kind': 'MC', 'stem_html': 'Choose one.',
		'choices_html': [choice_html, 'Two'], 'answer_indices': [0]}
	chain = {'setup_html': setup_html, 'parts': [part]}
	with pytest.raises(ValueError, match=rf'^chain\.py: {location}.*no printable content'):
		ef_tools.bbq_parse.parse_chain(chain, 'chain.py', bbq_tasks_to_exam_yaml.reject_quiz, None)


#============================================
@pytest.mark.parametrize(('setup_html', 'error'), [
	('<article>Unsupported setup.</article>', 'unsupported HTML tag'),
	('<p class="unsupported">Setup.</p>', 'authored <p> cannot use a class attribute'),
	('<img src="data:text/plain,unreadable">', 'cannot identify image file'),
])
def test_chain_setup_failure_names_task_and_field(tmp_path: pathlib.Path, monkeypatch: object,
		setup_html: str, error: str) -> None:
	"""Both invalid setup and a failed setup write identify the source task."""
	chain = {
		'setup_html': setup_html,
		'parts': [{'kind': 'MC', 'stem_html': 'Question?', 'choices_html': ['One', 'Two'],
			'answer_indices': [0]}],
	}
	monkeypatch.setattr(ef_tools.bbq_tasks, 'generate_question',
		lambda *args, **kwargs: ({'chain': chain}, ''))
	monkeypatch.setattr(bbq_tasks_to_exam_yaml.ef_tools.html_renderer, 'HtmlRenderer', FakeRenderer)
	task = {'label': 'chain.py', 'script': str(tmp_path / 'chain.py'), 'topic': 'crosses'}
	media_path = tmp_path / 'exam_files'
	with pytest.raises(ValueError, match=rf'^chain\.py: setup: {error}'):
		bbq_tasks_to_exam_yaml.collect_questions(
			[task], '', bbq_tasks_to_exam_yaml.reject_exam, str(media_path))


#============================================
def test_strong_color_survives_bbq_yaml_and_docx(tmp_path: pathlib.Path) -> None:
	"""A source strong color reaches the printable DOCX as a bold colored run."""
	record = ef_tools.bbq_parse.parse_bbq_line(
		'MC\t<p>ab12_cd34</p><p><strong style="color: #0a6b23;">LINKED</strong>'
		' is correct.</p>\tYes\tCorrect\tNo\tIncorrect')
	statement = record['question']['statement'][0]['text']
	assert statement == '<strong><span style="color: #0a6b23;">LINKED</span></strong> is correct.'
	exam_data = {
		'title': 'Color test',
		'sections': [{'questions': [record['question']]}],
	}
	output_path = tmp_path / 'color.docx'
	yaml_to_exam_docx.build_document(exam_data, str(output_path), base_dir=str(tmp_path))
	doc = docx.Document(str(output_path))
	assert any(
		run.text == 'LINKED' and run.bold is True
		and str(run.font.color.rgb) == '0A6B23'
		for paragraph in doc.paragraphs for run in paragraph.runs)


#============================================
def test_fib_plus_writing_paragraph_is_double_spaced_only(tmp_path: pathlib.Path) -> None:
	"""Only the typed FIB_PLUS paragraph carrying a paper blank gains writing room."""
	fib_plus = ef_tools.bbq_parse.parse_bbq_line(
		'FIB_PLUS\t<p>f222</p><p>Determine AB = [AB] cM.</p>\tAB\t12\t',
		handout=True)
	numeric = ef_tools.bbq_parse.parse_bbq_line(
		'NUM\t<p>n111</p><p>Determine CD.</p>\t8', handout=True)
	exam_data = {
		'title': 'Writing room',
		'document_type': 'handout',
		'sections': [{'questions': [fib_plus['question'], numeric['question']]}],
	}
	output_path = tmp_path / 'writing_room.docx'
	yaml_to_exam_docx.build_document(exam_data, str(output_path), base_dir=str(tmp_path))
	doc = docx.Document(str(output_path))
	fib_paragraph = next(p for p in doc.paragraphs if 'Determine AB' in p.text)
	num_paragraph = next(p for p in doc.paragraphs if 'Determine CD' in p.text)
	assert fib_paragraph.paragraph_format.line_spacing is None
	assert fib_paragraph.style.paragraph_format.line_spacing == 2.0
	assert num_paragraph.paragraph_format.line_spacing is None
