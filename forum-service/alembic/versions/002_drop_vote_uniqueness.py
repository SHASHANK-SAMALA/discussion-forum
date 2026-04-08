
from alembic import op
import sqlalchemy as sa


revision = '002_drop_vote_uniqueness'
down_revision = '001_create_forum_tables'
branch_labels = None
depends_on = None


def upgrade() -> None:
        op.execute(
                sa.text(
                        """
                        DELETE FROM votes v_old
                        USING votes v_new
                        WHERE v_old.id < v_new.id
                            AND v_old.user_id = v_new.user_id
                            AND v_old.target_type = v_new.target_type
                            AND v_old.target_id = v_new.target_id
                        """
                )
        )
        op.execute(sa.text('ALTER TABLE votes DROP CONSTRAINT IF EXISTS uq_vote_user_target'))
        op.execute(
                sa.text(
                        """
                        DO $$
                        BEGIN
                            IF NOT EXISTS (
                                SELECT 1 FROM pg_constraint WHERE conname = 'uq_votes_user_target'
                            ) THEN
                                ALTER TABLE votes
                                ADD CONSTRAINT uq_votes_user_target UNIQUE (user_id, target_type, target_id);
                            END IF;
                        END $$;
                        """
                )
        )


def downgrade() -> None:
        op.drop_constraint('uq_votes_user_target', 'votes', type_='unique')
