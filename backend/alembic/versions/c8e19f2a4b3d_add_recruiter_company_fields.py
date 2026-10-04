"""add_recruiter_company_fields

Revision ID: c8e19f2a4b3d
Revises: a7f8e32c9101
Create Date: 2026-10-04 16:35:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c8e19f2a4b3d'
down_revision: Union[str, Sequence[str], None] = 'a7f8e32c9101'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Add corporate entity & branding columns to companies table
    op.add_column('companies', sa.Column('legal_name', sa.String(length=255), nullable=True))
    op.add_column('companies', sa.Column('founded_year', sa.Integer(), nullable=True))
    op.add_column('companies', sa.Column('email', sa.String(length=255), nullable=True))
    op.add_column('companies', sa.Column('phone', sa.String(length=50), nullable=True))
    op.add_column('companies', sa.Column('city', sa.String(length=100), nullable=True))
    op.add_column('companies', sa.Column('state', sa.String(length=100), nullable=True))
    op.add_column('companies', sa.Column('country', sa.String(length=100), nullable=True))
    op.add_column('companies', sa.Column('linkedin_url', sa.String(length=500), nullable=True))
    op.add_column('companies', sa.Column('github_url', sa.String(length=500), nullable=True))
    op.add_column('companies', sa.Column('twitter_url', sa.String(length=500), nullable=True))
    op.add_column(
        'companies',
        sa.Column('is_active', sa.Boolean(), server_default=sa.text('true'), nullable=False)
    )

    # 2. Add unique constraint on company name
    op.create_unique_constraint('uq_companies_name', 'companies', ['name'])


def downgrade() -> None:
    op.drop_constraint('uq_companies_name', 'companies', type_='unique')
    op.drop_column('companies', 'is_active')
    op.drop_column('companies', 'twitter_url')
    op.drop_column('companies', 'github_url')
    op.drop_column('companies', 'linkedin_url')
    op.drop_column('companies', 'country')
    op.drop_column('companies', 'state')
    op.drop_column('companies', 'city')
    op.drop_column('companies', 'phone')
    op.drop_column('companies', 'email')
    op.drop_column('companies', 'founded_year')
    op.drop_column('companies', 'legal_name')
