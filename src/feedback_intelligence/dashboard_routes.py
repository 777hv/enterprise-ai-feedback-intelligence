from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy import RowMapping

from feedback_intelligence.access import can_view_dashboard
from feedback_intelligence.auth import require_user_id
from feedback_intelligence.dashboard_service import (
    TOPIC_CATEGORIES,
    compare_topic_percentages,
    get_period_counts,
    topic_percentages,
)
from feedback_intelligence.database import get_engine

router = APIRouter(tags=["Dashboard"])


def period_payload(counts: RowMapping) -> dict:
    average_rating = counts["average_rating"]
    return {
        "total": counts["total"],
        "average_rating": float(average_rating) if average_rating is not None else None,
        "topic_counts": {category: counts[category] for category in TOPIC_CATEGORIES},
        "topic_percentages": topic_percentages(counts),
    }


@router.get("/organizations/{organization_id}/dashboard")
def compare_periods(
    organization_id: Annotated[int, Path(ge=1, le=2_147_483_647)],
    first_start: date,
    first_end: date,
    second_start: date,
    second_end: date,
    model_version: Annotated[str, Query(min_length=1, max_length=100)],
    user_id: Annotated[int, Depends(require_user_id)],
) -> dict:
    with get_engine().connect() as connection:
        if not can_view_dashboard(connection, user_id, organization_id):
            raise HTTPException(status_code=403, detail="Dashboard access is not allowed.")

        if first_start > first_end or second_start > second_end:
            raise HTTPException(
                status_code=422,
                detail="Start date must be on or before end date.",
            )

        first = get_period_counts(
            connection, organization_id, first_start, first_end, model_version
        )
        second = get_period_counts(
            connection, organization_id, second_start, second_end, model_version
        )

    return {
        "first": period_payload(first),
        "second": period_payload(second),
        "change_percentage_points": compare_topic_percentages(first, second),
    }
