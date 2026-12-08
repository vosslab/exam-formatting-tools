#!/usr/bin/env python3
"""Compose a print quiz from BPQ tetrads and cytogenetics."""

# Standard Library
import argparse
import datetime
import importlib
import itertools
import os
import pathlib
import random
import re
import sys

# PIP3 Modules
import yaml

# Local Repo Modules
import ef_tools.bbq_html
import ef_tools.bbq_tasks
import ef_tools.exam_yaml_writer
import ef_tools.html_renderer
import ef_tools.question_utils
import ef_tools.style_loader
import ef_tools.svg_media
import ef_tools.text_utils


TETRAD_CLASS_COLORS = {'PD': '#935D00', 'TT': '#A719DB', 'NPD': '#007A00'}
TETRAD_CLASS_LABELS = {'PD': 'Parental ditype (PD)', 'NPD': 'Nonparental ditype (NPD)',
	'TT': 'Tetratype (TT)'}


#============================================
def color_span(text: str, color: str, fill: str = '') -> str:
	style = f'color: {color};'
	if fill:
		style += f' background-color: {fill};'
	markup = f'<span style="{style}">{text}</span>'
	return markup


#============================================
def color_tetrad_classes(text: str) -> str:
	formatted = re.sub(r'\b(PD|TT|NPD)\b', lambda match: color_span(
		match[0], TETRAD_CLASS_COLORS[match[0]]), text)
	return formatted


#============================================
def mc(stem: str, choices: list, correct: str, explanation: str = '') -> tuple:
	"""Keep the key bound to the printed choices after shuffling."""
	if not 3 <= len(choices) == len(set(choices)) <= 5 or correct not in choices:
		raise ValueError(f'Ambiguous quiz choices for {stem}')
	random.shuffle(choices)
	question = {'statement': [{'text': color_tetrad_classes(stem)}],
		'choices': [color_tetrad_classes(choice) for choice in choices]}
	key = ef_tools.text_utils.choice_visible_text(correct)
	if explanation:
		key += f' ({explanation})'
	return question, [('ABCDE'[choices.index(correct)], key)]


#============================================
def tetrad_matching(stem: str, classes: list) -> tuple:
	"""Match each numbered tetrad set to a class in the shared answer bank."""
	choices = list(TETRAD_CLASS_LABELS)
	random.shuffle(choices)
	prompts = [f'Set {number}' for number in range(1, len(classes) + 1)]
	question = {
		'statement': [{'text': stem}],
		'prompts_list': prompts,
		'choices_list': [color_tetrad_classes(TETRAD_CLASS_LABELS[kind]) for kind in choices],
	}
	keys = [('ABC'[choices.index(kind)], f'{prompt} - {TETRAD_CLASS_LABELS[kind]}')
		for prompt, kind in zip(prompts, classes)]
	return question, keys


#============================================
def calculation(tt: int, npd: int, total: int, unit: str, weight: int = 3,
		halve: bool = True) -> str:
	"""Print evaluated arithmetic for both correct and incorrect methods."""
	first = f'&frac12; &times; {tt:,}' if halve else f'{tt:,}'
	second = f'{weight} &times; {npd:,}' if weight != 1 else f'{npd:,}'
	numerator = f'{first} + {second}' if npd else first
	result = (tt / (2 if halve else 1) + weight * npd) * 100 / total
	display = f'{result:.2f}'.rstrip('0').rstrip('.')
	relation = '=' if abs(float(display) - result) < 1e-9 else '&asymp;'
	choice = f'({numerator}) &divide; {total:,} &times; 100 {relation} {display}{unit}'
	return choice


#============================================
def genotype_labels(counts: dict, colors: tuple) -> dict:
	"""Match BPQ's neutral wild types and tinted recessive allele boxes."""
	fills = tuple('#' + ''.join(f'{round(int(color[i:i + 2], 16) * .15 + 255 * .85):02X}'
		for i in (1, 3, 5)) for color in colors)
	spores = set(itertools.chain.from_iterable(counts))
	labels = {}
	for spore in spores:
		alleles = [color_span(allele, '#59636E') if allele == '+'
			else color_span(allele, color, fill)
			for allele, color, fill in zip(spore, colors, fills)]
		labels[spore] = '<code>' + ''.join(alleles) + '</code>'
	return labels


