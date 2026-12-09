"""Paper-output compaction that preserves the authored YAML."""

# Standard Library
import re


HINT_HEADINGS = {
	'hints', 'step-by-step instructions', 'important answer guidelines',
}
SMALL_HEADINGS = {
	'background', 'background information', 'characteristics of recessive phenotypes',
}
_HEADING_RE = re.compile(r'^<b>(.*?)</b>(\s.*)?$', re.IGNORECASE)


#============================================
def _heading_text(line: str) -> str:
	"""Return a normalized bold-line heading, or an empty string."""
	match = _HEADING_RE.fullmatch(line.strip())
	if match is None:
		return ''
	text = re.sub(r'<[^>]+>', '', match.group(1)).strip().rstrip(':').lower()
	return text


#============================================
def compact_text(text: str) -> str:
	"""Remove recognized hints and mark recognized supporting text small."""
	lines = [line for line in text.split('\n') if line.strip()]
	result = []
	mode = ''
	supporting_content_index = None
	for line in lines:
		heading = _heading_text(line)
		if heading:
			if heading in HINT_HEADINGS:
				mode = 'drop'
				supporting_content_index = None
				continue
			mode = 'small' if heading in SMALL_HEADINGS else ''
			supporting_content_index = None
			result.append(line)
			continue
		if 'in this problem, you will use unordered tetrads' in line.lower():
			result.append(f'<small>{line}</small>')
			supporting_content_index = None
			continue
		if mode == 'drop':
			continue
		if mode == 'small':
			line = re.sub(r'^\s*[-*]\s+', '', line)
			if '<span style=' not in line.lower():
				line = f'<small>{line}</small>'
			if supporting_content_index is None:
				result.append(line)
				supporting_content_index = len(result) - 1
			else:
				result[supporting_content_index] += f' {line}'
		else:
			result.append(line)
			supporting_content_index = None
	joined = []
	for line in result:
		previous_heading = _HEADING_RE.fullmatch(joined[-1].strip()) if joined else None
		if previous_heading and previous_heading.group(2) is None and not _heading_text(line):
			joined[-1] = joined[-1].rstrip()[:-4] + ': </b>' + line
		else:
			joined.append(line)
	return '\n'.join(joined)


#============================================
def statement(statement: list, compact: bool) -> list:
	"""Return render-time text compaction without changing source YAML."""
	if not compact or not isinstance(statement, list):
		return statement
	blocks = []
	for block in statement:
		if 'text' in block:
			blocks.append({'text': compact_text(block['text'])})
		else:
			blocks.append(block)
	return blocks
