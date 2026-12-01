#!/usr/bin/env python3
"""Compose a 20-point print quiz from BPQ tetrads and cytogenetics."""

# Standard Library
import argparse
import datetime
import importlib
import itertools
import pathlib
import random
import sys

# PIP3 Modules
import yaml

# Local Repo Modules
import ef_tools.bbq_tasks
import ef_tools.exam_yaml_writer
import ef_tools.question_utils
import ef_tools.text_utils


#============================================
def mc(stem: str, choices: list, correct: str, explanation: str = '') -> tuple:
	"""Keep the key bound to the printed choices after shuffling."""
	if not 3 <= len(choices) == len(set(choices)) <= 5 or correct not in choices:
		raise ValueError(f'Ambiguous quiz choices for {stem}')
	random.shuffle(choices)
	question = {'statement': [{'text': stem}], 'choices': choices}
	key = ef_tools.text_utils.choice_visible_text(correct)
	if explanation:
		key += f' ({explanation})'
	return question, ('ABCDE'[choices.index(correct)], key)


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
def table(counts: dict) -> dict:
	"""Keep the rows in the same order as the numbered questions reference."""
	rows = [[str(number), *(f'<code>{spore}</code>' for spore in tetrad), f'{count:,}']
		for number, (tetrad, count) in enumerate(counts.items(), 1)]
	block = {'table': {'columns': ['Set', 'Spore 1', 'Spore 2', 'Spore 3', 'Spore 4', 'Tetrads'],
		'rows': rows}}
	return block


#============================================
def two_gene_section(gene_map: object, linkage: object, ordered: object) -> tuple:
	"""Start with BPQ's two-gene unlinked model and add an ordered-ascus question."""
	genes = gene_map.get_gene_letters(2)
	total = random.choice((200, 400, 500))
	for _ in range(100):
		totals = linkage.construct_progeny_counts('unlinked', random.randint(4, 15), total)
		pd, npd, tt = (totals[kind] for kind in ('pd', 'npd', 'tt'))
		if 0 < pd - npd <= total * 0.05:
			break
	else:
		raise ValueError('BPQ did not draw nearly equal, distinct ditype counts')
	by_class = linkage.assign_tetrads(totals, genes)
	parental = ' and '.join(f'<code>{spore}</code>' for spore in sorted(set(next(iter(by_class)))))
	rows = list(zip(by_class, ('PD', 'TT', 'NPD')))
	random.shuffle(rows)
	counts = {tetrad: by_class[tetrad] for tetrad, _ in rows}
	classes = ', '.join(kind for _, kind in rows)
	class_choices = [', '.join(order) for order in itertools.permutations(('PD', 'TT', 'NPD'))]
	class_choices.remove(classes)
	opened = f'Two haploid yeast strains, {parental}, were crossed.'
	setup = [{'text': opened}, table(counts),
		{'text': f'Use the table of {total:,} tetrads for questions 1&ndash;3. '
			'Circle one answer per question.'}]
	independent = 'The similar PD and NPD counts support independent assortment.'
	recombinant = calculation(tt, npd, total, '%', weight=1)
	questions = [
		mc('How are sets 1, 2, and 3 classified, in that order?',
			random.sample(class_choices, 3) + [classes], classes, 'compare each spore set to the parents'),
		mc(f'What do the counts suggest about the relationship between genes {genes[0].upper()} '
			f'and {genes[1].upper()}?', [
				independent, 'The similar PD and NPD counts support tight linkage.',
				'The size of the TT class establishes linkage.',
				'Independent assortment requires exactly equal PD and NPD counts.'], independent,
			f'PD = {pd:,}, NPD = {npd:,}'),
		mc('Which calculation gives the percentage of recombinant spores?', [
			recombinant, calculation(tt, pd, total, '%', weight=1),
			calculation(tt, npd, total, '%', weight=1, halve=False),
			calculation(tt, 0, total, '%')], recombinant,
			'count two recombinant spores per TT and four per NPD'),
		mc('In a different cross, two crossovers occur between linked genes and both involve '
			'the same two chromatids. What class of tetrad results?',
			['Parental ditype (PD)', 'Nonparental ditype (NPD)', 'Tetratype (TT)'],
			'Parental ditype (PD)', 'the second exchange restores the parental allele combinations'),
	]
	asci = ordered.get_asci_counts(random.randint(10, 22))
	fds = sum(asci[pattern] for pattern in ordered.parental_patterns)
	double_blocks = sum(count for pattern, count in asci.items() if pattern[2:6] in ('++++', 'aaaa'))
	total = sum(asci.values())
	alternating = total - fds - double_blocks
	sds = double_blocks + alternating
	distance = calculation(sds, 0, total, ' cM')
	distance = distance.replace(f'&times; {sds:,}', f'&times; ({double_blocks:,} + {alternating:,})', 1)
	questions.append(mc(f'In a separate cross, {total:,} ordered asci gave {fds:,} with a 4:4 pattern, '
		f'{double_blocks:,} with a 2:4:2 pattern, and {alternating:,} with a 2:2:2:2 pattern. '
		'Which calculation gives the gene-to-centromere distance?', [
			distance, calculation(fds, 0, total, ' cM'),
			calculation(sds, 0, total, ' cM', halve=False),
			calculation(double_blocks, 0, total, ' cM')], distance,
		'count both second-division segregation patterns with half weight'))
	return setup, questions


