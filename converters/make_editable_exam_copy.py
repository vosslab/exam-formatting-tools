#!/usr/bin/env python3
"""Create an editable exam sharing copy with embedded fonts and a Mac installation note."""

# Standard Library
import argparse

# Pip Modules
import docx

# Local Repo Modules
import ef_tools.docx_fonts
import ef_tools.style_loader


#============================================
def main() -> None:
	"""Read the exam and save its colleague-facing copy."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('input', help='Exam DOCX')
	parser.add_argument('output', help='Editable sharing DOCX')
	args = parser.parse_args()
	document = docx.Document(args.input)
	styles = ef_tools.style_loader.load_styles()
	ef_tools.docx_fonts.embed_fonts(document, styles['fonts'])
	ef_tools.docx_fonts.add_font_installation_note(document)
	document.save(args.output)
	print(f'Saved editable sharing copy: {args.output}')


#============================================
if __name__ == '__main__':
	main()
