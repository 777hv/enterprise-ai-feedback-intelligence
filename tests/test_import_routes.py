import os
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from feedback_intelligence import import_routes
from feedback_intelligence.auth import TOKEN_AUDIENCE, TOKEN_ISSUER
from feedback_intelligence.database import get_database_url
from feedback_intelligence.main import app

SAMPLE_CSV = Path(__file__).resolve().parents[1] / "data/synthetic/feedback_sample.csv"


def test_import_requires_bearer_token() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/organizations/1/imports",
            params={"source": "demo"},
            content=SAMPLE_CSV.read_bytes(),
            headers={"Content-Type": "text/csv"},
        )

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


@pytest.mark.skipif(
    os.getenv("RUN_POSTGRES_TESTS") != "1",
    reason="Requires local PostgreSQL with migrations applied",
)
def test_import_requires_membership_in_target_organization(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    secret = "synthetic-test-key-for-http-imports-only"
    monkeypatch.setenv("AUTH_JWT_SECRET", secret)
    engine = create_engine(get_database_url())

    try:
        with engine.connect() as connection:
            # FastAPI shares this connection so the test can roll back every write.
            test_engine = SimpleNamespace(begin=lambda: nullcontext(connection))
            monkeypatch.setattr(import_routes, "get_engine", lambda: test_engine)
            own_org, other_org = connection.execute(
                text("""
                    INSERT INTO organizations (name)
                    VALUES ('HTTP test organization A'), ('HTTP test organization B')
                    RETURNING id
                """)
            ).scalars().all()
            user_id = connection.execute(
                text("INSERT INTO users (email) VALUES ('http-import@example.test') RETURNING id")
            ).scalar_one()
            connection.execute(
                text("""
                    INSERT INTO memberships (organization_id, user_id, role)
                    VALUES (:organization_id, :user_id, 'analyst')
                """),
                {"organization_id": own_org, "user_id": user_id},
            )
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

            with TestClient(app) as client:
                for organization_id, expected_status in [(other_org, 403), (own_org, 201)]:
                    response = client.post(
                        f"/organizations/{organization_id}/imports",
                        params={"source": "demo"},
                        content=SAMPLE_CSV.read_bytes(),
                        headers={
                            "Authorization": f"Bearer {token}",
                            "Content-Type": "text/csv",
                        },
                    )
                    assert response.status_code == expected_status

                assert response.json()["accepted_count"] == 2
                assert response.json()["rejected"][0][0] == 4
    finally:
        engine.dispose()
