"""Check that shared exams carry editable fonts through python-docx round trips."""

# Standard Library
import pathlib
import struct
import xml.etree.ElementTree
import zipfile

# Pip Modules
import docx
import pytest

# Local Repo Modules
import ef_tools.docx_fonts
import yaml_to_exam_docx


#============================================
def test_exam_fonts_and_note_survive_editing(tmp_path: pathlib.Path) -> None:
	"""The converter embeds complete faces and a sharing edit keeps their package parts."""
	path = tmp_path / 'exam.docx'
	exam = {'title': 'Font sharing test', 'sections': [{'questions': [{
		'statement': [{'text': 'Compare <code>ATGC</code> and &chi;<sup>2</sup>.'}],
		'choices': ['A', 'B'],
	}]}]}
	yaml_to_exam_docx.build_document(exam, str(path))
	document = docx.Document(path)
	original_paragraphs = [paragraph.text for paragraph in document.paragraphs]
	assert not original_paragraphs[0].startswith('Editing this exam')
	ef_tools.docx_fonts.add_font_installation_note(document)
	assert document.paragraphs[0].text == 'Editing this exam on a Mac'
	assert 'Font Book' in document.paragraphs[2].text
	assert [paragraph.text for paragraph in document.paragraphs[3:]] == original_paragraphs
	# A save after opening mirrors both the Fun Points appender and a colleague editing the file.
	document.save(path)
	namespaces = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
		'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
	w = '{' + namespaces['w'] + '}'
	r = '{' + namespaces['r'] + '}'
	with zipfile.ZipFile(path) as archive:
		table = xml.etree.ElementTree.fromstring(archive.read('word/fontTable.xml'))
		relations = xml.etree.ElementTree.fromstring(archive.read('word/_rels/fontTable.xml.rels'))
		targets = {node.get('Id'): node.get('Target') for node in relations}
		embedded_count = 0
		for family, folder in (
			('Atkinson Hyperlegible Next', 'atkinson_next'),
			('Atkinson Hyperlegible Mono Regular', 'atkinson_mono'), ('Noto Sans', 'noto_sans'),
		):
			font = table.find(f'w:font[@w:name="{family}"]', namespaces)
			assert font is not None
			for face, tag in (('regular', 'embedRegular'), ('bold', 'embedBold'),
				('italic', 'embedItalic'), ('bold_italic', 'embedBoldItalic')):
				node = font.find(f'w:{tag}', namespaces)
				assert node is not None
				assert node.get(w + 'subsetted') == '0'
				key = bytes.fromhex(node.get(w + 'fontKey').strip('{}').replace('-', ''))[::-1]
				data = bytearray(archive.read('word/' + targets[node.get(r + 'id')]))
				for index in range(32):
					data[index] ^= key[index % 16]
				original = ef_tools.docx_fonts.FONT_ROOT / folder / f'{face}.ttf'
				assert bytes(data) == original.read_bytes()
				embedded_count += 1
		assert embedded_count == 12
		settings = xml.etree.ElementTree.fromstring(archive.read('word/settings.xml'))
		assert settings.find('w:embedTrueTypeFonts', namespaces).get(w + 'val') == '1'
		assert settings.find('w:saveSubsetFonts', namespaces).get(w + 'val') == '0'


#============================================
@pytest.mark.parametrize('permissions', [0x0002, 0x0004, 0x0200])
def test_reject_font_permissions_that_prevent_editing(
		tmp_path: pathlib.Path, permissions: int) -> None:
	"""Restricted, preview-only and bitmap-only fonts cannot produce an editable outline font."""
	data = bytearray((ef_tools.docx_fonts.FONT_ROOT / 'atkinson_next' / 'regular.ttf').read_bytes())
	for index in range(struct.unpack_from('>H', data, 4)[0]):
		tag, offset = struct.unpack_from('>4s4xI', data, 12 + index * 16)
		if tag == b'OS/2':
			struct.pack_into('>H', data, offset + 8, permissions)
			break
	path = tmp_path / 'restricted.ttf'
	path.write_bytes(data)
	with pytest.raises(ValueError, match='does not permit editable'):
		ef_tools.docx_fonts.read_editable_font(path)
