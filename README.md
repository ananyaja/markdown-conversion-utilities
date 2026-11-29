# Markdown Conversion Utilities

[![Python 3.7+](https://img.shields.io/badge/python-3.7%2B-blue.svg)](https://www.python.org/)
[![Frontend](https://img.shields.io/badge/web-HTML5%20%7C%20CSS3%20%7C%20JS-orange.svg)](#browser-utilities)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **Live Web App:** [https://ananyaja.github.io/markdown-conversion-utilities/](https://ananyaja.github.io/markdown-conversion-utilities/)

Converts CSV files and plain text chunks into clean GitHub Markdown tables with `<br>` cell wrapping.  
Available both as focused Python CLI scripts (`python/`) for batch pipeline processing and zero-dependency browser utilities (`index.html` and `web/`).  
Prevents wide cells from breaking table layout and eliminates manual pipe-table formatting.

---

## Repository Structure

```text
markdown-conversion-utilities/
├── index.html
├── README.md
├── python/
│   ├── csv_to_markdown.py
│   └── text_to_markdown.py
├── results/
│   ├── orders.md
│   └── scheduled.md
├── samples/
│   ├── orders.csv
│   └── scheduled.txt
└── web/
    ├── csv_converter.html
    └── text_converter.html
```

---

## Key Features

- **Separate Focused Scripts:** Dedicated CLI utilities for direct CSV conversion (`csv_to_markdown.py`) and chunked text conversion (`text_to_markdown.py`).
- **`<br>` Cell Wrapping:** Wraps long cell text cleanly with `<br>` tags, escapes `|` characters, pads uneven rows, and reads `utf-8-sig` encoded files.
- **Flexible Column Limits:** Supports explicit per-column wrap widths via `--limits` and automatic column capping via `--max-col-width`.
- **Browser Utilities:** Zero-dependency HTML/JavaScript pages (`index.html`, `web/csv_converter.html`, and `web/text_converter.html`) for client-side conversion, copying, and `.md` download without a server.

---

## Usage

### Python Scripts

Run from the repository root or from `python/` in PowerShell:

```powershell
python .\python\csv_to_markdown.py .\samples\orders.csv --md-out .\results\orders.md
python .\python\text_to_markdown.py --input-file .\samples\scheduled.txt --chunk-size 80 --md-out .\results\scheduled.md
```

Common options:
- `--limits`: Explicit per-column wrap limits (for example, `--limits 10 12 45`).
- `--max-col-width`: Automatic wrap limit cap when `--limits` is omitted (default: `40`).
- `--chunk-size`: Characters per chunk in `text_to_markdown.py` (default: `80`).
- `--csv-out` / `--md-out`: Output file paths for generated CSV and Markdown files.

### Browser Utilities

Open the live GitHub Pages site (`index.html`), or launch `web/csv_converter.html` or `web/text_converter.html` locally in any browser to load or paste input data and copy or download the generated Markdown.

---

## Author

Developed by Ananyaja Debadipta as part of an ongoing independent technical documentation and workflow automation project, with **Gemini** serving as an AI helping companion along the way.