from datetime import date

from sqlalchemy import Connection, RowMapping, text

TOPIC_CATEGORIES = ("delivery", "support", "product", "pending_review", "unclassified")

def get_period_counts(
    connection: Connection,
    organization_id: int,
    start_date: date,
    end_date: date,
    model_version: str,
) -> RowMapping:
    if start_date > end_date:
        raise ValueError("Start date must be on or before end date.")

    return connection.execute(
        text("""
            SELECT
                COUNT(*) AS total,
                AVG(f.rating) AS average_rating,
                COUNT(*) FILTER (
                    WHERE p.review_status = 'accepted' AND p.predicted_label = 'delivery'
                ) AS delivery,
                COUNT(*) FILTER (
                    WHERE p.review_status = 'accepted' AND p.predicted_label = 'support'
                ) AS support,
                COUNT(*) FILTER (
                    WHERE p.review_status = 'accepted' AND p.predicted_label = 'product'
                ) AS product,
                COUNT(*) FILTER (
                    WHERE p.review_status = 'pending_review'
                ) AS pending_review,
                COUNT(*) FILTER (WHERE p.feedback_id IS NULL) AS unclassified
            FROM feedback AS f
            LEFT JOIN feedback_classifications AS p
                ON p.feedback_id = f.id
                AND p.classification_type = 'topic'
                AND p.model_version = :model_version
            WHERE f.organization_id = :organization_id
                AND f.submitted_on BETWEEN :start_date AND :end_date
        """),
        {
            "organization_id": organization_id,
            "start_date": start_date,
            "end_date": end_date,
            "model_version": model_version,
        },
    ).mappings().one()

def topic_percentages(counts: RowMapping) -> dict[str, float | None]:
    total = counts["total"]
    if total == 0:
        return dict.fromkeys(TOPIC_CATEGORIES)

    return {
        category: 100 * counts[category] / total
        for category in TOPIC_CATEGORIES
    }


def compare_topic_percentages(
    first: RowMapping,
    second: RowMapping,
) -> dict[str, float] | None:
    if first["total"] == 0 or second["total"] == 0:
        return None

    return {
        category: (
            100 * second[category] / second["total"]
            - 100 * first[category] / first["total"]
        )
        for category in TOPIC_CATEGORIES
    }
