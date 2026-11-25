import os
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
from fastapi.testclient import TestClient
from sqlalchemy import text

from feedback_intelligence.auth import TOKEN_AUDIENCE, TOKEN_ISSUER
from feedback_intelligence.database import get_engine
from feedback_intelligence.main import app

SAMPLE_CSV = Path(__file__).resolve().parents[1] / "data/synthetic/feedback_sample.csv"


def main() -> None:
    with get_engine().connect() as connection:
        organizations = dict(
            connection.execute(
                text("""
                    SELECT name, id FROM organizations
                    WHERE name IN ('Feedback Demo A', 'Feedback Demo B')
                """)
            ).all()
        )
        user_id = connection.execute(
            text("SELECT id FROM users WHERE email = 'demo-analyst@example.test'")
        ).scalar_one_or_none()

    if user_id is None or len(organizations) != 2:
        raise SystemExit("Run data/synthetic/demo_seed.sql before starting the demo.")

    secret = secrets.token_hex(32)
    os.environ["AUTH_JWT_SECRET"] = secret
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

    headers = {"Authorization": f"Bearer {token}", "Content-Type": "text/csv"}
    content = SAMPLE_CSV.read_bytes()
    scenarios = [
        ("Feedback Demo B", 403),
        ("Feedback Demo A", 201),
        ("Feedback Demo A", 201),
    ]

    with TestClient(app) as client:
        for name, expected_status in scenarios:
            response = client.post(
                f"/organizations/{organizations[name]}/imports",
                params={"source": "portfolio-demo"},
                content=content,
                headers=headers,
            )
            if response.status_code != expected_status:
                raise SystemExit(f"{name}: expected HTTP {expected_status}, got {response.status_code}.")

            print(f"{name}: HTTP {response.status_code}")
            if expected_status == 201:
                result = response.json()
                print(
                    f"  Accepted: {result['accepted_count']}, "
                    f"rejected: {len(result['rejected'])}, "
                    f"duplicates: {result['duplicate_count']}"
                )

    if (result["accepted_count"], len(result["rejected"]), result["duplicate_count"]) != (0, 1, 2):
        raise SystemExit("The repeated import returned unexpected counts.")


if __name__ == "__main__":
    main()
