"""Record captured table text sizes and audit their DOCX placement."""

import csv
import io
import re

import docx
import PIL.Image

import ef_tools.svg_media


METADATA = 'data-ef-table-fonts'


#============================================
def capture_metadata(locator: object) -> str:
	"""Record grouped layout and the range of visible cell text sizes in CSS pixels."""
	result = locator.evaluate("""element => {
		const grouped = !element.matches('table');
		if (grouped && !element.querySelector('table')) return '';
		const sizes = [];
		const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
		for (let node = walker.nextNode(); node; node = walker.nextNode()) {
			const parent = node.parentElement;
			if (!/[\\p{L}\\p{N}]/u.test(node.textContent) ||
				!parent.closest('td, th, caption, p') ||
				parent.closest('sup, sub, script, style, svg')) continue;
			const style = getComputedStyle(parent);
			if (style.visibility !== 'visible' || !parent.getClientRects().length) continue;
			sizes.push(Number.parseFloat(style.fontSize));
		}
		return sizes.length ? [Number(grouped), Math.min(...sizes), Math.max(...sizes)].join(' ')
			: [Number(grouped), 0, 0].join(' ');
	}""")
	return result or ''


#============================================
def print_font_sizes(data: bytes, width_inches: float) -> tuple | None:
	"""Return group status and minimum/maximum sizes in points at the placed width."""
	if ef_tools.svg_media.is_svg(data):
		root = ef_tools.svg_media.svg_root(data)
		metadata = root.get(METADATA)
		if not metadata:
			return None
		css_width = float(root.get('width').removesuffix('px'))
	else:
		with PIL.Image.open(io.BytesIO(data)) as image:
			metadata = image.info.get(METADATA)
			if not metadata:
				return None
			css_width = image.width * 96 / image.info['dpi'][0]
	grouped, low, high = map(float, metadata.split())
	points_per_css_pixel = width_inches * 72 / css_width
	return bool(grouped), low * points_per_css_pixel, high * points_per_css_pixel


#============================================
def data_table_width(width: float, available_width: float, smallest_pt: float,
			minimum_pt: float) -> float:
	"""Enlarge a data table as far as its available width permits."""
	if 0 < smallest_pt < minimum_pt:
		return max(width, min(available_width, width * minimum_pt / smallest_pt))
	return width


#============================================
def write_report(docx_path: str, report_path: str, minimum: float) -> int:
	"""Report captured table text at its final DOCX size in document order."""
	document = docx.Document(docx_path)
	question = ''
	under_minimum = 0
	with open(report_path, 'w', newline='', encoding='utf-8') as handle:
		writer = csv.writer(handle)
		writer.writerow(('question', 'image', 'smallest_pt', 'largest_pt', 'review'))
		for paragraph in document.paragraphs:
			if paragraph.style.name.startswith('Question'):
				match = re.match(r'^(Q?\d+(?:-\d+)?)\. ', paragraph.text)
				if match:
					question = match[1]
			for inline in paragraph._p.xpath('.//wp:inline'):
				relation, = inline.xpath('.//a:blip/@r:embed')
				part = document.part.related_parts[relation]
				if part.content_type not in ('image/svg+xml', 'image/png'):
					continue
				width = int(inline.xpath('./wp:extent/@cx')[0]) / 914400
				sizes = print_font_sizes(part.blob, width)
				if sizes is None:
					continue
				name, = inline.xpath('.//pic:cNvPr/@name')
				_, low, high = sizes
				below_minimum = 0 < round(low, 1) < minimum
				under_minimum += below_minimum
				review = f'below {minimum:g} pt' if below_minimum else ''
				writer.writerow((question, name, f'{low:.1f}' if low else '',
					f'{high:.1f}' if high else '', review or ('no cell text detected' if not high else '')))
	return under_minimum
