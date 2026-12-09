"""Embed bundled fonts in editable Word documents and add a sharing note."""

# Standard Library
import pathlib
import struct
import uuid

# Pip Modules
import docx.oxml
import docx.oxml.ns
import docx.opc.constants
import docx.opc.oxml
import docx.opc.part


FONT_ROOT = pathlib.Path(__file__).resolve().parent.parent / 'assets' / 'fonts'
FONT_FAMILIES = {
	'Atkinson Hyperlegible Next': 'atkinson_next',
	'Atkinson Hyperlegible Mono': 'atkinson_mono',
	'Atkinson Hyperlegible Mono Regular': 'atkinson_mono',
	'Noto Sans': 'noto_sans',
}
FONT_FACES = {
	'regular': 'embedRegular', 'bold': 'embedBold',
	'italic': 'embedItalic', 'bold_italic': 'embedBoldItalic',
}


#============================================
def read_editable_font(path: pathlib.Path) -> bytes:
	"""Read a TrueType font only when its OS/2 rights allow editable embedding."""
	data = path.read_bytes()
	if len(data) < 32 or data[:4] != b'\x00\x01\x00\x00':
		raise ValueError(f'Expected a TrueType font: {path}')
	table_count = struct.unpack_from('>H', data, 4)[0]
	if 12 + table_count * 16 > len(data):
		raise ValueError(f'Truncated TrueType directory: {path}')
	for index in range(table_count):
		tag, offset, length = struct.unpack_from('>4s4xII', data, 12 + index * 16)
		if tag != b'OS/2':
			continue
		if length < 10 or offset + length > len(data):
			raise ValueError(f'Truncated OS/2 table: {path}')
		permissions = struct.unpack_from('>H', data, offset + 8)[0]
		# Full fonts honor the no-subsetting bit; preview-only and bitmap-only do not allow this use.
		if permissions & 0x0202 or (permissions & 0x000c and not permissions & 0x0008):
			raise ValueError(f'Font does not permit editable outline embedding: {path}')
		return data
	raise ValueError(f'Font has no OS/2 embedding permissions: {path}')


#============================================
def embed_fonts(document: object, fonts: dict) -> None:
	"""Attach complete static faces for the bundled families used by the exam styles."""
	relations = docx.opc.constants.RELATIONSHIP_TYPE
	font_table = document.part.part_related_by(relations.FONT_TABLE)
	root = docx.oxml.parse_xml(font_table.blob)
	families = {fonts[key] for key in ('primary', 'fallback', 'docx_monospace_face', 'symbols')}
	for family in sorted(families.intersection(FONT_FAMILIES)):
		font = next((node for node in root if node.get(docx.oxml.ns.qn('w:name')) == family), None)
		if font is None:
			font = docx.oxml.OxmlElement('w:font')
			font.set(docx.oxml.ns.qn('w:name'), family)
			root.append(font)
		if family == 'Atkinson Hyperlegible Mono Regular' and font.find(
				docx.oxml.ns.qn('w:altName')) is None:
			alternative = docx.oxml.OxmlElement('w:altName')
			alternative.set(docx.oxml.ns.qn('w:val'), 'Atkinson Hyperlegible Mono')
			font.insert(0, alternative)
		for face, tag in FONT_FACES.items():
			if font.find(docx.oxml.ns.qn(f'w:{tag}')) is not None:
				continue
			data = bytearray(read_editable_font(FONT_ROOT / FONT_FAMILIES[family] / f'{face}.ttf'))
			key = uuid.uuid4()
			# OOXML reverses the GUID bytes and XORs the first two 16-byte blocks.
			mask = key.bytes[::-1]
			for index in range(32):
				data[index] ^= mask[index % 16]
			part = docx.opc.part.Part(
				document.part.package.next_partname('/word/fonts/font%d.odttf'),
				'application/vnd.openxmlformats-officedocument.obfuscatedFont',
				bytes(data), document.part.package)
			embedded = docx.oxml.OxmlElement(f'w:{tag}')
			embedded.set(docx.oxml.ns.qn('r:id'), font_table.relate_to(part, relations.FONT))
			embedded.set(docx.oxml.ns.qn('w:fontKey'), '{' + str(key).upper() + '}')
			embedded.set(docx.oxml.ns.qn('w:subsetted'), '0')
			font.append(embedded)
	font_table._blob = docx.opc.oxml.serialize_part_xml(root)
	for name, value in (('embedTrueTypeFonts', '1'), ('embedSystemFonts', '1'), ('saveSubsetFonts', '0')):
		element = document.settings.element.find(docx.oxml.ns.qn(f'w:{name}'))
		if element is None:
			element = docx.oxml.OxmlElement(f'w:{name}')
			document.settings.element.insert_element_before(element,
				'w:saveFormsData', 'w:mirrorMargins', 'w:hideSpellingErrors',
				'w:activeWritingStyle', 'w:proofState', 'w:defaultTabStop', 'w:compat')
		element.set(docx.oxml.ns.qn('w:val'), value)


#============================================
def add_font_installation_note(document: object) -> None:
	"""Prepend a removable instructor note to a colleague's editable copy."""
	anchor = document.paragraphs[0]
	heading = anchor.insert_paragraph_before(style='Normal')
	heading.add_run('Editing this exam on a Mac').bold = True
	paragraph = anchor.insert_paragraph_before(style='Normal')
	paragraph.add_run(
		"Braille Institute's free Atkinson Hyperlegible fonts make characters such as I, l, 1 "
		'and O, 0 easier to distinguish, especially for readers with low vision. '
		'Next is used for prose; Mono keeps DNA sequences aligned.')
	paragraph = anchor.insert_paragraph_before(style='Normal')
	paragraph.add_run(
		'Full fonts are embedded for editing. Mac installation: download Next and Mono from '
		'https://brailleinstitute.org/freefont/, unzip, then double-click the static .otf or .ttf '
		'files in Finder and click Install in Font Book. Install Regular, Bold, Italic and Bold Italic; '
		'quit and reopen Word. Delete this note before printing.')
