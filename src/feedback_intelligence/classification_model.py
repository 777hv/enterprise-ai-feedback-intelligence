from typing import Literal

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline

from feedback_intelligence.classification_service import ClassificationPrediction


def build_model() -> Pipeline:
    # Character n-grams tolerate typos and missing accents ("envio", "pesimo");
    # C=10 keeps scores from collapsing toward 1/3. Chosen in docs/CLASSIFICATION.md.
    return make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), strip_accents="unicode"),
        LogisticRegression(C=10, max_iter=2000),
    )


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
