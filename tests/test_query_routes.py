import os
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from feedback_intelligence import query_routes
from feedback_intelligence.auth import TOKEN_AUDIENCE, TOKEN_ISSUER
from feedback_intelligence.csv_import import parse_feedback_csv
from feedback_intelligence.database import get_engine
from feedback_intelligence.import_service import save_feedback_import
from feedback_intelligence.main import app

SAMPLE_CSV = Path(__file__).resolve().parents[1] / "data/synthetic/feedback_sample.csv"


@pytest.mark.skipif(
    os.getenv("RUN_POSTGRES_TESTS") != "1",
    reason="Requires local PostgreSQL with migrations applied",
)
def test_query_cites_only_authorized_sources(monkeypatch: pytest.MonkeyPatch) -> None:
    secret = "synthetic-test-key-for-query-only-0"
    monkeypatch.setenv("AUTH_JWT_SECRET", secret)

    with SAMPLE_CSV.open(encoding="utf-8", newline="") as csv_file:
        parsed = parse_feedback_csv(csv_file)

    with get_engine().connect() as connection:
        test_engine = SimpleNamespace(connect=lambda: nullcontext(connection))
        monkeypatch.setattr(query_routes, "get_engine", lambda: test_engine)

        own_org, other_org = connection.execute(
            text("""
                INSERT INTO organizations (name)
                VALUES ('Query test A'), ('Query test B')
                RETURNING id
            """)
        ).scalars().all()
        user_id = connection.execute(
            text("INSERT INTO users (email) VALUES ('query-test@example.test') RETURNING id")
        ).scalar_one()
        connection.execute(
            text("""
                INSERT INTO memberships (organization_id, user_id, role)
                VALUES (:organization_id, :user_id, 'analyst')
            """),
            {"organization_id": own_org, "user_id": user_id},
        )
        # Same comments in both organizations: a leak would show up as a foreign feedback_id.
        save_feedback_import(connection, own_org, "test-query", parsed)
        save_feedback_import(connection, other_org, "test-query", parsed)
        other_feedback_id = connection.execute(
            text("SELECT MIN(id) FROM feedback WHERE organization_id = :org"),
            {"org": other_org},
        ).scalar_one()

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
        own_url = f"/organizations/{own_org}/query"
        question = {"question": "¿Qué dicen del soporte?"}

        with TestClient(app) as client:
            assert client.get(own_url, params=question).status_code == 401
            other_url = f"/organizations/{other_org}/query"
            assert client.get(other_url, params=question, headers=headers).status_code == 403

            response = client.get(own_url, params=question, headers=headers)
            assert response.status_code == 200
            result = response.json()
            assert result["insufficient_evidence"] is False
            assert [c["external_id"] for c in result["citations"]] == ["FB-002"]

            # Every citation opens a source in the same organization with the exact quoted text.
            for citation in result["citations"]:
                source = client.get(citation["source_url"], headers=headers)
                assert source.status_code == 200
                assert source.json()["comment"] == citation["quote"]

            foreign = client.get(
                f"/organizations/{own_org}/feedback/{other_feedback_id}", headers=headers
            )
            assert foreign.status_code == 404

            for unanswerable in ("¿Qué opinan de la factura?", "de la que"):
                empty = client.get(own_url, params={"question": unanswerable}, headers=headers)
                assert empty.status_code == 200
                assert empty.json() == {
                    "question": unanswerable,
                    "insufficient_evidence": True,
                    "citations": [],
                }
