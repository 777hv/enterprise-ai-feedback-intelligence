import csv
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedKFold, cross_val_predict

from feedback_intelligence.classification_model import build_model
from feedback_intelligence.classification_service import REVIEW_THRESHOLD

DATA_PATH = Path(__file__).resolve().parents[1] / "data/synthetic/classification_samples.csv"
THRESHOLDS = (0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70)
SEEDS = (42, 0, 1, 2, 3)


def out_of_fold_scores(comments: list[str], labels: list[str]) -> tuple[np.ndarray, np.ndarray]:
    """Confidence and correctness of each comment, scored by models that never saw it.

    Repeats cross-validation with several fold splits so one lucky split does not decide.
    """
    classes = np.array(sorted(set(labels)))
    expected = np.array(labels)
    confidence, correct = [], []
    for seed in SEEDS:
        folds = StratifiedKFold(n_splits=4, shuffle=True, random_state=seed)
        scores = cross_val_predict(
            build_model(), comments, labels, cv=folds, method="predict_proba"
        )
        confidence.append(scores.max(axis=1))
        correct.append(classes[scores.argmax(axis=1)] == expected)
    return np.concatenate(confidence), np.concatenate(correct)


def threshold_table(
    confidence: np.ndarray,
    correct: np.ndarray,
    thresholds: tuple[float, ...] = THRESHOLDS,
) -> list[tuple[float, float, float | None]]:
    """For each threshold: share of comments accepted and accuracy among them."""
    rows = []
    for threshold in thresholds:
        accepted = confidence >= threshold
        precision = float(correct[accepted].mean()) if accepted.any() else None
        rows.append((threshold, float(accepted.mean()), precision))
    return rows


def main() -> None:
    with DATA_PATH.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    comments = [row["comment"] for row in rows]
    for target in ("topic", "sentiment"):
        confidence, correct = out_of_fold_scores(comments, [row[target] for row in rows])
        print(f"\n=== {target} (accuracy {correct.mean():.2f}) ===")
        print("threshold  coverage  precision")
        for threshold, coverage, precision in threshold_table(confidence, correct):
            marker = "  <- current" if threshold == REVIEW_THRESHOLD else ""
            shown = "  n/a" if precision is None else f"{precision:.2f}"
            print(f"   {threshold:.2f}      {coverage:.2f}      {shown}{marker}")


if __name__ == "__main__":
    main()
