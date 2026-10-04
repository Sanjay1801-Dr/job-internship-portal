"""add_search_indexes_and_stipend_range

Revision ID: e1a3b5c7d9f0
Revises: d9f2a81b3c4e
Create Date: 2026-10-04 19:30:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e1a3b5c7d9f0'
down_revision: Union[str, Sequence[str], None] = 'd9f2a81b3c4e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Add stipend_min and stipend_max to internships
    op.add_column('internships', sa.Column('stipend_min', sa.Numeric(precision=12, scale=2), nullable=True))
    op.add_column('internships', sa.Column('stipend_max', sa.Numeric(precision=12, scale=2), nullable=True))
    op.create_index(op.f('ix_internships_stipend_min'), 'internships', ['stipend_min'], unique=False)

    # 2. Add performance search indexes on jobs
    op.create_index(op.f('ix_jobs_created_at'), 'jobs', ['created_at'], unique=False)
    op.create_index(op.f('ix_jobs_application_deadline'), 'jobs', ['application_deadline'], unique=False)

    # 3. Add performance search indexes on internships
    op.create_index(op.f('ix_internships_created_at'), 'internships', ['created_at'], unique=False)
    op.create_index(op.f('ix_internships_application_deadline'), 'internships', ['application_deadline'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_internships_application_deadline'), table_name='internships')
    op.drop_index(op.f('ix_internships_created_at'), table_name='internships')
    op.drop_index(op.f('ix_jobs_application_deadline'), table_name='jobs')
    op.drop_index(op.f('ix_jobs_created_at'), table_name='jobs')

    op.drop_index(op.f('ix_internships_stipend_min'), table_name='internships')
    op.drop_column('internships', 'stipend_max')
    op.drop_column('internships', 'stipend_min')
