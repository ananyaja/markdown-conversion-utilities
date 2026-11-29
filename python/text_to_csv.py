from __future__ import annotations

import argparse
import csv
from pathlib import Path
import re


def clean_line(value: object) -> str:
  return re.sub(r"\s+", " ", str(value or "").strip())


def text_to_csv_rows(raw_text: str, chunk_size: int = 3) -> list[list[str]]:
  items = [clean_line(line) for line in raw_text.splitlines() if clean_line(line)]
  cols = max(1, int(chunk_size))

  headers = [str(i) for i in range(1, cols + 1)]
  rows: list[list[str]] = [headers]

  for start in range(0, len(items), cols):
    group = items[start : start + cols]
    group += [""] * (cols - len(group))
    rows.append(group)

  return rows


def write_csv(rows: list[list[str]], csv_path: str | Path) -> Path:
  out_path = Path(csv_path)
  out_path.parent.mkdir(parents=True, exist_ok=True)
  with open(out_path, mode="w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f)
    writer.writerows(rows)
  return out_path


def main() -> None:
  parser = argparse.ArgumentParser(
      description="Convert text lines into a numbered-column CSV file."
  )
  parser.add_argument(
      "--input-file",
      type=str,
      default="",
      help="Path to input .txt file.",
  )
  parser.add_argument(
      "--text",
      type=str,
      default="",
      help="Inline text string (used if --input-file is omitted).",
  )
  parser.add_argument(
      "-c",
      "--chunk-size",
      type=int,
      default=3,
      help="Number of items per row / numbered columns (default: 3).",
  )
  parser.add_argument(
      "--csv-out",
      type=str,
      default="chunks.csv",
      help="Output CSV file path (default: chunks.csv).",
  )

  args = parser.parse_args()

  if args.input_file:
    raw_text = Path(args.input_file).read_text(encoding="utf-8-sig")
  elif args.text:
    raw_text = args.text
  else:
    parser.error("Provide either --input-file or --text.")

  rows = text_to_csv_rows(raw_text, chunk_size=args.chunk_size)
  saved_path = write_csv(rows, args.csv_out)
  print(f"Saved {len(rows) - 1} data rows ({args.chunk_size} columns) to {saved_path}")


if __name__ == "__main__":
  main()