#============================================
def figure_panel(name: str, figures: list) -> dict:
	"""Arrange BPQ's authored drawings in a compact print panel."""
	panel = (f'<div id="{name}" style="display: grid; '
		f'grid-template-columns: repeat({len(figures)}, max-content); '
		'gap: 12px; width: max-content; text-align: center; font-size: 20px;">')
	for image, caption in figures:
		panel += (f'<figure style="margin: 0;">{image}'
			f'<figcaption>{caption}</figcaption></figure>')
	panel += '</div>'
	return {'figure': panel, 'figure_name': name}


#============================================
def tetrad_figure(counts: dict, genes: str, colors: tuple) -> dict:
	"""Keep set numbers aligned with the worksheet below the BPQ art."""
	asci = importlib.import_module('genemap_art.asci')
	figures = [(asci.ascus_svg(tetrad, genes, colors=colors), f'Set {number}')
		for number, tetrad in enumerate(counts, 1)]
	name = 'two_gene_tetrads' if len(genes) == 2 else 'three_gene_tetrads'
	return figure_panel(name, figures)


#============================================
def table(counts: dict, labels: dict) -> dict:
	"""Keep the numbered rows in display order and show their total at the bottom."""
	rows = [[str(number), *(labels[spore] for spore in tetrad), f'{count:,}']
		for number, (tetrad, count) in enumerate(counts.items(), 1)]
	rows.append(['<b>TOTAL</b>', '', '', '', '', f'<b>{sum(counts.values()):,}</b>'])
	block = {'table': {'columns': ['Set', 'Spore 1', 'Spore 2', 'Spore 3', 'Spore 4', 'Tetrads'],
		'rows': rows}}
	return block


#============================================
def two_gene_section(gene_map: object, linkage: object) -> tuple:
	"""Build a shared setup from BPQ's two-gene unlinked model."""
	bptools = importlib.import_module('bptools')
	genes = gene_map.get_gene_letters(2)
	colors = tuple('#' + color for color in bptools.light_and_dark_color_wheel(len(genes))[1])
	gene_labels = [color_span(gene, color) for gene, color in zip(genes.upper(), colors)]
	total = random.choice((200, 400, 500))
	for _ in range(100):
		totals = linkage.construct_progeny_counts('unlinked', random.randint(4, 15), total)
		pd, npd, tt = (totals[kind] for kind in ('pd', 'npd', 'tt'))
		if 0 < pd - npd <= total * 0.05:
			break
	else:
		raise ValueError('BPQ did not draw nearly equal, distinct ditype counts')
	by_class = linkage.assign_tetrads(totals, genes)
	labels = genotype_labels(by_class, colors)
	parental = ' and '.join(labels[spore] for spore in sorted(set(next(iter(by_class)))))
	rows = list(zip(by_class, ('PD', 'TT', 'NPD')))
	random.shuffle(rows)
	counts = {tetrad: by_class[tetrad] for tetrad, _ in rows}
	classification = tetrad_matching('Match each tetrad set to its class.', [kind for _, kind in rows])
	opened = f'Two haploid yeast strains, {parental}, were crossed.'
	setup = [{'text': opened}, tetrad_figure(counts, genes, colors), table(counts, labels),
		{'text': f'Use the table of {total:,} tetrads for questions 1&ndash;5. '
			'Circle one answer for each multiple-choice question.'}]
	linkage_choices = [ef_tools.bbq_html.clean_inline_html(choice) for choice in linkage.get_choices()]
	unlinked = linkage_choices[1]  # BPQ uses the second choice for its unlinked model.
	recombinant = calculation(tt, npd, total, '%', weight=1)
	questions = [
		classification,
		mc(f'Using the table above, determine the linkage between genes {gene_labels[0]} '
			f'and {gene_labels[1]}.', linkage_choices, unlinked,
			f'PD = {pd:,}, NPD = {npd:,}'),
		mc('Which calculation gives the percentage of recombinant spores?', [
			recombinant, calculation(tt, pd, total, '%', weight=1),
			calculation(tt, npd, total, '%', weight=1, halve=False),
			calculation(tt, 0, total, '%')], recombinant,
			'count two recombinant spores per TT and four per NPD'),
		mc('In a different cross, two crossovers occur between linked genes and both involve '
			'the same two chromatids. What class of tetrad results?',
			list(TETRAD_CLASS_LABELS.values()), TETRAD_CLASS_LABELS['PD'],
			'the second exchange restores the parental allele combinations'),
	]
	return setup, questions


