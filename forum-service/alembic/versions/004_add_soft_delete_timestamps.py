
from alembic import op
import sqlalchemy as sa


revision = '004_add_soft_delete_timestamps'
down_revision = '003_add_post_thread_id'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('posts', sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True))
    op.add_column('comments', sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    op.drop_column('comments', 'deleted_at')
    op.drop_column('posts', 'deleted_at')
