import os

import pytest
from sqlalchemy import create_engine, text

from feedback_intelligence.access import can_import_feedback
from feedback_intelligence.database import get_database_url


@pytest.mark.skipif(
    os.getenv("RUN_POSTGRES_TESTS") != "1",
    reason="Requires local PostgreSQL with migrations applied",
)
def test_only_analyst_in_target_organization_can_import() -> None:
    engine = create_engine(get_database_url())
    try:
        with engine.connect() as connection:
            first_org, second_org = connection.execute(
                text("""
                    INSERT INTO organizations (name)
                    VALUES ('Test organization A'), ('Test organization B')
                    RETURNING id
                """)
            ).scalars().all()
            analyst, operations_lead = connection.execute(
                text("""
                    INSERT INTO users (email)
                    VALUES ('analyst@example.test'), ('operations@example.test')
                    RETURNING id
                """)
            ).scalars().all()
            connection.execute(
                text("""
                    INSERT INTO memberships (organization_id, user_id, role)
                    VALUES (:org, :analyst, 'analyst'),
                           (:org, :operations_lead, 'operations_lead')
                """),
                {"org": first_org, "analyst": analyst, "operations_lead": operations_lead},
            )

            assert can_import_feedback(connection, analyst, first_org)
            assert not can_import_feedback(connection, operations_lead, first_org)
            assert not can_import_feedback(connection, analyst, second_org)
    finally:
        engine.dispose()
