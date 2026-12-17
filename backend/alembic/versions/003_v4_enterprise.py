"""v4_enterprise

Revision ID: c4e91f02a8d1
Revises: a8b3c1e74f12
Create Date: 2026-12-17 03:45:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


revision: str = "c4e91f02a8d1"
down_revision: Union[str, Sequence[str], None] = "a8b3c1e74f12"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "erp_products",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("sku", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("category", sa.String(length=80), nullable=False),
        sa.Column("quantity", sa.Float(), nullable=False),
        sa.Column("purchase_price_inr", sa.Float(), nullable=False),
        sa.Column("selling_price_inr", sa.Float(), nullable=False),
        sa.Column("reorder_threshold", sa.Float(), nullable=False),
        sa.Column("supplier_name", sa.String(length=160), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_erp_products_user_id", "erp_products", ["user_id"], unique=False)
    op.create_index("ix_erp_products_sku", "erp_products", ["sku"], unique=False)

    op.create_table(
        "erp_parties",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("party_type", sa.String(length=30), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("contact_info", sa.String(length=200), nullable=True),
        sa.Column("balance_inr", sa.Float(), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_erp_parties_user_id", "erp_parties", ["user_id"], unique=False)

    op.create_table(
        "erp_transactions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("tx_type", sa.String(length=30), nullable=False),
        sa.Column("product_id", sa.Integer(), nullable=True),
        sa.Column("party_id", sa.Integer(), nullable=True),
        sa.Column("quantity", sa.Float(), nullable=False),
        sa.Column("unit_price_inr", sa.Float(), nullable=False),
        sa.Column("tax_percent", sa.Float(), nullable=False),
        sa.Column("total_inr", sa.Float(), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["party_id"], ["erp_parties.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["product_id"], ["erp_products.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_erp_transactions_user_id", "erp_transactions", ["user_id"], unique=False)

    op.create_table(
        "erp_employees",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=180), nullable=False),
        sa.Column("role_title", sa.String(length=120), nullable=False),
        sa.Column("joining_date", sa.String(length=20), nullable=False),
        sa.Column("monthly_salary_inr", sa.Float(), nullable=False),
        sa.Column("attendance_days", sa.Integer(), nullable=False),
        sa.Column("leave_days", sa.Integer(), nullable=False),
        sa.Column("is_synthetic_demo", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_erp_employees_user_id", "erp_employees", ["user_id"], unique=False)

    op.create_table(
        "erp_assets",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("asset_name", sa.String(length=200), nullable=False),
        sa.Column("purchase_date", sa.String(length=20), nullable=False),
        sa.Column("purchase_cost_inr", sa.Float(), nullable=False),
        sa.Column("useful_life_years", sa.Integer(), nullable=False),
        sa.Column("residual_value_inr", sa.Float(), nullable=False),
        sa.Column("depreciation_method", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_erp_assets_user_id", "erp_assets", ["user_id"], unique=False)

    op.create_table(
        "domain_entries",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("domain_type", sa.String(length=40), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("category", sa.String(length=80), nullable=False),
        sa.Column("amount_inr", sa.Float(), nullable=False),
        sa.Column("entry_date", sa.String(length=20), nullable=False),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_domain_entries_user_id", "domain_entries", ["user_id"], unique=False)
    op.create_index("ix_domain_entries_domain_type", "domain_entries", ["domain_type"], unique=False)

    op.create_table(
        "workspace_notes_tasks",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("item_type", sa.String(length=20), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("body", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("priority", sa.String(length=20), nullable=False),
        sa.Column("due_date", sa.String(length=20), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_workspace_notes_tasks_user_id", "workspace_notes_tasks", ["user_id"], unique=False)


def downgrade() -> None:
    for tbl in (
        "workspace_notes_tasks",
        "domain_entries",
        "erp_assets",
        "erp_employees",
        "erp_transactions",
        "erp_parties",
        "erp_products",
    ):
        op.drop_table(tbl)
