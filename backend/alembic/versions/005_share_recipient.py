"""Bind document grants to existing accounts. Old invitations remain inactive."""
from alembic import op
import sqlalchemy as sa

revision = "b7198fa2d105"
down_revision = "e91b34a7c210"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("document_shares") as batch:
        batch.add_column(sa.Column("recipient_id", sa.Integer(), nullable=True))
        batch.create_foreign_key("fk_share_recipient", "users", ["recipient_id"], ["id"], ondelete="CASCADE")


def downgrade():
    with op.batch_alter_table("document_shares") as batch:
        batch.drop_constraint("fk_share_recipient", type_="foreignkey")
        batch.drop_column("recipient_id")
