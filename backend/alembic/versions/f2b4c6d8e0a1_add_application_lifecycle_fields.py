"""add_application_lifecycle_fields

Revision ID: f2b4c6d8e0a1
Revises: e1a3b5c7d9f0
Create Date: 2026-10-04 22:30:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f2b4c6d8e0a1'
down_revision: Union[str, Sequence[str], None] = 'e1a3b5c7d9f0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Add cover_letter, snapshots, and withdrawn_at to applications table
    op.add_column('applications', sa.Column('cover_letter', sa.Text(), nullable=True))
    op.add_column('applications', sa.Column('applicant_name_snapshot', sa.String(length=255), nullable=True))
    op.add_column('applications', sa.Column('applicant_email_snapshot', sa.String(length=255), nullable=True))
    op.add_column('applications', sa.Column('withdrawn_at', sa.DateTime(timezone=True), nullable=True))

    # 2. Add performance index on applications.applied_at
    op.create_index(op.f('ix_applications_applied_at'), 'applications', ['applied_at'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_applications_applied_at'), table_name='applications')
    op.drop_column('applications', 'withdrawn_at')
    op.drop_column('applications', 'applicant_email_snapshot')
    op.drop_column('applications', 'applicant_name_snapshot')
    op.drop_column('applications', 'cover_letter')