#============================================
def ordered_ascus_question(ordered: object) -> tuple:
	"""Print BPQ's own Q5 statement, experimental counts, formula, and choices."""
	for _ in range(100):
		item = ordered.generate_question(5, 'mc', num_choices=4, two_across=True)
		if item is not None:
			break
	else:
		raise ValueError('BPQ did not draw a valid ordered-ascus question')
	question_html = re.sub(r'<h6>Background Information</h6>.*?(?=<h6>)', '',
		item.question_text, count=1, flags=re.DOTALL)
	statement = ef_tools.bbq_html.clean_statement_content(question_html)
	tables = [block for block in statement if 'html_table' in block]
	for name, block in zip(('ordered_asci', 'ordered_asci_formula'), tables, strict=True):
		table_html = block.pop('html_table')
		block['figure'] = f'<div id="{name}" style="width: max-content;">{table_html}</div>'
		block['figure_name'] = name
	choices = [ef_tools.bbq_html.clean_inline_html(choice) for choice in item.choices_list]
	question = {'statement': statement, 'choices': choices}
	answer = ('ABCDE'[item.answer_index], ef_tools.text_utils.choice_visible_text(choices[item.answer_index]))
	return question, [answer]


#============================================
def three_gene_section(gene_map: object, tetrad: object, solver: object) -> tuple:
	"""Draw one shared BPQ table and derive every key from the displayed spores."""
	bptools = importlib.import_module('bptools')
	genes = gene_map.get_gene_letters(3)
	colors = tuple('#' + color for color in bptools.light_and_dark_color_wheel(len(genes))[1])
	gene_labels = {gene: color_span(gene, color) for gene, color in zip(genes.upper(), colors)}
	order = gene_map.get_random_gene_order(genes)
	pool = [sorted(values) for values in gene_map.get_all_distance_triplets(msg=False)
		if len(set(values)) == 3 and sorted(values)[1] <= 24]
	for _ in range(100):
		target = random.choice(pool)
		total = gene_map.get_general_progeny_size(target) * 3
		counts = tetrad.construct_progeny_counts(genes, order, target, total)
		if tetrad.check_if_progeny_counts_are_valid(counts):
			break
	else:
		raise ValueError('BPQ did not draw a usable three-gene tetrad table')
	distances, solved_order, details = solver.solve_unordered_tetrad_three_gene(counts, genes)
	if sorted(distances.values()) != target or solved_order not in (order, order[::-1]):
		raise ValueError('BPQ tetrad counts disagree with the intended map')
	total = sum(counts.values())
	parental_row = max(counts, key=counts.get)
	labels = genotype_labels(counts, colors)
	parents = {row: ' and '.join(labels[spore] for spore in sorted(set(row)))
		for row in counts if tetrad.is_ditype(row)}
	counts = dict(sorted(counts.items()))
	setup = [{'text': 'Two haploid yeast strains were crossed. The table gives classes of unordered '
		f'tetrads. The loci are written in {", ".join(gene_labels.values())} order. '
		'A plus sign marks a wild-type allele.'}, tetrad_figure(counts, genes, colors),
		table(counts, labels),
		{'text': f'Use the table of {total:,} tetrads for questions 8&ndash;19.'},
		{'text': color_tetrad_classes('<b>Distance Formula:</b> Map distance (cM) = '
			'(&frac12; &times; TT + 3 &times; NPD) &divide; total tetrads &times; 100.')}]
	pairs = list(details)
	pair_labels = {pair: '&ndash;'.join(gene_labels[gene] for gene in pair) for pair in pairs}
	pair = random.choice(pairs)
	indices = tuple(genes.upper().index(gene) for gene in pair)
	parental = set(solver.get_pair_genotypes_from_tetrad(parental_row, indices))
	classes = []
	for row in counts:
		projected = solver.get_pair_genotypes_from_tetrad(row, indices)
		kind, alleles = solver.classify_pair_tetrad(projected)
		if kind == 'tetratype':
			classes.append('TT')
		else:
			classes.append('PD' if set(alleles) == parental else 'NPD')
	tallies = details[pair]
	support = f'{tallies["pd"]:,} PD tetrads and {tallies["npd"]:,} NPD tetrads'
	questions = [
		mc('Which pair of genotypes most likely came from the two haploid parents?',
			list(parents.values()), parents[parental_row],
			f'set {list(counts).index(parental_row) + 1} is the largest class'),
		tetrad_matching(f'Match each tetrad set to its class for genes {gene_labels[pair[0]]} '
			f'and {gene_labels[pair[1]]} only. You may use a choice more than once.', classes),
		mc(f'Which comparison provides evidence for linkage between genes {gene_labels[pair[0]]} '
			f'and {gene_labels[pair[1]]}?', [
			support, f'{tallies["tt"]:,} TT tetrads and {tallies["npd"]:,} NPD tetrads',
			f'{tallies["npd"]:,} PD tetrads and {tallies["pd"]:,} NPD tetrads',
			f'{tallies["pd"]:,} TT tetrads and {tallies["tt"]:,} PD tetrads'], support,
			'linked pairs show an excess of PD over NPD'),
	]
	for index, pair in enumerate(pairs):
		tt, npd = details[pair]['tt'], details[pair]['npd']
		other = details[pairs[(index + 1) % len(pairs)]]
		answer = calculation(tt, npd, total, ' cM')
		questions.append(mc(f'Which calculation gives the direct tetrad map estimate '
			f'for {pair_labels[pair]}?', [
				answer, calculation(tt, npd, total, ' cM', weight=1),
				calculation(tt, npd, total, ' cM', halve=False),
				calculation(other['tt'], other['npd'], total, ' cM')], answer,
			f'TT = {tt:,}, NPD = {npd:,}'))
	maps = {}
	for middle in genes.upper():
		left, right = sorted(set(genes.upper()) - {middle})
		first = distances[''.join(sorted(left + middle))]
		second = distances[''.join(sorted(middle + right))]
		maps[middle] = (f'{gene_labels[left]} &mdash; {first:g} cM &mdash; {gene_labels[middle]} '
			f'&mdash; {second:g} cM &mdash; {gene_labels[right]}')
	outer = max(distances, key=distances.get)
	questions.append(mc('Which map shows the gene order and the two adjacent interval distances?',
		list(maps.values()), maps[solved_order[1].upper()],
		f'{outer[0]} and {outer[1]} have the largest direct estimate, {distances[outer]:g} cM'))
	return setup, questions


