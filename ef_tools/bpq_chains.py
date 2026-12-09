"""Read the data-only BPQ chain transport used by assessment generators."""

# Standard Library
import json


#============================================
def _validate_html(value: object, location: str) -> None:
	"""Require a nonblank HTML string at the named location."""
	if not isinstance(value, str) or not value.strip():
		raise ValueError(f"{location} must be a nonblank HTML string")


#============================================
def _validate_html_list(value: object, location: str) -> None:
	"""Require an HTML bank or prompt list with at least two entries."""
	if not isinstance(value, list) or len(value) < 2:
		raise ValueError(f"{location} must be an array of at least two HTML strings")
	for index, entry in enumerate(value, start=1):
		_validate_html(entry, f"{location} entry {index}")


#============================================
def _validate_part(part: object, location: str) -> None:
	"""Validate a part's fields and zero-based answer indices."""
	if not isinstance(part, dict):
		raise ValueError(f"{location} must be an object")
	kind = part.get('kind')
	if kind not in ('MC', 'MA', 'MATCH'):
		raise ValueError(f"{location}: kind must be MC, MA, or MATCH")
	_validate_html(part.get('stem_html'), f"{location}: stem_html")
	_validate_html_list(part.get('choices_html'), f"{location}: choices_html")
	indices = part.get('answer_indices')
	choice_count = len(part['choices_html'])
	if not isinstance(indices, list) or any(
			type(index) is not int or not 0 <= index < choice_count for index in indices):
		raise ValueError(f"{location}: answer_indices must be an array of in-range integer indices")
	if kind == 'MATCH':
		_validate_html_list(part.get('prompts_html'), f"{location}: prompts_html")
		if len(indices) != len(part['prompts_html']):
			raise ValueError(f"{location}: MATCH requires one answer index per prompt")
	else:
		if 'prompts_html' in part:
			raise ValueError(f"{location}: prompts_html is only valid for MATCH")
		if kind == 'MC' and len(indices) != 1:
			raise ValueError(f"{location}: MC requires exactly one answer index")
		if kind == 'MA' and (not indices or len(indices) != len(set(indices))):
			raise ValueError(f"{location}: MA requires one or more distinct answer indices")


#============================================
def load_chain(path: str, label: str) -> dict:
	"""Read a UTF-8 version 1 artifact containing exactly one complete chain."""
	try:
		with open(path, encoding='utf-8') as handle:
			artifact = json.load(handle)
	except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
		raise ValueError(f"{label}: could not read chain JSON: {exc}") from exc
	if not isinstance(artifact, dict):
		raise ValueError(f"{label}: chain JSON must be an object")
	version = artifact.get('schema_version')
	if type(version) is not int or version != 1:
		raise ValueError(f"{label}: schema_version must be 1")
	chains = artifact.get('chains')
	if not isinstance(chains, list) or len(chains) != 1 or not isinstance(chains[0], dict):
		raise ValueError(f"{label}: chains must be an array containing exactly one chain object")
	chain = chains[0]
	_validate_html(chain.get('setup_html'), f"{label}: setup_html")
	parts = chain.get('parts')
	if not isinstance(parts, list) or len(parts) < 2:
		raise ValueError(f"{label}: parts must be an array containing at least two parts")
	for index, part in enumerate(parts, start=1):
		_validate_part(part, f"{label}: part {index}")
	return chain
