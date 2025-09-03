"""add_goals_and_bible_reading_tables

Revision ID: 8039a40de53d
Revises: d3898cf9617a
Create Date: 2025-08-19 11:42:06.007965

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '8039a40de53d'
down_revision: Union[str, None] = 'd3898cf9617a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create goals table
    op.create_table('goals',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('type', sa.String(), nullable=False),
        sa.Column('target_value', sa.Integer(), nullable=True),
        sa.Column('current_value', sa.Integer(), nullable=True),
        sa.Column('start_date', sa.Date(), nullable=True),
        sa.Column('end_date', sa.Date(), nullable=True),
        sa.Column('completed', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create bible_reading_logs table
    op.create_table('bible_reading_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('book', sa.String(), nullable=False),
        sa.Column('chapter', sa.Integer(), nullable=False),
        sa.Column('verse_start', sa.Integer(), nullable=True),
        sa.Column('verse_end', sa.Integer(), nullable=True),
        sa.Column('plan_name', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for better performance
    op.create_index('idx_goals_user_id', 'goals', ['user_id'])
    op.create_index('idx_goals_completed', 'goals', ['completed'])
    op.create_index('idx_bible_reading_user_id', 'bible_reading_logs', ['user_id'])
    op.create_index('idx_bible_reading_date', 'bible_reading_logs', ['date'])


def downgrade() -> None:
    # Drop indexes
    op.drop_index('idx_bible_reading_date', 'bible_reading_logs')
    op.drop_index('idx_bible_reading_user_id', 'bible_reading_logs')
    op.drop_index('idx_goals_completed', 'goals')
    op.drop_index('idx_goals_user_id', 'goals')
    
    # Drop tables
    op.drop_table('bible_reading_logs')
    op.drop_table('goals')
