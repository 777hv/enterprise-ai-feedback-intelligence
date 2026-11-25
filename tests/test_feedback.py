import pytest
from pydantic import ValidationError

from feedback_intelligence.feedback import FeedbackRow


def test_feedback_row_accepts_missing_rating() -> None:
    row = FeedbackRow(
        external_id="FB-002",
        submitted_on="2026-10-10",
        channel="email",
        comment="Todavía estoy esperando respuesta.",
    )

    assert row.rating is None


def test_feedback_row_rejects_rating_above_five() -> None:
    with pytest.raises(ValidationError) as error:
        FeedbackRow(
            external_id="FB-003",
            submitted_on="2026-10-11",
            channel="phone",
            rating=6,
            comment="La llamada se cortó.",
        )

    assert error.value.errors()[0]["loc"] == ("rating",)
