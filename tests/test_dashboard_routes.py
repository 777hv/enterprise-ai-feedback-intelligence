import os
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from feedback_intelligence import dashboard_routes
from feedback_intelligence.auth import TOKEN_AUDIENCE, TOKEN_ISSUER
from feedback_intelligence.csv_import import parse_feedback_csv
from feedback_intelligence.database import get_engine
from feedback_intelligence.import_service import save_feedback_import
from feedback_intelligence.main import app

SAMPLE_CSV = Path(__file__).resolve().parents[1] / "data/synthetic/feedback_sample.csv"

PARAMS = {
    "first_start": "2026-09-10",
    "first_end": "2026-10-10",
    "second_start": "2000-01-01",
    "second_end": "2000-01-01",
    "model_version": "test-v1",
}


@pytest.mark.skipif(
    os.getenv("RUN_POSTGRES_TESTS") != "1",
    reason="Requires local PostgreSQL with migrations applied",
)
@pytest.mark.parametrize("role", ["analyst", "operations_lead"])
def test_dashboard_limits_access_and_compares_periods(
    monkeypatch: pytest.MonkeyPatch,
    role: str,
) -> None:
    secret = "synthetic-test-key-for-dashboard-only"
    monkeypatch.setenv("AUTH_JWT_SECRET", secret)

    with SAMPLE_CSV.open(encoding="utf-8", newline="") as csv_file:
        parsed = parse_feedback_csv(csv_file)

    with get_engine().connect() as connection:
        test_engine = SimpleNamespace(connect=lambda: nullcontext(connection))
        monkeypatch.setattr(dashboard_routes, "get_engine", lambda: test_engine)

        own_org, other_org = connection.execute(
            text("""
                INSERT INTO organizations (name)
                VALUES ('Dashboard test A'), ('Dashboard test B')
                RETURNING id
            """)
        ).scalars().all()
        user_id = connection.execute(
            text("""
                INSERT INTO users (email)
                VALUES ('dashboard-test@example.test')
                RETURNING id
            """)
        ).scalar_one()
        connection.execute(
            text("""
                INSERT INTO memberships (organization_id, user_id, role)
                VALUES (:organization_id, :user_id, :role)
            """),
            {"organization_id": own_org, "user_id": user_id, "role": role},
        )
        save_feedback_import(connection, own_org, "test-dashboard", parsed)

        token = jwt.encode(
            {
                "sub": str(user_id),
                "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
                "iss": TOKEN_ISSUER,
                "aud": TOKEN_AUDIENCE,
            },
            secret,
            algorithm="HS256",
        )
        headers = {"Authorization": f"Bearer {token}"}
        own_url = f"/organizations/{own_org}/dashboard"
        other_url = f"/organizations/{other_org}/dashboard"

        with TestClient(app) as client:
            assert client.get(own_url, params=PARAMS).status_code == 401
            assert client.get(other_url, params=PARAMS, headers=headers).status_code == 403

            invalid_params = {**PARAMS, "first_end": "2026-09-09"}
            invalid = client.get(own_url, params=invalid_params, headers=headers)
            assert invalid.status_code == 422

            response = client.get(own_url, params=PARAMS, headers=headers)
            assert response.status_code == 200
            result = response.json()
            assert result["first"]["total"] == 2
            assert result["first"]["average_rating"] == 2
            assert result["first"]["topic_counts"]["unclassified"] == 2
            assert result["second"]["total"] == 0
            assert result["second"]["average_rating"] is None
            assert result["change_percentage_points"] is None
