"""Test question_utils module."""

import ef_tools.question_utils


def test_point_total_weights_matching_without_changing_numbering() -> None:
	"""Four matches earn two points; MC and MA each earn one, regardless of key size."""
	sections = [{'questions': [
		{'prompts_list': ['a', 'b', 'c', 'd'], 'choices_list': ['w', 'x', 'y', 'z']},
		{'choices': {'A': 'one', 'B': 'two'}},
		{'choices': {'A': 'one', 'B': 'two', 'C': 'three'}},
	]}]
	assert ef_tools.question_utils.count_total_points(sections) == 4
	assert ef_tools.question_utils.count_total_questions(sections) == 6
