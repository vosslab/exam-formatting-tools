"""Protect chain CSV selection and the generator transport boundary."""

# Standard Library
import json
import types
import pathlib

# PIP3 modules
import pytest

# local repo modules
import ef_tools.bbq_tasks
import ef_tools.bpq_chains


#============================================
def _artifact() -> dict:
	"""Supply stable example keys, including a reused matching choice."""
	return {
		'schema_version': 1,
		'chains': [{
			'setup_html': '<p>A caf\u00e9 has two blue doors.</p>',
			'parts': [
				{'kind': 'MC', 'stem_html': '<p>Where?</p>',
					'choices_html': ['Cafe', 'Library'], 'answer_indices': [0]},
				{'kind': 'MATCH', 'stem_html': '<p>Match the colors.</p>',
					'choices_html': ['Green', 'Blue'], 'prompts_html': ['Door 1', 'Door 2'],
					'answer_indices': [1, 1]},
				{'kind': 'MA', 'stem_html': '<p>Which doors are blue?</p>',
					'choices_html': ['Door 1', 'Door 2', 'Door 3'], 'answer_indices': [0, 1]},
			],
		}],
	}


#============================================
@pytest.mark.parametrize('generator_format,group_size,error', [
	('', '2', ''),
	('chain', '', ''),
	('json', '', 'unknown generator_format'),
	('chain', '2', 'generator_format chain cannot use group_size'),
])
def test_csv_chain_selection(tmp_path: pathlib.Path, generator_format: str,
		group_size: str, error: str) -> None:
	"""Validate the CSV marker while preserving legacy numeric groups."""
	(tmp_path / 'draw.py').touch()
	csv_path = tmp_path / 'tasks.csv'
	csv_path.write_text('subject,topic,script,flags,input,notes,group_size,generator_format\n'
		f'genetics,test,draw.py,,,,{group_size},{generator_format}\n', encoding='utf-8')
	settings = {'paths': {'bp_root': str(tmp_path)}, 'script_aliases': {}}
	if error:
		with pytest.raises(ValueError, match=f'tasks.csv:2: {error}'):
			ef_tools.bbq_tasks.load_tasks(str(csv_path), settings)
	else:
		task, = ef_tools.bbq_tasks.load_tasks(str(csv_path), settings)
		assert task.get('generator_format', '') == generator_format
		assert task.get('group_size') == (int(group_size) if group_size else None)


#============================================
@pytest.mark.parametrize('output_count', [0, 1, 2])
def test_generate_chain_reads_one_draw(monkeypatch: pytest.MonkeyPatch, output_count: int) -> None:
	"""Read just one chain artifact and keep the draw's UTF-8 HTML and answer order."""
	artifact = _artifact()

	def fake_run(command: list, **kwargs: object) -> types.SimpleNamespace:
		assert command[1:] == ['draw.py', '--example', '-d', '1', '-x', '1']
		assert kwargs['env']['PYTHONPATH'] == '/bpq:/qpm'
		workdir = pathlib.Path(kwargs['cwd'])
		for index in range(output_count):
			(workdir / f'bpq-{index}-chains.json').write_text(
				json.dumps(artifact, ensure_ascii=False), encoding='utf-8')
		return types.SimpleNamespace(returncode=0)

	monkeypatch.setattr(ef_tools.bbq_tasks.subprocess, 'run', fake_run)
	task = {'script': 'draw.py', 'args': ['--example'], 'label': 'example draw'}
	if output_count == 1:
		assert ef_tools.bbq_tasks.generate_chain(task, '/bpq:/qpm') == artifact['chains'][0]
	else:
		with pytest.raises(RuntimeError, match=r'example draw: expected one bpq-\*-chains\.json'):
			ef_tools.bbq_tasks.generate_chain(task, '/bpq:/qpm')


#============================================
@pytest.mark.parametrize('area,field,value,location', [
	('root', 'schema_version', True, 'schema_version'),
	('root', 'chains', [{}, {}], 'chains'),
	('chain', 'setup_html', ' ', 'setup_html'),
	('chain', 'parts', [], 'parts'),
	('part', 'kind', 'NUM', 'part 2: kind'),
	('part', 'stem_html', '', 'part 2: stem_html'),
	('part', 'choices_html', ['Blue'], 'part 2: choices_html'),
	('part', 'prompts_html', ['Door 1', '  '], 'part 2: prompts_html entry 2'),
	('part', 'answer_indices', [True, 1], 'part 2: answer_indices'),
	('part', 'answer_indices', [0, 2], 'part 2: answer_indices'),
	('part', 'answer_indices', [1], 'part 2: MATCH requires one answer index per prompt'),
	('mc', 'prompts_html', [], 'part 1: prompts_html'),
	('mc', 'answer_indices', [0, 1], 'part 1: MC requires exactly one answer index'),
	('ma', 'answer_indices', [], 'part 3: MA requires one or more distinct answer indices'),
	('ma', 'answer_indices', [0, 0], 'part 3: MA requires one or more distinct answer indices'),
])
def test_chain_reports_invalid_fields(tmp_path: pathlib.Path, area: str, field: str,
		value: object, location: str) -> None:
	"""Bad setup or keys must fail with a location before rendering starts."""
	artifact = _artifact()
	chain = artifact['chains'][0]
	locations = {'root': artifact, 'chain': chain, 'part': chain['parts'][1],
		'mc': chain['parts'][0], 'ma': chain['parts'][2]}
	locations[area][field] = value
	path = tmp_path / 'bpq-example-chains.json'
	path.write_text(json.dumps(artifact), encoding='utf-8')
	with pytest.raises(ValueError, match=f'example draw: {location}'):
		ef_tools.bpq_chains.load_chain(str(path), 'example draw')


#============================================
@pytest.mark.parametrize('data', [b'{', b'\xff'])
def test_chain_requires_utf8_json(tmp_path: pathlib.Path, data: bytes) -> None:
	path = tmp_path / 'bpq-example-chains.json'
	path.write_bytes(data)
	with pytest.raises(ValueError, match='example draw: could not read chain JSON'):
		ef_tools.bpq_chains.load_chain(str(path), 'example draw')
