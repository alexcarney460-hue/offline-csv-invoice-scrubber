# Offline CSV Invoice Scrubber (Zero Cloud Uploads · Exact Integer Cents)

A zero-dependency pure-Python 3 utility to catch hidden duplicate invoice rows in CSV exports **without ever uploading client spreadsheets to a third-party server**.

> **Try it in your browser right now (0 bytes uploaded):** [Live Offline Browser CSV Anomaly Scrubber](https://ledger-and-loom.vercel.app/software/soft-005-csv-excel-cleaner-studio/#csv-live-demo)

## Why Integer Cents?

Accounting CSV exports routinely break naive scripts:
- Hidden UTF-8 BOMs (`\ufeff`) break column headers on the first field.
- RFC-4180 quoted currency cells like `"$1,842.50"` split incorrectly on naive `.split(",")`.
- IEEE-754 floating-point math (`parseFloat` / `float()`) introduces penny drift on reconciliation sums.
- Duplicate exports silently inflate client totals before you hit send.

## Quickstart (Pure Python 3 Stdlib — Zero `pip install`)

```bash
python3 scrub_invoices.py sample_invoices.csv -o clean_invoices.csv
```

Output on `sample_invoices.csv`:

```json
{
  "rows_in": 4,
  "rows_out": 3,
  "duplicates_removed": 1,
  "duplicate_keys": ["INV-1042"],
  "raw_total_cents": 642750,
  "clean_total_cents": 458500,
  "overbill_caught_cents": 184250,
  "raw_total_usd": "$6,427.50",
  "clean_total_usd": "$4,585.00",
  "overbill_caught_usd": "$1,842.50"
}
```

Run tests:

```bash
python3 test_scrubber.py
```

## Need 50,000+ Rows, Multi-Column Dedupe & Local SQLite SQL Queries?

Check out **[DataScrub Pro — Offline CSV Cleaner & Local SQLite Studio ($34 one-time, zero subscriptions)](https://ledger-and-loom.vercel.app/software/soft-005-csv-excel-cleaner-studio/)** from Ledger & Loom (runs 100% locally on macOS, Windows, and Linux; Stripe or Base USDC x402 checkout).

## License

MIT
