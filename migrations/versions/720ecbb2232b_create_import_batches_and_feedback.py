"""create import batches and feedback

Revision ID: 720ecbb2232b
Revises: 4193c5e040b6
Create Date: 2026-11-24 21:06:03.116207

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '720ecbb2232b'
down_revision: Union[str, Sequence[str], None] = '4193c5e040b6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "import_batches",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "organization_id",
            sa.Integer(),
            sa.ForeignKey("organizations.id"),
            nullable=False,
        ),
        sa.Column("source", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("accepted_count", sa.Integer(), nullable=False),
        sa.Column("rejected_count", sa.Integer(), nullable=False),
        sa.Column("duplicate_count", sa.Integer(), nullable=False),
        sa.UniqueConstraint(
            "organization_id", "source", "id", name="uq_import_batches_scope_id"
        ),
    )
    op.create_table(
        "feedback",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("organization_id", sa.Integer(), nullable=False),
        sa.Column("source", sa.Text(), nullable=False),
        sa.Column("import_batch_id", sa.Integer(), nullable=False),
        sa.Column("source_line", sa.Integer(), nullable=False),
        sa.Column("external_id", sa.Text(), nullable=False),
        sa.Column("submitted_on", sa.Date(), nullable=False),
        sa.Column("channel", sa.String(16), nullable=False),
        sa.Column("rating", sa.SmallInteger(), nullable=True),
        sa.Column("comment", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["organization_id", "source", "import_batch_id"],
            ["import_batches.organization_id", "import_batches.source", "import_batches.id"],
            name="fk_feedback_import_batch_scope",
        ),
        sa.UniqueConstraint(
            "organization_id", "source", "external_id",
            name="uq_feedback_scope_external_id",
        ),
        sa.CheckConstraint("rating BETWEEN 1 AND 5", name="ck_feedback_rating"),
        sa.CheckConstraint(
            "channel IN ('web', 'email', 'phone')", name="ck_feedback_channel"
        ),
    )


def downgrade() -> None:
    op.drop_table("feedback")
    op.drop_table("import_batches")
