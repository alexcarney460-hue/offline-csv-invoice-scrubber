#!/usr/bin/env python3
"""Zero-dependency offline CSV invoice scrubber & exact integer-cent reconciler.

Catches hidden duplicate invoice rows, strips UTF-8 BOMs, parses RFC-4180 quoted
currency cells into exact signed integer cents (zero float drift), normalizes dates
to ISO-8601 (YYYY-MM-DD), and lowercases email addresses — 100% locally.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

DATE_MDY = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{4})$")
DATE_YMD_SLASH = re.compile(r"^(\d{4})/(\d{1,2})/(\d{1,2})$")
CURRENCY_RE = re.compile(r"^([+-]?)\$?([0-9,]+)(?:\.(\d{1,2}))?$")


def parse_cents(raw: str) -> int:
    s = raw.strip()
    if not s:
        return 0
    neg = False
    if s.startswith("(") and s.endswith(")"):
        neg = True
        s = s[1:-1].strip()
    s = s.replace(" ", "")
    m = CURRENCY_RE.match(s)
    if not m:
        raise ValueError(f"Invalid currency value: {raw!r}")
    sign_str, whole, frac = m.groups()
    if sign_str == "-":
        neg = not neg
    dollars = int(whole.replace(",", ""))
    cents = int((frac or "0").ljust(2, "0"))
    total = dollars * 100 + cents
    return -total if neg else total


def format_usd(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    a = abs(cents)
    return f"{sign}${a // 100:,.0f}.{a % 100:02d}"


def normalize_date(raw: str) -> str:
    s = raw.strip()
    m = DATE_MDY.match(s)
    if m:
        mm, dd, yyyy = m.groups()
        return f"{yyyy}-{int(mm):02d}-{int(dd):02d}"
    m2 = DATE_YMD_SLASH.match(s)
    if m2:
        yyyy, mm, dd = m2.groups()
        return f"{yyyy}-{int(mm):02d}-{int(dd):02d}"
    return s


def scrub_csv(
    src: Path,
    *,
    dedupe_col: str = "invoice_id",
    amount_col: str = "amount_usd",
    date_col: str = "issue_date",
    email_col: str = "client_email",
    out_path: Path | None = None,
) -> dict:
    raw_text = src.read_text(encoding="utf-8-sig")
    rows = list(csv.DictReader(raw_text.splitlines()))
    if not rows:
        return {"rows_in": 0, "rows_out": 0, "duplicates_removed": 0, "raw_total_cents": 0, "clean_total_cents": 0, "overbill_caught_cents": 0}

    fieldnames = [f.strip() for f in (rows[0].keys())]
    seen: set[str] = set()
    clean_rows: list[dict[str, str]] = []
    dupes: list[dict[str, str]] = []
    raw_total = 0
    clean_total = 0

    for row in rows:
        norm = {k.strip(): (v or "").strip() for k, v in row.items() if k is not None}
        if email_col in norm:
            norm[email_col] = norm[email_col].lower()
        if date_col in norm:
            norm[date_col] = normalize_date(norm[date_col])
        cents = parse_cents(norm[amount_col]) if amount_col in norm else 0
        raw_total += cents
        key = norm.get(dedupe_col, "")
        if key and key in seen:
            dupes.append(norm)
            continue
        if key:
            seen.add(key)
        clean_total += cents
        clean_rows.append(norm)

    if out_path is not None:
        with out_path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fieldnames)
            w.writeheader()
            w.writerows(clean_rows)

    overbill = raw_total - clean_total
    return {
        "rows_in": len(rows),
        "rows_out": len(clean_rows),
        "duplicates_removed": len(dupes),
        "duplicate_keys": [d.get(dedupe_col, "") for d in dupes],
        "raw_total_cents": raw_total,
        "clean_total_cents": clean_total,
        "overbill_caught_cents": overbill,
        "raw_total_usd": format_usd(raw_total),
        "clean_total_usd": format_usd(clean_total),
        "overbill_caught_usd": format_usd(overbill),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Offline CSV invoice duplicate catcher (exact integer cents).")
    ap.add_argument("input_csv", type=Path)
    ap.add_argument("-o", "--out", type=Path, default=None)
    ap.add_argument("--dedupe-col", default="invoice_id")
    ap.add_argument("--amount-col", default="amount_usd")
    ap.add_argument("--date-col", default="issue_date")
    ap.add_argument("--email-col", default="client_email")
    args = ap.parse_args()
    summary = scrub_csv(
        args.input_csv,
        dedupe_col=args.dedupe_col,
        amount_col=args.amount_col,
        date_col=args.date_col,
        email_col=args.email_col,
        out_path=args.out,
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
