"""Videos de capacitación subidos a mano por la administradora.

Solo crea una tabla nueva: no toca datos.

Revision ID: a1b2c3d4e5f6
Revises: b9e4f1a7c3d2
"""
from alembic import op
import sqlalchemy as sa

revision = "a1b2c3d4e5f6"
down_revision = "b9e4f1a7c3d2"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "videos_capacitacion",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("titulo", sa.String(200), nullable=False),
        sa.Column("descripcion", sa.String(500)),
        sa.Column("nombre_archivo", sa.String(255), nullable=False),
        sa.Column("tema_id", sa.Integer(), sa.ForeignKey("temas.id")),
        sa.Column("subido_en", sa.DateTime()),
    )
    op.create_index("ix_videos_capacitacion_tema_id", "videos_capacitacion", ["tema_id"])
    op.create_index("ix_videos_capacitacion_subido_en", "videos_capacitacion", ["subido_en"])


def downgrade():
    op.drop_index("ix_videos_capacitacion_subido_en", table_name="videos_capacitacion")
    op.drop_index("ix_videos_capacitacion_tema_id", table_name="videos_capacitacion")
    op.drop_table("videos_capacitacion")
