
import uuid

from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import table, column


revision = '003_add_post_thread_id'
down_revision = '002_drop_vote_uniqueness'
branch_labels = None
depends_on = None


posts_table = table('posts', column('id', sa.Integer()), column('thread_id', sa.String(length=36)))


def upgrade() -> None:
    op.add_column('posts', sa.Column('thread_id', sa.String(length=36), nullable=True))

    bind = op.get_bind()
    rows = bind.execute(sa.select(posts_table.c.id)).fetchall()
    for row in rows:
        bind.execute(
            posts_table.update().where(posts_table.c.id == row.id).values(thread_id=str(uuid.uuid4()))
        )

    op.alter_column('posts', 'thread_id', nullable=False)
    op.create_index('ix_posts_thread_id', 'posts', ['thread_id'], unique=True)


def downgrade() -> None:
    op.drop_index('ix_posts_thread_id', table_name='posts')
    op.drop_column('posts', 'thread_id')
