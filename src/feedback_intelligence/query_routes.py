from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query

from feedback_intelligence.access import can_view_dashboard
from feedback_intelligence.auth import require_user_id
from feedback_intelligence.database import get_engine
from feedback_intelligence.query_service import get_feedback_source, search_feedback

router = APIRouter(tags=["Query"])

OrganizationId = Annotated[int, Path(ge=1, le=2_147_483_647)]


@router.get("/organizations/{organization_id}/query")
def query_feedback(
    organization_id: OrganizationId,
    question: Annotated[str, Query(min_length=1, max_length=500)],
    user_id: Annotated[int, Depends(require_user_id)],
) -> dict:
    with get_engine().connect() as connection:
        if not can_view_dashboard(connection, user_id, organization_id):
            raise HTTPException(status_code=403, detail="Feedback access is not allowed.")

        matches = search_feedback(connection, organization_id, question)

    citations = [
        {
            "feedback_id": row["feedback_id"],
            "external_id": row["external_id"],
            "submitted_on": row["submitted_on"].isoformat(),
            "channel": row["channel"],
            "quote": row["comment"],
            "source_url": f"/organizations/{organization_id}/feedback/{row['feedback_id']}",
        }
        for row in matches
    ]
    return {
        "question": question,
        "insufficient_evidence": not citations,
        "citations": citations,
    }


@router.get("/organizations/{organization_id}/feedback/{feedback_id}")
def open_feedback_source(
    organization_id: OrganizationId,
    feedback_id: Annotated[int, Path(ge=1, le=2_147_483_647)],
    user_id: Annotated[int, Depends(require_user_id)],
) -> dict:
    with get_engine().connect() as connection:
        if not can_view_dashboard(connection, user_id, organization_id):
            raise HTTPException(status_code=403, detail="Feedback access is not allowed.")

        source = get_feedback_source(connection, organization_id, feedback_id)

    if source is None:
        raise HTTPException(status_code=404, detail="Feedback was not found.")

    return {**source, "submitted_on": source["submitted_on"].isoformat()}
