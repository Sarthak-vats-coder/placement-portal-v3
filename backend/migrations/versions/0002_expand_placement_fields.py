"""Expand placement fields to match job position and salary range."""
from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("placement") as batch:
        batch.alter_column("position", existing_type=sa.String(100), type_=sa.String(150), existing_nullable=True)
        batch.alter_column("salary", existing_type=sa.String(50), type_=sa.String(100), existing_nullable=True)


def downgrade():
    with op.batch_alter_table("placement") as batch:
        batch.alter_column("salary", existing_type=sa.String(100), type_=sa.String(50), existing_nullable=True)
        batch.alter_column("position", existing_type=sa.String(150), type_=sa.String(100), existing_nullable=True)
