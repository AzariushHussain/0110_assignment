"""Track the earliest studio reply per inquiry."""

import sqlalchemy as sa
from alembic import op

revision = "1f78c649d302"
down_revision = "69db037d14ca"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "inquiries", sa.Column("first_replied_at", sa.DateTime(timezone=True))
    )
    op.execute("""
        CREATE FUNCTION record_first_studio_reply() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            UPDATE inquiries
            SET first_replied_at = NEW.created_at
            WHERE id = NEW.inquiry_id
              AND (first_replied_at IS NULL OR NEW.created_at < first_replied_at);
            RETURN NEW;
        END;
        $$
    """)
    op.execute("""
        CREATE TRIGGER first_studio_reply
        AFTER INSERT ON messages
        FOR EACH ROW WHEN (NEW.sender = 'studio')
        EXECUTE FUNCTION record_first_studio_reply()
    """)
    op.execute("""
        UPDATE inquiries AS i
        SET first_replied_at = replies.first_at
        FROM (
            SELECT inquiry_id, min(created_at) AS first_at
            FROM messages WHERE sender = 'studio'
            GROUP BY inquiry_id
        ) AS replies
        WHERE i.id = replies.inquiry_id
    """)


def downgrade() -> None:
    op.execute("DROP TRIGGER first_studio_reply ON messages")
    op.execute("DROP FUNCTION record_first_studio_reply()")
    op.drop_column("inquiries", "first_replied_at")
