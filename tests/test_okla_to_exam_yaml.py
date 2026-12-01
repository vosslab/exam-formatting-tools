"""
Tests for okla_to_exam_yaml.py
"""

# local repo modules
import okla_to_exam_yaml
import ef_tools.statement_content


def _statement_text(question: dict) -> str:
	"""Read question prose from its ordered statement blocks."""
	return ef_tools.statement_content.text_content(question['statement'])


def test_strip_choice_prefix_with_dot() -> None:
	"""Test choice prefix with dot instead of parenthesis."""
	text, is_correct = okla_to_exam_yaml.strip_choice_prefix('a. Choice text')
	assert text == 'Choice text'
	assert is_correct == False

	text, is_correct = okla_to_exam_yaml.strip_choice_prefix('*b. Correct choice')
	assert text == 'Correct choice'
	assert is_correct == True


def test_strip_choice_prefix_whitespace() -> None:
	"""Test handling extra whitespace."""
	text, is_correct = okla_to_exam_yaml.strip_choice_prefix('  a)   Choice with spaces  ')
	assert text == 'Choice with spaces'
	assert is_correct == False


def test_parse_block_no_number_prefix() -> None:
	"""Test that blocks without number prefix are skipped."""
	lines = [
		'No number here?',
		'a) Choice 1',
		'b) Choice 2',
	]
	result = okla_to_exam_yaml.parse_block(lines)
	assert result is None


def test_parse_block_empty_choices() -> None:
	"""Test that block with no valid choices returns None."""
	lines = [
		'1. Question?',
		'Invalid line format',
	]
	result = okla_to_exam_yaml.parse_block(lines)
	assert result is None


def test_split_blocks_leading_trailing_blank() -> None:
	"""Test that leading/trailing blank lines don't create empty blocks."""
	content = """
1. Question?
*a) Answer

"""
	blocks = okla_to_exam_yaml.split_blocks(content)
	assert len(blocks) == 1


def test_convert_okla_to_yaml(tmp_path: object) -> None:
	"""Test full conversion from okla format to YAML."""
	# Create a test input file
	input_content = """1. What is 2+2?
a) 3
*b) 4
c) 5

2. Which are primary colors?
*a) Red
*b) Blue
c) Green
d) Yellow
"""

	input_file = tmp_path / 'test_input.txt'
	input_file.write_text(input_content, encoding='utf-8')

	result = okla_to_exam_yaml.convert_okla_to_yaml(str(input_file), 'Test Exam')

	assert result['title'] == 'Test Exam'
	assert 'date' in result
	assert len(result['sections']) == 1
	assert result['sections'][0]['chapter'] == 'Questions'
	assert len(result['sections'][0]['questions']) == 2

	q1 = result['sections'][0]['questions'][0]
	assert _statement_text(q1) == 'What is 2+2?'
	assert q1['choices'] == ['3', '4', '5']

	q2 = result['sections'][0]['questions'][1]
	assert _statement_text(q2) == 'Which are primary colors?'
	assert q2['choices'] == ['Red', 'Blue', 'Green', 'Yellow']


def test_convert_okla_to_yaml_skips_fib_and_match(tmp_path: object) -> None:
	"""Test that FIB and MATCH questions are skipped during conversion."""
	input_content = """1. Normal MC question?
*a) Correct
b) Wrong

BLANK 1. Fill in blank:
a) Answer 1
b) Answer 2

2. Another MC question?
a) Option 1
*b) Option 2

MATCH 1. Match these:
a) A / 1
b) B / 2
"""

	input_file = tmp_path / 'test_skip.txt'
	input_file.write_text(input_content, encoding='utf-8')

	result = okla_to_exam_yaml.convert_okla_to_yaml(str(input_file), 'Filter Test')

	# Only 2 MC questions should be included
	questions = result['sections'][0]['questions']
	assert len(questions) == 2
	assert _statement_text(questions[0]) == 'Normal MC question?'
	assert _statement_text(questions[1]) == 'Another MC question?'


def test_complex_question_text(tmp_path: object) -> None:
	"""Test questions with complex multi-line text patterns."""
	input_content = """1. Which statement best describes: (a) the rate of reaction; (b) temperature effects?
*a) Both increase with catalyst
b) Rate decreases with temperature
c) No relationship exists
"""

	input_file = tmp_path / 'test_complex.txt'
	input_file.write_text(input_content, encoding='utf-8')

	result = okla_to_exam_yaml.convert_okla_to_yaml(str(input_file), 'Complex')

	question = result['sections'][0]['questions'][0]
	assert 'rate of reaction' in _statement_text(question)
	assert 'temperature effects' in _statement_text(question)
	assert len(question['choices']) == 3
