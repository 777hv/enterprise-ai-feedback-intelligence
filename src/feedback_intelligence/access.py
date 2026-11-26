from sqlalchemy import Connection, text


def can_import_feedback(
    connection: Connection,
    user_id: int,
    organization_id: int,
) -> bool:
    return connection.execute(
        text("""
            SELECT EXISTS (
                SELECT 1
                FROM memberships
                WHERE user_id = :user_id
                  AND organization_id = :organization_id
                  AND role = 'analyst'
            )
        """),
        {"user_id": user_id, "organization_id": organization_id},
    ).scalar_one()

def can_view_dashboard(
    connection: Connection,
    user_id: int,
    organization_id: int,
) -> bool:
    return connection.execute(
        text("""
            SELECT EXISTS (
                SELECT 1 FROM memberships
                WHERE user_id = :user_id
                  AND organization_id = :organization_id
            )
        """),
        {"user_id": user_id, "organization_id": organization_id},
    ).scalar_one()