#============================================
def karyotype_label(notation: str) -> str:
	"""Use BPQ's shaded monospace karyotype notation throughout the quiz."""
	markup = f'<code><b>{color_span(notation, "#000000", "#EEF3FA")}</b></code>'
	return markup


#============================================
def chromosome_questions(aneuploidy: object, bank_path: pathlib.Path) -> list:
	"""Use BPQ chromosome shapes and common whole-chromosome karyotypes."""
	with bank_path.open() as handle:
		bank = yaml.safe_load(handle)
	shapes = bank['matching pairs']
	choices = ['Acrocentric', 'Submetacentric', 'Metacentric', 'Acentric']
	shape = random.choice(choices)
	description = random.choice([text for text in shapes[shape] if 'letter' not in text])
	shape_labels = bank['replacement_rules']
	sex_extra = autosomal = None
	for _ in range(1000):
		_, (total, sex, change, chromosome) = aneuploidy.get_karyotype()
		if change == '+' and len(sex) == 3:
			sex_extra = f'{total},{"".join(sex)}'
		if change == '+' and chromosome in ('13', '18', '21'):
			autosomal = (total, ''.join(sex), chromosome)
		if sex_extra and autosomal:
			break
	else:
		raise ValueError('BPQ did not draw a common autosomal trisomy and a sex-chromosome trisomy')
	total, sex, chromosome = autosomal
	sex_words = {'XX': color_span('two X chromosomes', '#99004D'),
		'XY': color_span('one X and one Y chromosome', '#004D99')}
	other = 'XY' if sex == 'XX' else 'XX'
	wanted = f'{total} chromosomes, {sex_words[sex]}, and three copies of chromosome {chromosome}'
	distinct_autosome = random.choice(sorted({'13', '18', '21'} - {chromosome}))
	half_set = random.choice((5, 6, 7, 8))
	division = random.choice(('I', 'II'))
	gametes = '22, 22, 24, and 24' if division == 'I' else '22, 23, 23, and 24'
	separation = ['Homologous chromosomes in meiosis I', 'Sister chromatids in one cell in meiosis II',
		'Sister chromatids in both cells in meiosis II', 'Homologous chromosomes in meiosis II']
	count = random.choice((22, 24))
	outcome = '45 chromosomes, monosomy' if count == 22 else '47 chromosomes, trisomy'
	questions = [
		mc('Why are metaphase cells commonly used to prepare a karyotype?', [
			'Homologous chromosomes are paired and crossing over.',
			'Sister chromatids have reached opposite poles.',
			'The nuclear envelope has formed around each group of chromosomes.',
			'Chromosomes are condensed enough to distinguish and photograph.'],
			'Chromosomes are condensed enough to distinguish and photograph.'),
		mc('Two chromosomes in a Giemsa-stained metaphase spread are about the same length. '
			'Which feature helps determine whether they are homologs?', [
				'Their orientation on the slide', 'Their distance from each other on the slide',
				'Their pattern of light and dark bands', 'Their number of sister chromatids'],
			'Their pattern of light and dark bands'),
		mc(f'Which chromosome shape matches <i>&ldquo;{description}&rdquo;</i>?',
			[shape_labels[choice] for choice in choices], shape_labels[shape]),
		mc('Which karyotype shows an extra sex chromosome?',
			[karyotype_label(notation)
				for notation in (sex_extra, f'47,XX,+{distinct_autosome}', '45,X', '46,XY')],
			karyotype_label(sex_extra)),
		mc(f'Which description matches the karyotype {karyotype_label(f"{total},{sex},+{chromosome}")}?', [
			wanted, f'{total} chromosomes, {sex_words[other]}, and three copies of chromosome {chromosome}',
			f'{total} chromosomes, {sex_words[sex]}, and two copies of chromosome {chromosome}',
			f'{total} chromosomes, {sex_words[sex]}, and one copy of chromosome {chromosome}'], wanted),
		mc(f'A species normally has {2 * half_set} chromosomes in two sets. Cell I has three complete '
			f'sets ({3 * half_set} chromosomes). Cell II has two sets plus one extra chromosome '
			f'({2 * half_set + 1} chromosomes). Which cells show aneuploidy?',
			['Cell I only', 'Cell II only', 'Both cells', 'Neither cell'], 'Cell II only'),
		mc('During meiosis in a human cell, one nondisjunction event affects one chromosome pair. '
			f'The four products contain {gametes} chromosomes. What failed to separate?',
			separation.copy(), separation[0 if division == 'I' else 1]),
		mc(f'A {count}-chromosome product from question 26 fuses with a normal gamete. '
			'What is the resulting zygote\'s chromosome count and type of aneuploidy?', [
				'45 chromosomes, trisomy', '46 chromosomes, monosomy',
				'47 chromosomes, trisomy', '45 chromosomes, monosomy'], outcome),
	]
	return questions


