"""Auto-layout algorithm and constants for multiple choice formatting.

Selects a tab layout using complete formatted answer widths and the actual
page geometry, while retaining the established balanced row arrangements.
"""

# Caption-only heuristic; text-choice layout uses measured widths.
DEFAULT_MAX_CHARS_5 = 17

# default tab stop positions for each choices layout (in inches)
CHOICES_TAB_STOPS = {
	1: [],
	2: [3.75],
	3: [2.43, 4.77],
	4: [1.85, 3.60, 5.35],
	5: [1.50, 2.90, 4.30, 5.70],
}

# style name for each tab layout
# 'Choice' is the abstract base style and must never appear here as
# a value; tab_style=1 (vertical stack) intentionally maps to the
# concrete 'Choices 2' style so no rendered paragraph carries the
# bare base style.
CHOICES_STYLE_NAME = {
	1: 'Choices 2',
	2: 'Choices 2',
	3: 'Choices 3',
	4: 'Choices 4',
	5: 'Choices 5',
}


#============================================
def choices_style_name(tab_style: int) -> str:
	"""Return the paragraph style name for a tab_style value.

	Centralizes style-name resolution for the choice paragraph
	emitters. Always returns one of 'Choices 2', 'Choices 3',
	'Choices 4', or 'Choices 5'; never returns the abstract base
	style name 'Choice'.

	Args:
		tab_style: An integer in 1..5 returned by
			auto_layout_for_choices.

	Returns:
		The paragraph style name to apply.
	"""
	if tab_style not in CHOICES_STYLE_NAME:
		raise ValueError(f"invalid tab_style {tab_style}; expected 1..5")
	return CHOICES_STYLE_NAME[tab_style]


#============================================
def choice_text(choice: object) -> str:
	"""Return display text for a string or structured choice.

	Choice may be a plain string or a dict with optional ``text`` and
	``image`` keys; both keys are intentionally optional, so missing
	``text`` returns an empty string.
	"""
	if isinstance(choice, dict):
		# 'text' is optional on image-only choices; empty default is intentional
		text = choice.get('text', '')
	else:
		text = choice
	return text


#============================================
def choice_image(choice: object) -> str:
	"""Return image path for a structured choice, or None if absent.

	Plain string choices have no image; dict choices may omit the
	``image`` key for text-only entries.
	"""
	if isinstance(choice, dict):
		# 'image' is optional on text-only choices; None default is intentional
		image_path = choice.get('image', None)
	else:
		image_path = None
	return image_path


#============================================
def auto_layout_for_choices(widths: list, styles: dict) -> tuple:
	"""Choose the densest established row arrangement whose complete answers fit.

	Widths include labels and all formatted text, in points. Every answer is
	checked against its own next tab or the right margin. A half-em gap keeps
	neighboring answers visibly separate and avoids landing on a tab boundary.
	"""
	count = len(widths)
	if count < 1:
		return (5, 5)
	candidates = {1: [], 2: [2], 3: [3], 4: [4, 2]}.get(count, [5, 3])
	for columns in candidates:
		slots = slot_widths(columns, styles)
		if all(width <= slots[index % columns] for index, width in enumerate(widths)):
			return (columns, columns)
	return (1, 1)


def slot_widths(columns: int, styles: dict) -> list:
	"""Usable points from each choice origin to the next stop or margin."""
	page = styles['page']
	right = (page['width'] - 2 * page['margin']) * 72
	spacing = styles['spacing']
	origin = (spacing['choice_indent'] + spacing['choice_first_line_indent']) * 72
	gap = styles['sizes']['choice'] / 2
	starts = [origin] + [stop * 72 for stop in styles['layout_tab_stops'][columns]]
	return [end - start - gap for start, end in zip(starts, starts[1:] + [right])]


def choice_rows(widths: list, styles: dict, preferred: int) -> list:
	"""Return (items, style columns) for consecutive rows at existing print sizes."""
	count = len(widths)
	slots = {n: slot_widths(n, styles) for n in range(2, min(5, count) + 1)}
	# Minimize row count first, then favor evenly filled rows. With the row count
	# fixed, a smaller sum of squared row sizes means less variation between rows.
	cost = [(0, 0)] * (count + 1)
	take = [1] * count
	for start in reversed(range(count)):
		for n in range(1, min(5, count - start) + 1):
			remaining_rows, remaining_squares = cost[start + n]
			candidate = (remaining_rows + 1, remaining_squares + n * n)
			if n > 1 and (candidate > cost[start] or any(
					width > limit for width, limit in zip(widths[start:start + n], slots[n]))):
				continue
			take[start] = n
			cost[start] = candidate
	if 1 <= preferred <= min(5, count):
		uniform = [(min(preferred, count - i), preferred) for i in range(0, count, preferred)]
		if ((len(uniform), sum(n * n for n, _ in uniform)) == cost[0]
				and (preferred == 1 or all(width <= slots[preferred][i % preferred]
					for i, width in enumerate(widths)))):
			return uniform
	rows = []
	start = 0
	while start < count:
		n = take[start]
		rows.append((n, n))
		start += n
	if any(n == 1 for n, _ in rows[:-1]):
		# A right-hand option beside otherwise standalone rows is easy to miss.
		return [(1, 1)] * count
	return rows
