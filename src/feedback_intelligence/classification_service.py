from dataclasses import asdict, dataclass
from typing import Literal

from sqlalchemy import Connection, text

REVIEW_THRESHOLD = 0.60


def review_status_for(
    confidence: float,
) -> Literal["accepted", "pending_review"]:
    if not 0.0 <= confidence <= 1.0:
        raise ValueError("Confidence must be between 0 and 1.")

    return "accepted" if confidence >= REVIEW_THRESHOLD else "pending_review"

@dataclass(frozen=True)
class ClassificationPrediction:
    classification_type: Literal["topic", "sentiment"]
    predicted_label: str
    confidence: float
    review_status: Literal["accepted", "pending_review"]
    model_version: str

    @classmethod
    def from_model_score(
        cls,
        classification_type: Literal["topic", "sentiment"],
        predicted_label: str,
        confidence: float,
        model_version: str,
    ) -> "ClassificationPrediction":
        return cls(
            classification_type=classification_type,
            predicted_label=predicted_label,
            confidence=confidence,
            review_status=review_status_for(confidence),
            model_version=model_version,
        )

def save_classification(
    connection: Connection,
    organization_id: int,
    feedback_id: int,
    prediction: ClassificationPrediction,
) -> bool:
    inserted_id = connection.execute(
        text("""
            INSERT INTO feedback_classifications (
                feedback_id, classification_type, predicted_label,
                confidence, review_status, model_version
            )
            SELECT id, :classification_type, :predicted_label,
                   :confidence, :review_status, :model_version
            FROM feedback
            WHERE id = :feedback_id AND organization_id = :organization_id
            ON CONFLICT ON CONSTRAINT pk_feedback_classifications DO NOTHING
            RETURNING feedback_id
        """),
        {
            **asdict(prediction),
            "feedback_id": feedback_id,
            "organization_id": organization_id,
        },
    ).scalar_one_or_none()

    return inserted_id is not None