#============================================
def build_quiz(date: str) -> tuple:
	"""Use the same sibling repository paths as the BBQ task importer."""
	settings = ef_tools.bbq_tasks.load_settings('bbq_settings.yml')
	paths = ef_tools.bbq_tasks.resolve_alias_map(settings['paths'])
	root = pathlib.Path(paths['bp_root'])
	mapping = root / 'inheritance-problems' / 'gene_mapping'
	cytogenetics = root / 'inheritance-problems' / 'cytogenetic_notation'
	generator_paths = ef_tools.bbq_tasks.build_pythonpath(settings).split(os.pathsep)
	# Match generator subprocesses by preferring the configured checkouts over site-packages.
	sys.path[:0] = [*generator_paths, str(mapping), str(cytogenetics)]
	gene_map = importlib.import_module('genemaplib')
	linkage = importlib.import_module('tetrad_unordered_2_gene-test_linkage')
	ordered = importlib.import_module('tetrad_ordered-centromere_distance')
	tetrad = importlib.import_module('tetradlib')
	solver = importlib.import_module('tetrad_solver_lib')
	aneuploidy = importlib.import_module('cytogenetic_notation-aneuploidy')
	two_setup, two_questions = two_gene_section(gene_map, linkage)
	two_questions.append(ordered_ascus_question(ordered))
	three_setup, three_questions = three_gene_section(gene_map, tetrad, solver)
	chromosomes = chromosome_questions(aneuploidy, root / 'matching_sets' / 'inheritance' / 'chromosome_shapes.yml')
	sections = []
	keys = []
	for title, setup, questions in (
			('Questions 1&ndash;7: Two-gene and ordered tetrads', two_setup, two_questions),
			('Questions 8&ndash;19: Three-gene tetrad mapping', three_setup, three_questions),
			('Questions 20&ndash;27: Karyotypes and aneuploidy', [], chromosomes)):
		section = {'chapter': title, 'questions': [question for question, _ in questions]}
		if setup:
			section['setup'] = setup
		sections.append(section)
		for question, answers in questions:
			if len(answers) != ef_tools.question_utils.question_span(question):
				raise ValueError('Each numbered answer row needs one key entry')
			keys.extend(answers)
	quiz = {'title': 'Genetics Quiz 4', 'date': date, 'document_type': 'quiz',
		'scoring_sections': len(sections), 'sections': sections}
	return quiz, keys


