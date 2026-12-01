#!/usr/bin/env python3
"""Build the duplex Genetics Lecture 12 handout from the repository root.

Run with source source_me.sh before invoking Python. Chromium and LibreOffice
must run outside the sandbox on the macOS host.
"""

# Standard Library
import os
import sys
import re
import argparse
import datetime
import pathlib
import tempfile
import shutil
import itertools
import subprocess

# PIP3 modules
import lxml.html

# Local repo modules
import ef_tools.bbq_parse
import ef_tools.bbq_tasks
import ef_tools.exam_yaml_writer
import ef_tools.html_renderer


TITLE = 'Genetics Lecture 12 | Deletion Mutant Mapping'
STEM = 'lecture_12_deletion_mutant_handout'
EVIDENCE = '#evidence'


#============================================
def parse_args() -> argparse.Namespace:
	"""Accept an alternate directory for the finished artifacts."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('-o', '--output-dir', type=pathlib.Path, default=pathlib.Path('generated'))
	return parser.parse_args()


#============================================
def read_evidence(record: str, gene_count: int) -> tuple | None:
	"""Read the paired BPQ art and recover the order from the printed evidence."""
	kind, markup, *answers = record.rstrip('\r\n').split('\t')
	if kind != 'FIB':
		raise ValueError(f'Expected a BPQ FIB question, got {kind}')
	source = lxml.html.fragment_fromstring(markup, create_parent=True)
	deletion_map, table = source.xpath('.//table')
	map_rows = deletion_map.xpath('.//tr')
	rows = table.xpath('.//tr')
	genes = tuple(cell.text_content().strip() for cell in rows[0].xpath('./th')[1:])
	if len(genes) != gene_count or len(set(genes)) != gene_count:
		raise ValueError(f'Expected {gene_count} unique genes, got {genes}')
	map_labels = [row.xpath('./th')[0].text_content().strip() for row in map_rows[1:]]
	table_labels = [row.xpath('./th')[0].text_content().strip() for row in rows[1:]]
	if map_labels != table_labels or not table_labels:
		raise ValueError('BPQ deletion labels differ between the map and complementation table')

	deleted_genes = []
	deleted_positions = []
	for map_row, row in zip(map_rows[1:], rows[1:], strict=True):
		signs = [cell.text_content().strip() for cell in row.xpath('./td')]
		styles = [cell.attrib['style'] for cell in map_row.xpath('./td/div')[1:-1]]
		if len(signs) != gene_count or len(styles) != gene_count or set(signs) != {'+', '-'}:
			raise ValueError('Invalid BPQ deletion row')
		deleted_genes.append({gene for gene, sign in zip(genes, signs, strict=True) if sign == '-'})
		deleted_positions.append({index for index, style in enumerate(styles)
			if 'background-color: #' in style and 'background-image' not in style})

	orders = [''.join(order) for order in itertools.permutations(genes)
		if all({order[index] for index in positions} == deleted
			for positions, deleted in zip(deleted_positions, deleted_genes, strict=True))]
	if len(orders) != 1:
		return None
	answer = orders[0]
	if answer not in answers:
		raise ValueError('The BPQ evidence conflicts with its answer key')
	if gene_count == 4:
		hint = re.search(r'first gene at the start of the chromosome is\s+Gene ([A-Z])',
			' '.join(p.text_content() for p in source.xpath('.//p')))
		if hint is None or hint[1] != answer[0]:
			raise ValueError('BPQ first-gene hint conflicts with the deletion map')
	return genes, answer, deletion_map, table


#============================================
def evidence_image(renderer: ef_tools.html_renderer.HtmlRenderer, deletion_map: lxml.html.HtmlElement,
		table: lxml.html.HtmlElement) -> bytes:
	"""Rasterize BPQ's two panels with matching deletion rows side by side."""
	caption, = table.xpath('./caption')
	table.remove(caption)
	map_markup = lxml.html.tostring(deletion_map, encoding='unicode')
	table_markup = lxml.html.tostring(table, encoding='unicode')
	markup = f"""
	<style>
	#evidence {{display:inline-flex; gap:14px; align-items:flex-start; padding:1px;
		white-space:nowrap}}
	#evidence h2 {{font-size:15px; margin:0 0 6px; line-height:20px}}
	#evidence tr {{height:33px}}
	#evidence th {{padding:3px 6px !important}}
	#evidence section + section td {{padding:3px 8px !important}}
	</style>
	<div id="evidence">
		<section><h2>Deletion map</h2>{map_markup}</section>
		<section><h2>Complementation tests</h2>{table_markup}</section>
	</div>"""
	captures = renderer.render(markup, {EVIDENCE: None}, png_targets=(EVIDENCE,))
	return captures[EVIDENCE]


