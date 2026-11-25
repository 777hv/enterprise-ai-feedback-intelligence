import os
from pathlib import Path

import pytest
from sqlalchemy import create_engine, text

from feedback_intelligence.csv_import import parse_feedback_csv
from feedback_intelligence.database import get_database_url
from feedback_intelligence.import_service import save_feedback_import

SAMPLE_CSV = Path(__file__).resolve().parents[1] / "data/synthetic/feedback_sample.csv"


@pytest.mark.skipif(
    os.getenv("RUN_POSTGRES_TESTS") != "1",
    reason="Requires local PostgreSQL with migrations applied",
)
def test_reimport_counts_duplicates_without_adding_feedback() -> None:
    with SAMPLE_CSV.open(encoding="utf-8", newline="") as csv_file:
        parsed = parse_feedback_csv(csv_file)

    engine = create_engine(get_database_url())
    try:
        with engine.connect() as connection:
            organization_id = connection.execute(
                text("INSERT INTO organizations (name) VALUES ('Test organization') RETURNING id")
            ).scalar_one()

            for expected in [(2, 1, 0), (0, 1, 2)]:
                summary = save_feedback_import(connection, organization_id, "test-csv", parsed)
                assert (
                    summary.accepted_count,
                    len(summary.rejected),
                    summary.duplicate_count,
                ) == expected

                stored = connection.execute(
                    text("""
                        SELECT accepted_count, rejected_count, duplicate_count
                        FROM import_batches WHERE id = :batch_id
                    """),
                    {"batch_id": summary.batch_id},
                ).one()
                assert tuple(stored) == expected

            feedback_count = connection.execute(
                text("SELECT count(*) FROM feedback WHERE organization_id = :organization_id"),
                {"organization_id": organization_id},
            ).scalar_one()
            assert feedback_count == 2
    finally:
        engine.dispose()
