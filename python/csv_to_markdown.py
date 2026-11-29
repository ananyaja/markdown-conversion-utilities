from __future__ import annotations

import argparse
import csv
from pathlib import Path
import re
import textwrap


def clean_cell(value: object) -> str:
  return re.sub(r"\s+", " ", str(value or "").strip())


def wrap_br(text: str, limit: int) -> str:
  cleaned = clean_cell(text)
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


def compute_auto_limits(
    max_lens: list[int], default_max_width: int = 40
) -> list[int]:
  cap = max(1, int(default_max_width))
  return [min(length, cap) for length in max_lens]


def allocate_column_widths(
    max_lens: list[int],
    total_len: int,
) -> list[int]:
  n = len(max_lens)
  if n == 0:
    return []

  remaining = max(n, int(total_len) - n - 1)
  widths = [0] * n
  unfixed = list(range(n))

  while unfixed:
    share = remaining / len(unfixed)
    newly_fixed = [c for c in unfixed if max_lens[c] < share]

    if not newly_fixed:
      base = remaining // len(unfixed)
      extra = remaining % len(unfixed)
      for idx, c in enumerate(unfixed):
        widths[c] = base + (1 if idx < extra else 0)
      break

    for c in newly_fixed:
      widths[c] = max_lens[c]
      remaining -= max_lens[c]
      unfixed.remove(c)

  return [max(1, w) for w in widths]


def resolve_limits(
    max_lens: list[int],
    limits: list[int] | None = None,
    total_len: int | None = None,
    default_max_width: int = 40,
) -> list[int]:
  num_cols = len(max_lens)
  if limits and len(limits) == num_cols:
    return [max(1, int(x)) for x in limits]
  if total_len is not None:
    return allocate_column_widths(max_lens, total_len=total_len)
  return compute_auto_limits(max_lens, default_max_width=default_max_width)


def csv_file_to_markdown(
    csv_path: str | Path,
    md_out: str | Path = "output_table.md",
    limits: list[int] | None = None,
    total_len: int | None = None,
    default_max_width: int = 40,
) -> str:
  with open(csv_path, mode="r", encoding="utf-8-sig", newline="") as f:
    rows = [r for r in csv.reader(f) if any(cell.strip() for cell in r)]

  if not rows:
    return ""

  num_cols = max(len(r) for r in rows)
  padded = [
      [clean_cell(c) for c in r] + [""] * (num_cols - len(r)) for r in rows
  ]
  max_lens = [
      max((len(padded[r][c]) for r in range(len(padded))), default=0)
      for c in range(num_cols)
  ]

  active_limits = resolve_limits(
      max_lens=max_lens,
      limits=limits,
      total_len=total_len,
      default_max_width=default_max_width,
  )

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
  md_table = "\n".join(
      ["| " + " | ".join(headers) + " |", "| " + " | ".join(sep) + " |"] + body
  )

  with open(md_out, mode="w", encoding="utf-8") as f:
    f.write(md_table + "\n")

  return md_table


def main() -> None:
  parser = argparse.ArgumentParser(
      description="Convert a CSV file into a Markdown table with <br> wrapping."
  )
  parser.add_argument("csv_path", type=str, help="Input CSV file path.")
  parser.add_argument(
      "--md-out",
      type=str,
      default="output_table.md",
      help="Output Markdown file path.",
  )
  parser.add_argument(
      "--limits",
      type=int,
      nargs="*",
      default=None,
      help="Optional per-column wrap limits, e.g. --limits 20 40",
  )
  parser.add_argument(
      "--total-len",
      type=int,
      default=None,
      help=(
          "Target total row width to distribute iteratively across columns"
          " when --limits is omitted."
      ),
  )
  parser.add_argument(
      "--max-col-width",
      type=int,
      default=40,
      help=(
          "Fallback max width per column when neither --limits nor --total-len"
          " is set."
      ),
  )
  args = parser.parse_args()

  md = csv_file_to_markdown(
      args.csv_path,
      md_out=args.md_out,
      limits=args.limits,
      total_len=args.total_len,
      default_max_width=args.max_col_width,
  )
  print("\n" + md)


if __name__ == "__main__":
  main()