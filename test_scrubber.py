import tempfile
from pathlib import Path
from scrub_invoices import parse_cents, scrub_csv


def test_sample_catches_1842_50_overbill():
    sample = Path(__file__).parent / "sample_invoices.csv"
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "clean.csv"
        res = scrub_csv(sample, out_path=out)
        assert res["rows_in"] == 4
        assert res["rows_out"] == 3
        assert res["duplicates_removed"] == 1
        assert res["duplicate_keys"] == ["INV-1042"]
        assert res["raw_total_usd"] == "$6,427.50"
        assert res["clean_total_usd"] == "$4,585.00"
        assert res["overbill_caught_usd"] == "$1,842.50"
        text = out.read_text(encoding="utf-8")
        assert "billing@acme.io" in text
        assert "2026-12-01" in text


def test_negative_parentheses_currency():
    assert parse_cents("($1,234.56)") == -123456
    assert parse_cents("$0.99") == 99


if __name__ == "__main__":
    test_sample_catches_1842_50_overbill()
    test_negative_parentheses_currency()
    print("OFFLINE_CSV_SCRUBBER_TESTS_PASS")
