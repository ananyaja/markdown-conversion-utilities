from __future__ import annotations

import argparse
from pathlib import Path
import sys


def extract_non_empty_lines(raw_text: str) -> list[str]:
    """Return stripped content lines while ignoring blank lines and existing Markdown table syntax."""
    lines: list[str] = []
    for raw_line in raw_text.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            continue
        if stripped.startswith("|"):
            inner = stripped.strip("|").strip()
            if not inner or (all(ch in "-: | " for ch in inner) and "-" in inner):
                continue
        lines.append(stripped)
    return lines


def escape_md_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def build_chunk_table(
    lines: list[str],
    chunk_size: int = 3,
    headers: list[str] | None = None,
    strict: bool = False,
) -> tuple[str, int]:
    """Group lines into fixed-size rows and build an aligned Markdown table."""
    if chunk_size < 1:
        raise ValueError("chunk_size must be at least 1.")
    if not lines:
        raise ValueError("No non-empty text lines found to convert.")
    if len(lines) < chunk_size:
        raise ValueError(
            f"Not enough lines ({len(lines)}) for chunk_size={chunk_size}."
        )

    complete_count = (len(lines) // chunk_size) * chunk_size
    leftover_lines = lines[complete_count:]

    if leftover_lines:
        msg = (
            f"Warning: {len(leftover_lines)} trailing line(s) do not form a complete "
            f"chunk of {chunk_size} and were left out: {leftover_lines}"
        )
        if strict:
            raise ValueError(msg)
        print(msg, file=sys.stderr)

    rows: list[list[str]] = []
    for start in range(0, complete_count, chunk_size):
        row = [escape_md_cell(lines[start + offset]) for offset in range(chunk_size)]
        rows.append(row)

    if headers:
        if len(headers) != chunk_size:
            raise ValueError(
                f"Expected {chunk_size} header(s), got {len(headers)}."
            )
        col_headers = [escape_md_cell(h.strip()) or f"Column {i + 1}" for i, h in enumerate(headers)]
    elif chunk_size == 3:
        col_headers = ["Time Block", "Focus Area", "Core Activity & Deliverables"]
    else:
        col_headers = [f"Column {i + 1}" for i in range(chunk_size)]

    widths = [len(h) for h in col_headers]
    for row in rows:
        for idx, cell in enumerate(row):
            widths[idx] = max(widths[idx], len(cell))

    header_line = "| " + " | ".join(col_headers[i].ljust(widths[i]) for i in range(chunk_size)) + " |"
    sep_line = "| " + " | ".join("-" * max(3, widths[i]) for i in range(chunk_size)) + " |"
    body_lines = [
        "| " + " | ".join(row[i].ljust(widths[i]) for i, _ in enumerate(row)) + " |"
        for row in rows
    ]

    markdown = "\n".join([header_line, sep_line, *body_lines]) + "\n"
    return markdown, len(rows)


def convert_text_file(
    input_path: str,
    output_path: str | None = None,
    chunk_size: int = 3,
    headers: list[str] | None = None,
    strict: bool = False,
) -> Path:
    src = Path(input_path)
    if not src.exists():
        raise FileNotFoundError(f"Input file not found: {src.resolve()}")
    if not src.is_file():
        raise IsADirectoryError(f"Expected a file, got a directory: {src.resolve()}")

    raw_text = src.read_text(encoding="utf-8-sig")
    if not raw_text.strip():
        raise ValueError(f"Input file is empty: {src}")

    lines = extract_non_empty_lines(raw_text)
    md_text, row_count = build_chunk_table(
        lines=lines,
        chunk_size=chunk_size,
        headers=headers,
        strict=strict,
    )

    dst = Path(output_path) if output_path else src.with_suffix(".md")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(md_text, encoding="utf-8")
    print(f"Wrote {row_count} row(s) to {dst}")
    return dst


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Convert structured multi-line text chunks into a Markdown table."
    )
    parser.add_argument("input_file", help="Path to input text file")
    parser.add_argument("-o", "--output", help="Path to output .md file")
    parser.add_argument(
        "-c",
        "--chunk-size",
        type=int,
        default=3,
        help="Number of lines per table row (default: 3)",
    )
    parser.add_argument(
        "--headers",
        nargs="+",
        help="Custom column headers matching --chunk-size",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat leftover trailing lines as an error instead of a warning",
    )
    args = parser.parse_args(argv)

    try:
        convert_text_file(
            input_path=args.input_file,
            output_path=args.output,
            chunk_size=args.chunk_size,
            headers=args.headers,
            strict=args.strict,
        )
        return 0
    except Exception as exc:
        print(f"Error [{type(exc).__name__}]: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())