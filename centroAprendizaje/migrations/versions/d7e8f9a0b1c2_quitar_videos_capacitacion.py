"""Quita los videos de capacitación (la sección se eliminó a pedido de la usuaria, 17/12/2026).

Revision ID: d7e8f9a0b1c2
Revises: c4d5e6f7a8b9
"""
from alembic import op
import sqlalchemy as sa

revision = "d7e8f9a0b1c2"
down_revision = "c4d5e6f7a8b9"
branch_labels = None
depends_on = None


def upgrade():
    op.drop_table("videos_capacitacion")


def downgrade():
    op.create_table(
        "videos_capacitacion",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("titulo", sa.String(200), nullable=False),
        sa.Column("descripcion", sa.String(500)),
        sa.Column("resumen", sa.Text()),
        sa.Column("nombre_archivo", sa.String(255), nullable=False),
        sa.Column("tema_id", sa.Integer(), sa.ForeignKey("temas.id")),
        sa.Column("subido_en", sa.DateTime()),
    )
    op.create_index("ix_videos_capacitacion_tema_id", "videos_capacitacion", ["tema_id"])
    op.create_index("ix_videos_capacitacion_subido_en", "videos_capacitacion", ["subido_en"])
