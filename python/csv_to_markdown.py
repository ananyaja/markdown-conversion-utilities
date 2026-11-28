from __future__ import annotations

import argparse
import csv
from pathlib import Path
import sys
from typing import List, Optional, Tuple


def detect_delimiter(sample_text: str, explicit_delim: Optional[str]) -> str:
    """Detect delimiter from sample text or return the explicitly requested delimiter."""
    if explicit_delim:
        return explicit_delim
    try:
        dialect = csv.Sniffer().sniff(sample_text, delimiters=",\t|;")
        return dialect.delimiter
    except csv.Error:
        return ","


def parse_rows(lines: List[str], delimiter: str) -> List[List[str]]:
    """Parse lines into rows based on the chosen delimiter."""
    if delimiter == "|":
        rows: List[List[str]] = []
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue
            inner = stripped.strip("|")
            # Skip existing Markdown table separator rows such as "| --- | --- |"
            if inner and all(ch in "-: | " for ch in inner) and "-" in inner:
                continue
            cells = [cell.strip() for cell in inner.split("|")]
            rows.append(cells)
        return rows

    reader = csv.reader(lines, delimiter=delimiter, skipinitialspace=True)
    return [
        [cell.strip() for cell in row]
        for row in reader
        if any(cell.strip() for cell in row)
    ]


def normalize_table_rows(rows: List[List[str]]) -> Tuple[List[str], List[List[str]]]:
    """Pad uneven rows and separate headers from body rows."""
    if not rows:
        raise ValueError("Input contains no non-empty rows.")

    max_cols = max(len(row) for row in rows)
    if max_cols == 0:
        raise ValueError("Input rows contain zero columns.")

    padded = [
        [row[i] if i < len(row) else "" for i in range(max_cols)]
        for row in rows
    ]
    headers = [h if h else "col_{0}".format(idx + 1) for idx, h in enumerate(padded[0])]
    data_rows = padded[1:] if len(padded) > 1 else []
    return headers, data_rows


def escape_md_cell(value: str) -> str:
    """Escape characters that break Markdown table cells."""
    return value.replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def build_markdown_table(headers: List[str], data_rows: List[List[str]]) -> str:
    """Build a cleanly padded GitHub-flavored Markdown table string."""
    col_count = len(headers)
    clean_headers = [escape_md_cell(h) for h in headers]
    clean_rows = [[escape_md_cell(cell) for cell in row] for row in data_rows]

    widths = [len(h) for h in clean_headers]
    for row in clean_rows:
        for idx, cell in enumerate(row):
            widths[idx] = max(widths[idx], len(cell))

    header_line = "| " + " | ".join(
        clean_headers[i].ljust(widths[i]) for i in range(col_count)
    ) + " |"
    sep_line = "| " + " | ".join(
        "-" * max(3, widths[i]) for i in range(col_count)
    ) + " |"
    body_lines = [
        "| " + " | ".join(row[i].ljust(widths[i]) for i in range(col_count)) + " |"
        for row in clean_rows
    ]

    return "\n".join([header_line, sep_line] + body_lines) + "\n"


def convert_csv_file(
    input_path: str,
    output_path: Optional[str] = None,
    delimiter: Optional[str] = None,
) -> Path:
    """Read a delimited file, convert it to a Markdown table, and write the .md file."""
    src = Path(input_path)
    if not src.exists():
        raise FileNotFoundError("Input file not found: {0}".format(src.resolve()))
    if not src.is_file():
        raise IsADirectoryError("Expected a file, got a directory: {0}".format(src.resolve()))

    raw_text = src.read_text(encoding="utf-8-sig")
    if not raw_text.strip():
        raise ValueError("Input file is empty: {0}".format(src))

    delim = detect_delimiter(raw_text[:2048], delimiter)
    rows = parse_rows(raw_text.splitlines(), delim)
    headers, data_rows = normalize_table_rows(rows)
    md_text = build_markdown_table(headers, data_rows)

    dst = Path(output_path) if output_path else src.with_suffix(".md")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(md_text, encoding="utf-8")
    return dst


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Convert CSV or delimited table files into a Markdown table."
    )
    parser.add_argument("input_file", help="Path to input .csv, .tsv, or delimited text file")
    parser.add_argument("-o", "--output", help="Path to output .md file")
    parser.add_argument(
        "-d",
        "--delimiter",
        help="Explicit delimiter (for example: ',', ';', '\\t', '|')",
    )
    args = parser.parse_args(argv)

    try:
        out_file = convert_csv_file(
            input_path=args.input_file,
            output_path=args.output,
            delimiter=args.delimiter,
        )
        print("Wrote Markdown table to: {0}".format(out_file))
        return 0
    except Exception as exc:
        print("Error [{0}]: {1}".format(type(exc).__name__, exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())