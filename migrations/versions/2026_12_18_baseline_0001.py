"""Baseline: the SurfCoach schema as it stood after Stage 12.

Before Alembic, tables were created by hand-run SQL files and create_all.
This migration builds the same schema from nothing, so a brand-new database
(a teammate's, the test database, production) ends up identical to the
development database. The development database already has these tables, so
it is only marked as being at this point (`alembic stamp head`), not rebuilt.

Revision ID: 0001
Revises:
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# Reused below: the database fills these in when a row leaves them out.
NEW_UUID = sa.text("gen_random_uuid()")
EMPTY_ARRAY = sa.text("'[]'::jsonb")


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("hashed_password", sa.String(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint(
            "length(btrim(name)) BETWEEN 1 AND 50", name="users_name_not_blank"
        ),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "profiles",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("height_cm", sa.Integer(), nullable=False),
        sa.Column("weight_kg", sa.Float(), nullable=False),
        sa.Column("skill", sa.String(length=20), nullable=False),
        sa.Column("region", sa.String(length=100), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id"),
        sa.CheckConstraint(
            "height_cm BETWEEN 100 AND 250", name="profiles_height_cm_check"
        ),
        sa.CheckConstraint(
            "weight_kg BETWEEN 30 AND 250", name="profiles_weight_kg_check"
        ),
        sa.CheckConstraint(
            "skill IN ('beginner', 'intermediate', 'expert')",
            name="profiles_skill_check",
        ),
    )

    op.create_table(
        "spots",
        sa.Column("id", sa.Uuid(), server_default=NEW_UUID, nullable=False),
        sa.Column("slug", sa.String(length=60), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("city", sa.String(length=100), nullable=False),
        sa.Column(
            "region",
            sa.String(length=40),
            server_default=sa.text("'socal'"),
            nullable=False,
        ),
        sa.Column("break_type", sa.String(length=120), nullable=False),
        sa.Column("skill_level", sa.String(length=20), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("hazards", sa.Text(), nullable=False),
        sa.Column("parking", sa.Text(), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
        sa.Column("sort_order", sa.Integer(), server_default="0", nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
        sa.CheckConstraint(
            "latitude BETWEEN -90 AND 90", name="spots_latitude_check"
        ),
        sa.CheckConstraint(
            "longitude BETWEEN -180 AND 180", name="spots_longitude_check"
        ),
        sa.CheckConstraint(
            "skill_level IN ('beginner', 'intermediate', 'expert')",
            name="spots_skill_level_check",
        ),
    )
    op.create_index("ix_spots_region", "spots", ["region"])
    op.create_index("ix_spots_skill_level", "spots", ["skill_level"])

    op.create_table(
        "lessons",
        sa.Column("id", sa.Uuid(), server_default=NEW_UUID, nullable=False),
        sa.Column("slug", sa.String(length=60), nullable=False),
        sa.Column("topic", sa.String(length=30), nullable=False),
        sa.Column("title", sa.String(length=100), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("skill_level", sa.String(length=20), nullable=False),
        sa.Column("read_minutes", sa.Integer(), nullable=False),
        sa.Column(
            "key_points",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=EMPTY_ARRAY,
            nullable=False,
        ),
        sa.Column("sort_order", sa.Integer(), server_default="0", nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
        sa.CheckConstraint(
            "topic IN ('getting-started', 'in-the-water', 'waves-and-safety',"
            " 'gear-care')",
            name="lessons_topic_check",
        ),
        sa.CheckConstraint(
            "skill_level IN ('beginner', 'intermediate', 'expert')",
            name="lessons_skill_level_check",
        ),
        sa.CheckConstraint("read_minutes > 0", name="lessons_read_minutes_check"),
        sa.CheckConstraint(
            "jsonb_typeof(key_points) = 'array'", name="lessons_key_points_check"
        ),
    )
    op.create_index("idx_lessons_skill_level", "lessons", ["skill_level"])
    op.create_index("idx_lessons_topic", "lessons", ["topic"])

    op.create_table(
        "lesson_pages",
        sa.Column("id", sa.Uuid(), server_default=NEW_UUID, nullable=False),
        sa.Column("lesson_id", sa.Uuid(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("kind", sa.String(length=20), nullable=False),
        sa.Column("title", sa.String(length=120), nullable=False),
        sa.Column(
            "blocks",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=EMPTY_ARRAY,
            nullable=False,
        ),
        sa.Column(
            "videos",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=EMPTY_ARRAY,
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["lesson_id"], ["lessons.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("lesson_id", "position"),
        sa.CheckConstraint("position >= 1", name="lesson_pages_position_check"),
        sa.CheckConstraint(
            "kind IN ('text', 'video', 'mistakes')", name="lesson_pages_kind_check"
        ),
        sa.CheckConstraint(
            "jsonb_typeof(blocks) = 'array'", name="lesson_pages_blocks_check"
        ),
        sa.CheckConstraint(
            "jsonb_typeof(videos) = 'array'", name="lesson_pages_videos_check"
        ),
        # Video pages need at least one video. Other pages must have none.
        sa.CheckConstraint(
            "CASE"
            " WHEN jsonb_typeof(videos) <> 'array' THEN FALSE"
            " WHEN kind = 'video' THEN jsonb_array_length(videos) >= 1"
            " ELSE jsonb_array_length(videos) = 0"
            " END",
            name="lesson_pages_videos_match_kind",
        ),
    )

    op.create_table(
        "lesson_progress",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("lesson_id", sa.Uuid(), nullable=False),
        sa.Column("how_completed", sa.String(length=10), nullable=False),
        sa.Column(
            "completed_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["lesson_id"], ["lessons.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "lesson_id"),
        sa.CheckConstraint(
            "how_completed IN ('read', 'skipped')",
            name="lesson_progress_how_completed_check",
        ),
    )


def downgrade() -> None:
    # Children first, because they point at the tables below them.
    op.drop_table("lesson_progress")
    op.drop_table("lesson_pages")
    op.drop_table("lessons")
    op.drop_table("spots")
    op.drop_table("profiles")
    op.drop_table("users")