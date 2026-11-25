"""create feedback classifications

Revision ID: a68f2fb7d89f
Revises: 720ecbb2232b
Create Date: 2026-11-25 15:04:16.290660

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a68f2fb7d89f'
down_revision: Union[str, Sequence[str], None] = '720ecbb2232b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "feedback_classifications",
        sa.Column("feedback_id", sa.Integer(), nullable=False),
        sa.Column("classification_type", sa.String(16), nullable=False),
        sa.Column("predicted_label", sa.String(16), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("review_status", sa.String(16), nullable=False),
        sa.Column("model_version", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint(
            "feedback_id", "classification_type", "model_version",
            name="pk_feedback_classifications",
        ),
        sa.ForeignKeyConstraint(
            ["feedback_id"], ["feedback.id"],
            name="fk_feedback_classifications_feedback",
        ),
        sa.CheckConstraint(
            "(classification_type = 'topic' "
            "AND predicted_label IN ('delivery', 'support', 'product')) "
            "OR (classification_type = 'sentiment' "
            "AND predicted_label IN ('positive', 'neutral', 'negative'))",
            name="ck_feedback_classifications_label",
        ),
        sa.CheckConstraint(
            "confidence BETWEEN 0 AND 1",
            name="ck_feedback_classifications_confidence",
        ),
        sa.CheckConstraint(
            "review_status IN ('accepted', 'pending_review')",
            name="ck_feedback_classifications_review_status",
        ),
    )


def downgrade() -> None:
    op.drop_table("feedback_classifications")
