"""Resumen (preguntas clave / ítems relevantes) en los videos de capacitación.

Solo agrega una columna nueva: no toca datos existentes.

Revision ID: c4d5e6f7a8b9
Revises: a1b2c3d4e5f6
"""
from alembic import op
import sqlalchemy as sa

revision = "c4d5e6f7a8b9"
down_revision = "a1b2c3d4e5f6"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("videos_capacitacion", sa.Column("resumen", sa.Text()))


def downgrade():
    op.drop_column("videos_capacitacion", "resumen")