#============================================
def save_figures(quiz: dict, media_dir: pathlib.Path) -> None:
	"""Replace authored panels with captured images for DOCX placement."""
	blocks = []
	for section in quiz['sections']:
		blocks.extend(section.get('setup', []))
		for question in section['questions']:
			blocks.extend(question['statement'])
	figures = {block['figure_name']: block for block in blocks if 'figure' in block}
	source = ''.join(block['figure'] for block in figures.values())
	width = ef_tools.style_loader.load_styles()['page']['image_max_width']
	# Three and six 156px drawings with 12px gaps occupy 492px and 996px.
	widths = {'two_gene_tetrads': round(width * 492 / 996, 2)}
	targets = {f'#{name}': widths.get(name, width) for name in figures}
	with ef_tools.html_renderer.HtmlRenderer() as renderer:
		# LibreOffice distorts the ordered spores' layered CSS gradients in the SVG export.
		captures = renderer.render(source, targets, label='Genetics Quiz 4', png_targets=('#ordered_asci',))
	media_dir.mkdir(exist_ok=True)
	for name, block in figures.items():
		data = captures[f'#{name}']
		suffix = '.svg' if ef_tools.svg_media.is_svg(data) else '.png'
		path = media_dir / (name + suffix)
		path.write_bytes(data)
		block.clear()
		block['image'] = str(path.relative_to(media_dir.parent))
		if name in widths:
			block['width_inches'] = widths[name]


#============================================
def main() -> None:
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('-o', '--output', required=True, type=pathlib.Path)
	parser.add_argument('-d', '--date', default='2026-12-01', type=datetime.date.fromisoformat)
	args = parser.parse_args()
	output = args.output
	key = output.with_name(output.stem + '-key.txt')
	media_dir = output.with_name(output.stem + '_files')
	if output.suffix not in ('.yaml', '.yml'):
		raise ValueError('Output must be .yaml or .yml')
	quiz, keys = build_quiz(args.date.isoformat())
	output.parent.mkdir(parents=True, exist_ok=True)
	save_figures(quiz, media_dir)
	ef_tools.exam_yaml_writer.write_exam_yaml(quiz, str(output))
	points = ef_tools.question_utils.count_total_points(quiz['sections'])
	answers = '\n'.join(f'{number:2d}. {letter}. {answer}' for number, (letter, answer) in enumerate(keys, 1))
	with key.open('w') as handle:
		handle.write(f'Genetics Quiz 4 - Instructor key\n{args.date:%B} {args.date.day}, {args.date:%Y}\n\n'
			f'Half a point per match and one point per multiple-choice question. '
			f'{points:g} points total across {len(keys)} numbered rows.\n\n{answers}\n')


if __name__ == '__main__':
	main()