#============================================
def draw_versions(settings: dict) -> list:
	"""Generate two BPQ FIB versions at each gene count."""
	paths = ef_tools.bbq_tasks.resolve_alias_map(settings['paths'])
	problems = pathlib.Path(paths['bp_root'])
	script = problems / 'inheritance-problems/deletion_mutants/deletion_mutant_words.py'
	pythonpath = ef_tools.bbq_tasks.build_pythonpath(settings)
	pages = []
	with ef_tools.html_renderer.HtmlRenderer() as renderer:
		for gene_count, first_letter in ((4, '-F'), (6, '-N')):
			task = {'script': str(script), 'label': script.name,
				'args': ['--fib', '--evidence-format', 'complementation', '-g', str(gene_count), first_letter]}
			versions = []
			gene_sets = set()
			for _attempt in range(25):
				record = ef_tools.bbq_tasks.generate_candidate(task, pythonpath)
				evidence = read_evidence(record, gene_count)
				if evidence is None:
					continue
				genes, answer, deletion_map, table = evidence
				if genes in gene_sets:
					continue
				image = evidence_image(renderer, deletion_map, table)
				versions.append((gene_count, answer, image))
				gene_sets.add(genes)
				if len(versions) == 2:
					break
			if len(versions) != 2:
				raise ValueError(f'Could not draw two distinct {gene_count}-gene BPQ versions')
			pages.append(versions)
	return pages


#============================================
def write_source(pages: list, yaml_path: pathlib.Path, key_path: pathlib.Path) -> None:
	"""Write standard handout YAML, the BPQ images, and the instructor key."""
	media = yaml_path.with_name(f'{yaml_path.stem}_files')
	media.mkdir()
	sections = []
	key = []
	for number, versions in enumerate(pages, 1):
		questions = []
		for variant, (gene_count, answer, image) in zip('AB', versions, strict=True):
			image_path = media / f'q{number}_{variant.lower()}.png'
			image_path.write_bytes(image)
			hint = 'The order spells an English word.'
			if gene_count == 4:
				hint = f'The order starts with {answer[0]} and spells an English word.'
			questions.append({
				'number': number,
				'question_type': 'FIB',
				'statement': [
					{'text': f'<b>Version {variant} | {gene_count} genes.</b> '
						'Use the map and table to determine the gene order.'},
					{'image': str(image_path.relative_to(yaml_path.parent))},
					{'text': 'Color marks deleted DNA. + = wild type (complements). '
						'&minus; = mutant (fails to complement).\n'
						f'<b>Hint:</b> {hint}\n'
						f'<b>Gene order, left to right</b>  {ef_tools.bbq_parse.HANDOUT_BLANK}'},
				],
			})
			key.append(f'Q{number} Version {variant} ({gene_count} genes) - {answer}')
		sections.append({'questions': questions})
	exam = {
		'title': TITLE,
		'date': datetime.date.today().isoformat(),
		'document_type': 'handout',
		'sections': sections,
	}
	ef_tools.exam_yaml_writer.write_exam_yaml(exam, str(yaml_path))
	key_path.write_text(TITLE + '\n\n' + '\n'.join(key) + '\n', encoding='utf-8')


#============================================
def main() -> None:
	"""Build and verify the duplex PDF before replacing the finished files."""
	args = parse_args()
	settings = ef_tools.bbq_tasks.load_settings('bbq_settings.yml')
	temp_root = pathlib.Path('_temp').resolve()
	temp_root.mkdir(exist_ok=True)
	with tempfile.TemporaryDirectory(prefix='lecture_12_', dir=temp_root) as work:
		stage = pathlib.Path(work)
		# Keep BPQ subprocess files and Chromium capture sources together with the staged output.
		tempfile.tempdir = work
		yaml_path = stage / f'{STEM}.yaml'
		docx_path = stage / f'{STEM}.docx'
		pdf_path = stage / f'{STEM}.pdf'
		key_path = stage / f'{STEM}-key.txt'
		write_source(draw_versions(settings), yaml_path, key_path)
		subprocess.run([sys.executable, 'converters/yaml_to_exam_docx.py', '--duplex-cut',
			'-i', str(yaml_path), '-o', str(docx_path)], check=True)
		subprocess.run(['bash', 'converters/docx_to_pdf.sh', str(docx_path), work, '300'], check=True)
		info = subprocess.check_output(['pdfinfo', str(pdf_path)], text=True)
		if re.search(r'^Pages:\s+2$', info, re.MULTILINE) is None:
			raise ValueError('Expected two PDF pages for long-edge duplex printing')
		args.output_dir.mkdir(parents=True, exist_ok=True)
		media = f'{STEM}_files'
		shutil.copytree(stage / media, args.output_dir / media, dirs_exist_ok=True)
		for artifact in (yaml_path, docx_path, pdf_path, key_path):
			output = args.output_dir / artifact.name
			os.replace(artifact, output)
			print(f'Wrote {output}')


if __name__ == '__main__':
	main()
