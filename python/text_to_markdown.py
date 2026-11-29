import argparse
import csv
from pathlib import Path
import re
import textwrap


def clean_text(value: object) -> str:
  return re.sub(r"\s+", " ", str(value or "").strip())


def split_chunks(text: str, chunk_size: int) -> list[str]:
  cleaned = clean_text(text)
  if not cleaned:
    return []
  return textwrap.wrap(
      cleaned,
      width=max(1, int(chunk_size)),
      break_long_words=True,
      break_on_hyphens=False,
  )


def wrap_br(text: str, limit: int) -> str:
  cleaned = clean_text(text)
  if not cleaned:
    return ""
  escaped = cleaned.replace("|", "\\|")
  if len(cleaned) <= limit:
    return escaped
  lines = textwrap.wrap(
      cleaned,
      width=max(1, int(limit)),
      break_long_words=True,
      break_on_hyphens=False,
  )
  return "<br>".join(part.replace("|", "\\|") for part in lines)


def rows_to_markdown(rows: list[list[str]], limits: list[int] | None = None) -> str:
  if not rows:
    return ""
  num_cols = max(len(r) for r in rows)
  padded = [
      [clean_text(c) for c in r] + [""] * (num_cols - len(r)) for r in rows
  ]
  max_lens = [
      max((len(padded[r][c]) for r in range(len(padded))), default=0)
      for c in range(num_cols)
  ]
  active_limits = limits if limits and len(limits) == num_cols else max_lens

  for idx, header in enumerate(padded[0]):
    label = header or f"Column_{idx + 1}"
    print(f"{label}: max {max_lens[idx]} chars | wrap limit {active_limits[idx]}")

  headers = [wrap_br(h, active_limits[i]) for i, h in enumerate(padded[0])]
  sep = [":---" for _ in range(num_cols)]
  body = [
      "| "
      + " | ".join(wrap_br(cell, active_limits[i]) for i, cell in enumerate(row))
      + " |"
      for row in padded[1:]
  ]
  return "\n".join(
      ["| " + " | ".join(headers) + " |", "| " + " | ".join(sep) + " |"] + body
  )


def convert_text_to_csv_and_md(
    raw_text: str,
    chunk_size: int = 80,
    csv_out: str | Path = "chunks.csv",
    md_out: str | Path = "chunks_table.md",
    limits: list[int] | None = None,
) -> str:
  chunks = split_chunks(raw_text, chunk_size)
  print(f"Total chunks created: {len(chunks)}")

  rows = [["chunk_id", "char_count", "text"]]
  for idx, chunk in enumerate(chunks, start=1):
    rows.append([str(idx), str(len(chunk)), chunk])

  with open(csv_out, mode="w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f)
    writer.writerows(rows)

  md_table = rows_to_markdown(rows, limits=limits)
  with open(md_out, mode="w", encoding="utf-8") as f:
    f.write(md_table + ("\n" if md_table else ""))

  return md_table


def main() -> None:
  parser = argparse.ArgumentParser(
      description="Convert text chunks to CSV and Markdown with <br> wrapping."
  )
  parser.add_argument(
      "--text",
      type=str,
      default="",
      help="Input text string to split into chunks.",
  )
  parser.add_argument(
      "--input-file",
      type=str,
      default="",
      help="Optional path to a .txt file.",
  )
  parser.add_argument(
      "--chunk-size", type=int, default=80, help="Characters per chunk."
  )
  parser.add_argument(
      "--csv-out", type=str, default="chunks.csv", help="Output CSV path."
  )
  parser.add_argument(
      "--md-out",
      type=str,
      default="chunks_table.md",
      help="Output Markdown path.",
  )
  parser.add_argument(
      "--limits",
      type=int,
      nargs="*",
      default=None,
      help="Optional per-column wrap limits, e.g. --limits 10 12 40",
  )
  args = parser.parse_args()

  source_text = args.text
  if args.input_file:
    source_text = Path(args.input_file).read_text(encoding="utf-8-sig")

  if not clean_text(source_text):
    source_text = (
        "Sample text for chunking into CSV rows and rendering into a wrapped"
        " Markdown table."
    )

  md = convert_text_to_csv_and_md(
      raw_text=source_text,
      chunk_size=args.chunk_size,
      csv_out=args.csv_out,
      md_out=args.md_out,
      limits=args.limits,
  )
  print("\n" + md)


if __name__ == "__main__":
  main()