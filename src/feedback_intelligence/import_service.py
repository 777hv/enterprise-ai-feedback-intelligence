from dataclasses import dataclass

from sqlalchemy import Connection, text

from feedback_intelligence.csv_import import CsvImportResult


@dataclass
class ImportSummary:
    batch_id: int
    accepted_count: int
    duplicate_count: int
    rejected: list[tuple[int, str]]


def save_feedback_import(
    connection: Connection,
    organization_id: int,
    source: str,
    parsed: CsvImportResult,
) -> ImportSummary:
    batch_id = connection.execute(
        text("""
            INSERT INTO import_batches (
                organization_id, source, accepted_count, rejected_count, duplicate_count
            ) VALUES (:organization_id, :source, 0, :rejected_count, 0)
            RETURNING id
        """),
        {
            "organization_id": organization_id,
            "source": source,
            "rejected_count": len(parsed.rejected),
        },
    ).scalar_one()

    insert_feedback = text("""
        INSERT INTO feedback (
            organization_id, source, import_batch_id, source_line,
            external_id, submitted_on, channel, rating, comment
        ) VALUES (
            :organization_id, :source, :import_batch_id, :source_line,
            :external_id, :submitted_on, :channel, :rating, :comment
        )
        ON CONFLICT ON CONSTRAINT uq_feedback_scope_external_id DO NOTHING
        RETURNING id
    """)

    accepted_count = 0
    for line_number, feedback in parsed.accepted:
        inserted_id = connection.execute(
            insert_feedback,
            {
                **feedback.model_dump(),
                "organization_id": organization_id,
                "source": source,
                "import_batch_id": batch_id,
                "source_line": line_number,
            },
        ).scalar_one_or_none()

        if inserted_id is not None:
            accepted_count += 1

    duplicate_count = len(parsed.accepted) - accepted_count
    connection.execute(
        text("""
            UPDATE import_batches
            SET accepted_count = :accepted_count,
                duplicate_count = :duplicate_count
            WHERE id = :batch_id
        """),
        {
            "batch_id": batch_id,
            "accepted_count": accepted_count,
            "duplicate_count": duplicate_count,
        },
    )

    return ImportSummary(batch_id, accepted_count, duplicate_count, parsed.rejected)
