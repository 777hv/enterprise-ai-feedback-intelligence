import csv
from io import StringIO
from typing import Annotated

from fastapi import APIRouter, Body, Depends, HTTPException, Path, Query, status

from feedback_intelligence.access import can_import_feedback
from feedback_intelligence.auth import require_user_id
from feedback_intelligence.csv_import import parse_feedback_csv
from feedback_intelligence.database import get_engine
from feedback_intelligence.import_service import ImportSummary, save_feedback_import

MAX_CSV_BYTES = 1_000_000
router = APIRouter(tags=["Feedback imports"])


@router.post("/organizations/{organization_id}/imports", status_code=status.HTTP_201_CREATED)
def import_csv(
    organization_id: Annotated[int, Path(ge=1, le=2_147_483_647)],
    source: Annotated[str, Query(min_length=1, max_length=100)],
    content: Annotated[bytes, Body(media_type="text/csv")],
    user_id: Annotated[int, Depends(require_user_id)],
) -> ImportSummary:
    source = source.strip()
    if not source:
        raise HTTPException(status_code=422, detail="Source must not be blank.")

    if len(content) > MAX_CSV_BYTES:
        raise HTTPException(status_code=413, detail="CSV exceeds the 1 MB limit.")

    with get_engine().begin() as connection:
        if not can_import_feedback(connection, user_id, organization_id):
            raise HTTPException(status_code=403, detail="Import is not allowed.")

        try:
            parsed = parse_feedback_csv(StringIO(content.decode("utf-8-sig"), newline=""))
        except (ValueError, csv.Error) as error:
            raise HTTPException(status_code=422, detail="Invalid CSV file.") from error

        return save_feedback_import(connection, organization_id, source, parsed)
