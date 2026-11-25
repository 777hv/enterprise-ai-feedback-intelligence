from dataclasses import asdict, dataclass
from typing import Literal

from sqlalchemy import Connection, text


@dataclass(frozen=True)
class ClassificationPrediction:
    classification_type: Literal["topic", "sentiment"]
    predicted_label: str
    confidence: float
    review_status: Literal["accepted", "pending_review"]
    model_version: str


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
