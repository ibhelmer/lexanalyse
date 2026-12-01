# LexAnalyse

A Python 3.10+ character frequency analysis tool for linguistics, text statistics and classical cryptography education.

Copyright 2026 Ib Helmer Nielsen. Licensed under Apache-2.0; see LICENSE and NOTICE.

## Windows standalone executable

Download the LexAnalyse-Windows-x64 artifact from a successful run of the [Windows executable workflow](https://github.com/ibhelmer/lexanalyse/actions/workflows/windows-build.yml). GitHub may require sign-in for artifact downloads. Extract the ZIP before running the executable. No Python installation or IDE is required on the target computer.

Double-click LexAnalyse.exe to open the desktop interface. Choose a document, encoding and analysis mode, optionally select reference corpora, then click Analyze. Use the Frequency table, Frequency chart and Language comparison tabs to inspect results. Export CSV saves the observed counts. The built-in example references are demonstration texts, not authoritative language profiles.

For automation, use LexAnalyse-cli.exe from PowerShell in the extracted directory:

    .\LexAnalyse-cli.exe --help
    .\LexAnalyse-cli.exe examples/danish.txt --plot
    .\LexAnalyse-cli.exe document.pdf --reference examples/english.txt --plot

The GUI executable opens a desktop window; the CLI executable accepts terminal arguments. It is not digitally signed and Windows may display a reputation warning. Verify its origin before running it.

### Build the executable locally

On Windows x64, install Python 3.12, clone the repository, create and activate a virtual environment as described below, and run:

    powershell -ExecutionPolicy Bypass -File .\build-windows.ps1

The script installs build dependencies, runs unit tests, packages the application using PyInstaller, and smoke-tests the executable. The outputs are dist/LexAnalyse.exe (GUI) and dist/LexAnalyse-cli.exe (CLI). Distribute LICENSE and NOTICE alongside it, including applicable third-party license notices for bundled dependencies when redistributing. Windows builds must be produced on Windows. The executable bundles Python and dependencies rather than translating all Python code to native machine code.

## Installation

Clone the repository using Git and create an isolated Python environment:

    git clone https://github.com/ibhelmer/lexanalyse.git
    cd lexanalyse
    python -m venv .venv

Activate the virtual environment before installing dependencies.

Linux/macOS:

    source .venv/bin/activate

Windows PowerShell:

    .\.venv\Scripts\Activate.ps1

Install dependencies:

    python -m pip install -r requirements.txt

Use python3 instead of python where required. On Debian/Ubuntu, install python3-venv if the venv module is unavailable. No IDE is required.

## Usage

Start the GUI with:

    python gui.py

Tkinter is included in typical Windows/macOS Python installations. On Debian/Ubuntu, install python3-tk for the GUI. A desktop session is required.

For command-line usage:

    python main.py examples/danish.txt --plot
    python main.py document.pdf --reference examples/english.txt --reference examples/danish.txt --plot
    python main.py page.html --mode symbols --csv frequencies.csv
    python main.py legacy.txt --encoding cp1252
    python main.py examples/german.txt --case-sensitive --top 20

Run the commands from the project root in any terminal. Any editor or IDE may be used for development; select the virtual environment interpreter if applicable.

## Supported inputs

TXT, CSV, Markdown, LOG and JSON are analyzed as raw text, including syntax in symbols mode. HTML and XML are parsed to extract text; HTML scripts, styles and head elements are omitted. HTML extraction is not equivalent to browser rendering (CSS-hidden text may remain). DOCX includes body paragraphs and table cells, but not headers, footers or embedded images. PDF extracts embedded text; scanned PDFs require external OCR and encrypted PDFs are rejected. Reading order in complex PDFs may differ from visual order.

Automatic encoding detection checks BOMs, ASCII and UTF-8, then uses charset-normalizer. Detection of legacy encodings is heuristic and may be incorrect, especially for short texts. Override with --encoding ascii, utf-8, utf-8-sig, utf-16, utf-16-le, utf-32, iso-8859-1, iso-8859-15, cp1252, cp1250 or cp850. Encoding options apply to text files, not PDF or DOCX.

## Analysis

Text is normalized to Unicode NFC and lowercased unless --case-sensitive is supplied. Letters mode counts Unicode alphabetic code points; symbols mode counts all code points including whitespace. Counts are not grapheme clusters. Relative frequency is count divided by total selected characters times 100.

Supply one or more --reference files to compare against language corpora. All references use identical normalization and filtering. The reported total variation distance ranges from 0 (identical distributions) to 1 (disjoint distributions). It is not a language identification probability. The included Danish, English and German examples are tiny demonstration texts, not authoritative language frequency tables; use large representative corpora for meaningful comparisons. The chart displays the most common observed characters, while distance uses the full union of observed and reference characters.

CSV export includes every observed character, its Unicode code point, count and percentage. Character labels use Python repr notation so whitespace and formula-like symbols remain identifiable.

## Structure

- gui.py: desktop interface using Tkinter and Matplotlib
- main.py: CLI, reporting, plotting and CSV export
- readers.py: document extraction and character decoding
- analysis.py: Unicode normalization, frequency calculations and comparison
- examples/: demonstration corpora
- tests/: unit tests

## Tests

    python -m unittest discover -s tests -v

Files are processed locally. Only analyze trusted documents or use an isolated environment for untrusted files. Large documents are loaded into memory.

## License

Apache License 2.0. Copyright 2026 Ib Helmer Nielsen.
