# Markdown Conversion Utilities

[![Python 3.7+](https://img.shields.io/badge/python-3.7%2B-blue.svg)](https://www.python.org/)
[![Frontend](https://img.shields.io/badge/web-HTML5%20%7C%20CSS3%20%7C%20JS-orange.svg)](#browser-utilities)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **Live Web App:** [https://ananyaja.github.io/markdown-conversion-utilities/](https://ananyaja.github.io/markdown-conversion-utilities/)

Converts delimited CSV files and structured plain-text blocks into clean, properly aligned GitHub Markdown tables and lists.  
Available both as focused Python CLI scripts (`python/`) for batch pipeline processing and zero-dependency browser utilities (`index.html` and `web/`).  
Eliminates manual pipe-table alignment and repetitive documentation formatting.

---

## Repository Structure

```text
markdown-conversion-utilities/
├── index.html
├── LICENSE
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
## Key Features
* **Separate Focused Scripts:** Dedicated tools for delimited files (csv_to_markdown.py) and multi-line text blocks (text_to_markdown.py) rather than one mixed script.

* **Table Alignment & Escaping:** Pads uneven rows, escapes | characters inside cells, and warns on leftover lines in chunk mode.

* **Browser Utilities:** Standalone HTML/JavaScript pages in web/ for client-side conversion, copying, and .md download without a server.

## Usage
### Python Scripts
```PowerShell
py -3.15 .\python\csv_to_markdown.py .\python\orders.csv
py -3.15 .\python\text_to_markdown.py .\python\scheduled.txt -c 3
```
### Browser Utilities
Open the live GitHub Pages site (index.html), or launch web/csv_converter.html / web/text_converter.html locally in any browser to paste or load input data and copy or download the generated Markdown.

## Author
Developed by Ananyaja Debadipta as part of an ongoing independent technical documentation and workflow automation project.
