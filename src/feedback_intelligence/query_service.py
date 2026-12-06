from sqlalchemy import Connection, RowMapping, text

MAX_CITATIONS = 5


def search_feedback(
    connection: Connection,
    organization_id: int,
    question: str,
) -> list[RowMapping]:
    # Match any meaningful word (OR), not all of them: questions rarely share every word with a comment.
    # shortcut: no full-text index, so each query scans the organization's feedback; add a GIN index when volume grows.
    return connection.execute(
        text("""
            WITH search AS (
                SELECT replace(plainto_tsquery('spanish', :question)::text, '&', '|')::tsquery AS query
            )
            SELECT
                f.id AS feedback_id,
                f.external_id,
                f.submitted_on,
                f.channel,
                f.comment,
                ts_rank(to_tsvector('spanish', f.comment), search.query) AS score
            FROM feedback AS f, search
            WHERE f.organization_id = :organization_id
                AND to_tsvector('spanish', f.comment) @@ search.query
            ORDER BY score DESC, f.id
            LIMIT :limit
        """),
        {"organization_id": organization_id, "question": question, "limit": MAX_CITATIONS},
    ).mappings().all()


def get_feedback_source(
    connection: Connection,
    organization_id: int,
    feedback_id: int,
) -> RowMapping | None:
    return connection.execute(
        text("""
            SELECT id AS feedback_id, external_id, submitted_on, channel, rating, comment
            FROM feedback
            WHERE id = :feedback_id AND organization_id = :organization_id
        """),
        {"organization_id": organization_id, "feedback_id": feedback_id},
    ).mappings().one_or_none()
