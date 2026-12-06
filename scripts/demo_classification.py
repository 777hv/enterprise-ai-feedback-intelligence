import argparse
import csv
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sqlalchemy import text

from feedback_intelligence.classification_model import predict_classification
from feedback_intelligence.classification_service import save_classification
from feedback_intelligence.database import get_engine

DATA_PATH = Path(__file__).resolve().parents[1] / "data/synthetic/classification_samples.csv"
MODEL_VERSION = "synthetic-v2"


def main() -> None:
    parser = argparse.ArgumentParser(description="Classify one local feedback item.")
    parser.add_argument("organization_id", type=int)
    parser.add_argument("feedback_id", type=int)
    args = parser.parse_args()
    scope = {"organization_id": args.organization_id, "feedback_id": args.feedback_id}

    engine = get_engine()
    with engine.connect() as connection:
        comment = connection.execute(
            text("""
                SELECT comment FROM feedback
                WHERE id = :feedback_id AND organization_id = :organization_id
            """),
            scope,
        ).scalar_one_or_none()

    if comment is None:
        raise SystemExit("Feedback was not found in this organization.")

    with DATA_PATH.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    comments = [row["comment"] for row in rows]
    predictions = []
    for target in ("topic", "sentiment"):
        model = make_pipeline(TfidfVectorizer(), LogisticRegression())
        model.fit(comments, [row[target] for row in rows])
        predictions.append(predict_classification(model, comment, target, MODEL_VERSION))

    with engine.begin() as connection:
        inserted = sum(
            save_classification(connection, args.organization_id, args.feedback_id, prediction)
            for prediction in predictions
        )

    print(f"New predictions: {inserted}")


if __name__ == "__main__":
    main()
