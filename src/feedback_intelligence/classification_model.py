from typing import Literal

from sklearn.pipeline import Pipeline

from feedback_intelligence.classification_service import ClassificationPrediction


def predict_classification(
    model: Pipeline,
    comment: str,
    classification_type: Literal["topic", "sentiment"],
    model_version: str,
) -> ClassificationPrediction:
    scores = model.predict_proba([comment])[0]
    best_index = int(scores.argmax())

    return ClassificationPrediction.from_model_score(
        classification_type=classification_type,
        predicted_label=str(model.classes_[best_index]),
        confidence=float(scores[best_index]),
        model_version=model_version,
    )
