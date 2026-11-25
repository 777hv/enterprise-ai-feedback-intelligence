import os
from pathlib import Path

import pytest
from sqlalchemy import text

from feedback_intelligence.classification_service import (
    ClassificationPrediction,
    save_classification,
)
from feedback_intelligence.csv_import import parse_feedback_csv
from feedback_intelligence.database import get_engine
from feedback_intelligence.import_service import save_feedback_import

SAMPLE_CSV = Path(__file__).resolve().parents[1] / "data/synthetic/feedback_sample.csv"


@pytest.mark.skipif(
    os.getenv("RUN_POSTGRES_TESTS") != "1",
    reason="Requires local PostgreSQL with migrations applied",
)
def test_save_classification_respects_scope_and_prevents_duplicates() -> None:
    with SAMPLE_CSV.open(encoding="utf-8", newline="") as csv_file:
        parsed = parse_feedback_csv(csv_file)

    create_organization = text(
        "INSERT INTO organizations (name) VALUES (:name) RETURNING id"
    )
    with get_engine().connect() as connection:
        owner_id = connection.execute(
            create_organization, {"name": "Classification test owner"}
        ).scalar_one()
        other_id = connection.execute(
            create_organization, {"name": "Classification test outsider"}
        ).scalar_one()

        batch = save_feedback_import(connection, owner_id, "test-classification", parsed)
        feedback_id = connection.execute(
            text("SELECT min(id) FROM feedback WHERE import_batch_id = :batch_id"),
            {"batch_id": batch.batch_id},
        ).scalar_one()
        assert feedback_id is not None

        topic = ClassificationPrediction.from_model_score(
            "topic", "delivery", 0.60, "test-v1"
        )
        sentiment = ClassificationPrediction.from_model_score(
            "sentiment", "negative", 0.59, "test-v1"
        )

        assert not save_classification(connection, other_id, feedback_id, topic)
        assert save_classification(connection, owner_id, feedback_id, topic)
        assert not save_classification(connection, owner_id, feedback_id, topic)
        assert save_classification(connection, owner_id, feedback_id, sentiment)

        stored = connection.execute(
            text("""
                SELECT classification_type, predicted_label, review_status
                FROM feedback_classifications
                WHERE feedback_id = :feedback_id
                ORDER BY classification_type
            """),
            {"feedback_id": feedback_id},
        ).all()
        assert [tuple(row) for row in stored] == [
            ("sentiment", "negative", "pending_review"),
            ("topic", "delivery", "accepted"),
        ]
