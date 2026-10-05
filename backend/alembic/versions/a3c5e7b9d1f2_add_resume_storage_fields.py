"""add_resume_storage_fields

Revision ID: a3c5e7b9d1f2
Revises: f2b4c6d8e0a1
Create Date: 2026-10-04 23:45:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a3c5e7b9d1f2'
down_revision: Union[str, Sequence[str], None] = 'f2b4c6d8e0a1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Add Phase 10 storage and metadata columns
    op.add_column('resumes', sa.Column('original_filename', sa.String(length=255), nullable=True))
    op.add_column('resumes', sa.Column('stored_filename', sa.String(length=255), nullable=True))
    op.add_column('resumes', sa.Column('storage_path', sa.String(length=1024), nullable=True))
    op.add_column('resumes', sa.Column('file_size', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('resumes', sa.Column('mime_type', sa.String(length=100), nullable=False, server_default='application/pdf'))
    op.add_column('resumes', sa.Column('file_extension', sa.String(length=20), nullable=False, server_default='.pdf'))
    op.add_column('resumes', sa.Column('is_default', sa.Boolean(), nullable=False, server_default=sa.text('false')))

    # Backfill original_filename from legacy file_name column
    op.execute("UPDATE resumes SET original_filename = file_name WHERE original_filename IS NULL")
    op.execute("UPDATE resumes SET stored_filename = file_name WHERE stored_filename IS NULL")
    op.execute("UPDATE resumes SET storage_path = file_url WHERE storage_path IS NULL")
    op.execute("UPDATE resumes SET is_default = is_primary WHERE is_default IS NULL")

    op.alter_column('resumes', 'original_filename', nullable=False)
    op.alter_column('resumes', 'stored_filename', nullable=False)
    op.alter_column('resumes', 'storage_path', nullable=False)

    # 2. Add performance and search indexes
    op.create_index(op.f('ix_resumes_is_default'), 'resumes', ['is_default'], unique=False)
    op.create_index(op.f('ix_resumes_uploaded_at'), 'resumes', ['uploaded_at'], unique=False)
    op.create_index('ix_resumes_user_uploaded_at', 'resumes', ['user_id', 'uploaded_at'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_resumes_user_uploaded_at', table_name='resumes')
    op.drop_index(op.f('ix_resumes_uploaded_at'), table_name='resumes')
    op.drop_index(op.f('ix_resumes_is_default'), table_name='resumes')

    op.drop_column('resumes', 'is_default')
    op.drop_column('resumes', 'file_extension')
    op.drop_column('resumes', 'mime_type')
    op.drop_column('resumes', 'file_size')
    op.drop_column('resumes', 'storage_path')
    op.drop_column('resumes', 'stored_filename')
    op.drop_column('resumes', 'original_filename')
