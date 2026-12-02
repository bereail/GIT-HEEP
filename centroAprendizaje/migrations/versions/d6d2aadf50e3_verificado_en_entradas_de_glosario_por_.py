"""Verificado en entradas de glosario por tema.

Solo agrega la columna (default True, para no ocultar de golpe lo que ya
estaba público): no toca datos existentes.

Revision ID: d6d2aadf50e3
Revises: a7d3e5f9c2b4
"""
from alembic import op
import sqlalchemy as sa

revision = "d6d2aadf50e3"
down_revision = "a7d3e5f9c2b4"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("entradas_glosario") as t:
        t.add_column(sa.Column("verificado", sa.Boolean(), nullable=False, server_default="1"))


def downgrade():
    with op.batch_alter_table("entradas_glosario") as t:
        t.drop_column("verificado")
