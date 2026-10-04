"""add_job_internship_posting_fields

Revision ID: d9f2a81b3c4e
Revises: c8e19f2a4b3d
Create Date: 2026-10-04 16:45:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd9f2a81b3c4e'
down_revision: Union[str, Sequence[str], None] = 'c8e19f2a4b3d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Add fields to jobs table
    op.add_column('jobs', sa.Column('requirements', sa.Text(), nullable=True))
    op.add_column('jobs', sa.Column('responsibilities', sa.Text(), nullable=True))
    op.add_column('jobs', sa.Column('qualifications', sa.Text(), nullable=True))
    op.add_column('jobs', sa.Column('salary_currency', sa.String(length=10), server_default='USD', nullable=False))
    op.add_column('jobs', sa.Column('benefits', sa.JSON(), nullable=True))
    op.add_column('jobs', sa.Column('application_deadline', sa.DateTime(timezone=True), nullable=True))
    op.add_column('jobs', sa.Column('is_published', sa.Boolean(), server_default=sa.text('true'), nullable=False))
    op.create_index(op.f('ix_jobs_is_published'), 'jobs', ['is_published'], unique=False)

    # 2. Add fields to internships table
    op.add_column('internships', sa.Column('requirements', sa.Text(), nullable=True))
    op.add_column('internships', sa.Column('responsibilities', sa.Text(), nullable=True))
    op.add_column('internships', sa.Column('stipend_currency', sa.String(length=10), server_default='USD', nullable=False))
    op.add_column('internships', sa.Column('start_date', sa.DateTime(timezone=True), nullable=True))
    op.add_column('internships', sa.Column('application_deadline', sa.DateTime(timezone=True), nullable=True))
    op.add_column('internships', sa.Column('is_published', sa.Boolean(), server_default=sa.text('true'), nullable=False))
    op.create_index(op.f('ix_internships_is_published'), 'internships', ['is_published'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_internships_is_published'), table_name='internships')
    op.drop_column('internships', 'is_published')
    op.drop_column('internships', 'application_deadline')
    op.drop_column('internships', 'start_date')
    op.drop_column('internships', 'stipend_currency')
    op.drop_column('internships', 'responsibilities')
    op.drop_column('internships', 'requirements')

    op.drop_index(op.f('ix_jobs_is_published'), table_name='jobs')
    op.drop_column('jobs', 'is_published')
    op.drop_column('jobs', 'application_deadline')
    op.drop_column('jobs', 'benefits')
    op.drop_column('jobs', 'salary_currency')
    op.drop_column('jobs', 'qualifications')
    op.drop_column('jobs', 'responsibilities')
    op.drop_column('jobs', 'requirements')
