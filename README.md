# Markdown Conversion Utilities

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Frontend](https://img.shields.io/badge/web-HTML5%20%7C%20CSS3%20%7C%20JS-orange.svg)](#2-web-utilities)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A lightweight, dual-environment utility suite that reduces documentation friction by converting raw text chunks and CSV data into formatted Markdown tables.

Built for both script/pipeline processing (Python) and browser execution (HTML/JavaScript).

---

## Repository Structure

```text
markdown-conversion-utilities/
├── LICENSE                    # Repository license
├── README.md                  # Project documentation
├── python/
│   ├── csv_to_markdown.py     # Python backend CSV-to-Markdown converter
│   └── text_to_markdown.py    # Python text chunk (Time/Focus/Activity) parser
└── web/
    ├── csv_converter.html     # Interactive browser-based CSV converter with dark mode
    └── text_converter.html    # Interactive browser-based text chunk converter with dark mode