#============================================
def three_gene_section(gene_map: object, tetrad: object, solver: object) -> tuple:
	"""Draw one shared BPQ table and derive every key from the displayed spores."""
	genes = gene_map.get_gene_letters(3)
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
	parents = {row: ' and '.join(f'<code>{spore}</code>' for spore in sorted(set(row)))
		for row in counts if tetrad.is_ditype(row)}
	counts = dict(sorted(counts.items()))
	setup = [{'text': 'Two haploid yeast strains were crossed. The table gives classes of unordered '
		f'tetrads. The loci are written in {", ".join(genes.upper())} order. '
		'A plus sign marks a wild-type allele.'}, table(counts),
		{'text': f'Use the table of {total:,} tetrads for questions 6&ndash;12.'}]
	row_number, row = random.choice([(number, row) for number, row in enumerate(counts, 1)
		if not tetrad.is_ditype(row)])
	classes = []
	for indices in itertools.combinations(range(3), 2):
		projected = solver.get_pair_genotypes_from_tetrad(row, indices)
		kind, alleles = solver.classify_pair_tetrad(projected)
		parental = solver.get_pair_genotypes_from_tetrad(parental_row, indices)
		classes.append('TT' if kind == 'tetratype' else 'PD' if set(alleles) == set(parental) else 'NPD')
	pairs = list(details)
	pair_labels = [f'{pair[0]}&ndash;{pair[1]}' for pair in pairs]
	pair = random.choice(pairs)
	tallies = details[pair]
	support = f'{tallies["pd"]:,} PD tetrads and {tallies["npd"]:,} NPD tetrads'
	class_choices = sorted({', '.join(pattern) for ditype in ('PD', 'NPD')
		for pattern in itertools.permutations((ditype, 'TT', 'TT'))})
	correct_classes = ', '.join(classes)
	class_choices.remove(correct_classes)
	questions = [
		mc('Which pair of genotypes most likely came from the two haploid parents?',
			list(parents.values()), parents[parental_row],
			f'set {list(counts).index(parental_row) + 1} is the largest class'),
		mc(f'How is set {row_number} classified for {", ".join(pair_labels[:-1])}, and {pair_labels[-1]}, '
			'in that order?', random.sample(class_choices, 3) + [correct_classes], correct_classes),
		mc(f'Which comparison provides evidence for linkage between genes {pair[0]} and {pair[1]}?', [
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
			f'for {pair[0]}&ndash;{pair[1]}?', [
				answer, calculation(tt, npd, total, ' cM', weight=1),
				calculation(tt, npd, total, ' cM', halve=False),
				calculation(other['tt'], other['npd'], total, ' cM')], answer,
			f'TT = {tt:,}, NPD = {npd:,}'))
	maps = {}
	for middle in genes.upper():
		left, right = sorted(set(genes.upper()) - {middle})
		first = distances[''.join(sorted(left + middle))]
		second = distances[''.join(sorted(middle + right))]
		maps[middle] = f'{left} &mdash; {first:g} cM &mdash; {middle} &mdash; {second:g} cM &mdash; {right}'
	outer = max(distances, key=distances.get)
	questions.append(mc('Which map shows the gene order and the two adjacent interval distances?',
		list(maps.values()), maps[solved_order[1].upper()],
		f'{outer[0]} and {outer[1]} have the largest direct estimate, {distances[outer]:g} cM'))
	return setup, questions


#============================================
def chromosome_questions(aneuploidy: object, bank_path: pathlib.Path) -> list:
	"""Use BPQ chromosome shapes and common whole-chromosome karyotypes."""
	with bank_path.open() as handle:
		shapes = yaml.safe_load(handle)['matching pairs']
	choices = ['Acrocentric', 'Submetacentric', 'Metacentric', 'Acentric']
	shape = random.choice(choices)
	description = random.choice([text for text in shapes[shape] if 'letter' not in text])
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
	sex_words = {'XX': 'two X chromosomes', 'XY': 'one X and one Y chromosome'}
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
		mc(f'Which chromosome shape matches <i>&ldquo;{description}&rdquo;</i>?', choices, shape),
		mc('Which karyotype shows an extra sex chromosome?',
			[sex_extra, f'47,XX,+{distinct_autosome}', '45,X', '46,XY'], sex_extra),
		mc(f'Which description matches the karyotype <b>{total},{sex},+{chromosome}</b>?', [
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
		mc(f'A {count}-chromosome product from question 19 fuses with a normal gamete. '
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
	for path in [*ef_tools.bbq_tasks.build_pythonpath(settings).split(':'), str(mapping), str(cytogenetics)]:
		if path not in sys.path:
			sys.path.append(path)
	gene_map = importlib.import_module('genemaplib')
	linkage = importlib.import_module('tetrad_unordered_2_gene-test_linkage')
	ordered = importlib.import_module('tetrad_ordered-centromere_distance')
	tetrad = importlib.import_module('tetradlib')
	solver = importlib.import_module('tetrad_solver_lib')
	aneuploidy = importlib.import_module('cytogenetic_notation-aneuploidy')
	two_setup, two_questions = two_gene_section(gene_map, linkage, ordered)
	three_setup, three_questions = three_gene_section(gene_map, tetrad, solver)
	chromosomes = chromosome_questions(aneuploidy, root / 'matching_sets' / 'inheritance' / 'chromosome_shapes.yml')
	sections = []
	keys = []
	for title, setup, questions in (
			('Questions 1&ndash;5: Two-gene and ordered tetrads', two_setup, two_questions),
			('Questions 6&ndash;12: Three-gene tetrad mapping', three_setup, three_questions),
			('Questions 13&ndash;20: Karyotypes and aneuploidy', [], chromosomes)):
		section = {'chapter': title, 'questions': [question for question, _ in questions]}
		if setup:
			section['setup'] = setup
		sections.append(section)
		keys.extend(answer for _, answer in questions)
	if ef_tools.question_utils.count_total_points(sections) != 20 or len(keys) != 20:
		raise ValueError('Genetics Quiz 4 requires 20 one-point questions')
	quiz = {'title': 'Genetics Quiz 4', 'date': date, 'document_type': 'quiz',
		'scoring_sections': len(sections), 'sections': sections}
	return quiz, keys


#============================================
def main() -> None:
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('-o', '--output', required=True, type=pathlib.Path)
	parser.add_argument('-d', '--date', default='2026-12-01', type=datetime.date.fromisoformat)
	args = parser.parse_args()
	output = args.output
	key = output.with_name(output.stem + '-key.txt')
	if output.suffix not in ('.yaml', '.yml'):
		raise ValueError('Output must be .yaml or .yml')
	for path in (output, key):
		if path.exists():
			raise FileExistsError(f'Existing quiz artifact: {path}; choose a new output filename')
	quiz, keys = build_quiz(args.date.isoformat())
	output.parent.mkdir(parents=True, exist_ok=True)
	ef_tools.exam_yaml_writer.write_exam_yaml(quiz, str(output))
	answers = '\n'.join(f'{number:2d}. {letter}. {answer}' for number, (letter, answer) in enumerate(keys, 1))
	with key.open('x') as handle:
		handle.write(f'Genetics Quiz 4 - Instructor key\n{args.date:%B} {args.date.day}, {args.date:%Y}\n\n'
			f'One point per question, 20 points total.\n\n{answers}\n')


if __name__ == '__main__':
	main()
