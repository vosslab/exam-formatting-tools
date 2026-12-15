"""Protect chain JSON detection and the generator transport boundary."""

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
@pytest.mark.parametrize('output_names', [
	[],
	['bpq-draw-chains.json'],
	['bpq-draw-chains.json', 'bbq-draw-questions.txt'],
])
def test_generate_candidate_detects_chain_output(
		monkeypatch: pytest.MonkeyPatch, output_names: list[str]) -> None:
	"""Detect a chain by its output file and use one complete draw from the batch."""
	artifact = _artifact()
	selected_chain = artifact['chains'][0]
	artifact['chains'].append({**selected_chain, 'setup_html': '<p>Another draw.</p>'})

	def fake_run(command: list, **kwargs: object) -> types.SimpleNamespace:
		assert command[1:3] == ['draw.py', '--example']
		assert kwargs['env']['PYTHONPATH'] == '/bpq:/qpm'
		workdir = pathlib.Path(kwargs['cwd'])
		for name in output_names:
			(workdir / name).write_text(json.dumps(artifact, ensure_ascii=False), encoding='utf-8')
		return types.SimpleNamespace(returncode=0)

	monkeypatch.setattr(ef_tools.bbq_tasks.subprocess, 'run', fake_run)
	task = {'script': 'draw.py', 'args': ['--example'], 'label': 'example draw'}
	if len(output_names) == 1:
		assert ef_tools.bbq_tasks.generate_candidate(task, '/bpq:/qpm') == selected_chain
	else:
		with pytest.raises(RuntimeError, match=r'example draw: expected one .* file'):
			ef_tools.bbq_tasks.generate_candidate(task, '/bpq:/qpm')


#============================================
@pytest.mark.parametrize('area,field,value,location', [
	('root', 'schema_version', 2, 'schema_version'),
	('root', 'chains', [], 'chains'),
	('part', 'answer_indices', [0, 2], 'part 2: answer_indices'),
	('part', 'answer_indices', [1], 'part 2: MATCH'),
	('mc', 'answer_indices', [0, 1], 'part 1: MC'),
	('ma', 'answer_indices', [0, 0], 'part 3: MA'),
])
def test_chain_reports_invalid_fields(tmp_path: pathlib.Path, area: str, field: str,
		value: object, location: str) -> None:
	"""Bad setup or keys must fail with a location before rendering starts."""
	artifact = _artifact()
	chain = artifact['chains'][0]
	locations = {'root': artifact, 'part': chain['parts'][1],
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
