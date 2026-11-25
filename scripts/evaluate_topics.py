import csv
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline

DATA_PATH = Path(__file__).resolve().parents[1] / "data/synthetic/topic_samples.csv"


def main() -> None:
    with DATA_PATH.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    comments = [row["comment"] for row in rows]
    topics = [row["topic"] for row in rows]

    model = make_pipeline(TfidfVectorizer(), LogisticRegression())
    folds = StratifiedKFold(n_splits=4, shuffle=True, random_state=42)
    predictions = cross_val_predict(model, comments, topics, cv=folds)

    print(classification_report(topics, predictions, zero_division=0))


if __name__ == "__main__":
    main()
