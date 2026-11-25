import argparse
import csv
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline

DATA_DIR = Path(__file__).resolve().parents[1] / "data/synthetic"


def evaluate(comments: list[str], labels: list[str], target: str) -> None:
    model = make_pipeline(TfidfVectorizer(), LogisticRegression())
    folds = StratifiedKFold(n_splits=4, shuffle=True, random_state=42)
    predictions = cross_val_predict(model, comments, labels, cv=folds)

    print(f"\n=== {target} ===")
    print(classification_report(labels, predictions, zero_division=0))


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate feedback classification.")
    parser.add_argument(
        "--combined",
        action="store_true",
        help="Evaluate topic and sentiment on the combined dataset.",
    )
    args = parser.parse_args()

    filename = "classification_samples.csv" if args.combined else "topic_samples.csv"
    targets = ("topic", "sentiment") if args.combined else ("topic",)

    with (DATA_DIR / filename).open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    comments = [row["comment"] for row in rows]
    for target in targets:
        labels = [row[target] for row in rows]
        evaluate(comments, labels, target)


if __name__ == "__main__":
    main()
