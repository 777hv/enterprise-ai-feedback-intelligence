from pathlib import Path

import pytest

from feedback_intelligence.csv_import import parse_feedback_csv

SAMPLE_CSV = Path(__file__).resolve().parents[1] / "data/synthetic/feedback_sample.csv"


def test_sample_csv_reports_accepted_and_rejected_rows() -> None:
    with SAMPLE_CSV.open(encoding="utf-8", newline="") as csv_file:
        result = parse_feedback_csv(csv_file)

    assert [number for number, _ in result.accepted] == [2, 3]
    assert result.accepted[0][1].comment == "La entrega tardó, pero el producto llegó bien."
    assert result.accepted[1][1].rating is None
    assert result.rejected == [(4, "rating must be an integer from 1 to 5.")]


def test_csv_rejects_an_invalid_header() -> None:
    with pytest.raises(ValueError, match="Invalid CSV header"):
        parse_feedback_csv(["external_id,comment\n"])
