# Install

Installation makes the local conversion commands available. The standard output is an editable
DOCX; PDF export uses the repository's macOS LibreOffice script.

## Requirements

- Python 3.12 and Bash.
- Runtime packages in [../pip_requirements.txt](../pip_requirements.txt); development packages in
  [../pip_requirements-dev.txt](../pip_requirements-dev.txt).
- Playwright Chromium for HTML tables, MathML, and JavaScript canvas capture.
- Poppler's `pdftocairo` for SVG capture. Without it, capture falls back to PNG with a warning.
- Fontconfig for automatic text-choice measurement. [../Brewfile](../Brewfile) declares it.
- LibreOffice at `/Applications/LibreOffice.app` to create PDFs on this macOS host.

## Install steps

From the repository root, install the Python packages and browser used by the renderer:

```bash
source source_me.sh
python3 -m pip install -r pip_requirements.txt
python3 -m pip install -r pip_requirements-dev.txt
playwright install chromium
```

On macOS, `brew bundle` installs the system tools declared in [../Brewfile](../Brewfile).
Install LibreOffice separately when PDF export is needed. Run every command that launches
LibreOffice outside the sandbox on this host.

## Generator checkouts

Formatting existing YAML, BBQ, or HTML does not need a Biology Problems checkout. Generating an
exam from a task CSV does. [../bbq_settings.yml](../bbq_settings.yml) defines paths to the sibling
Biology Problems and QTI Package Maker repositories; pass `-s` to the task-CSV converter to use a
different settings file.

The Genetics Final recipe draws its main questions from the sibling Biology Problems generators and
its Fun Points from their bonus and matching generators. The recipe reads
`task_files/genetics_final.csv` in this repository.

## Fonts and sharing

The converter bundles and fully embeds Atkinson Hyperlegible Next, Atkinson Hyperlegible Mono, and
Noto Sans faces. Atkinson makes characters such as `I`, `l`, `1`, `O`, and `0` easier to tell apart;
Noto Sans supplies Greek symbols. Generated DOCX files therefore remain editable when the recipient
does not already have those fonts installed.

The optional sharing-copy command adds a removable Mac note: download the static Next and Mono font
files from the Braille Institute, open them in Finder, click **Install** in Font Book, then restart
Word. Install Regular, Bold, Italic, and Bold Italic for each family.

## Verify install

```bash
source source_me.sh && python3 converters/yaml_to_exam_docx.py --help
```
