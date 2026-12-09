"""Solicitudes de artículos faltantes al Nomenclador y su trazabilidad.

Solo crea tablas nuevas: no toca datos.

Revision ID: b9e4f1a7c3d2
Revises: d6d2aadf50e3
"""
from alembic import op
import sqlalchemy as sa

revision = "b9e4f1a7c3d2"
down_revision = "d6d2aadf50e3"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "solicitudes_faltantes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("servicio", sa.String(120), nullable=False),
        sa.Column("expediente", sa.String(60), nullable=False, server_default=""),
        sa.Column("enviada_en", sa.Date()),
        sa.Column("archivo", sa.String(200), nullable=False, server_default=""),
        sa.Column("catalogo", sa.String(200), nullable=False, server_default=""),
        sa.Column("chequeada_en", sa.DateTime()),
        sa.Column("observaciones", sa.Text(), nullable=False, server_default=""),
        sa.Column("creada_en", sa.DateTime(), nullable=False),
    )
    op.create_table(
        "solicitudes_faltantes_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("solicitud_id", sa.Integer(), sa.ForeignKey("solicitudes_faltantes.id"), nullable=False),
        sa.Column("renglon", sa.Integer(), nullable=False),
        sa.Column("especie", sa.String(20), nullable=False, server_default=""),
        sa.Column("familia", sa.String(20), nullable=False, server_default=""),
        sa.Column("elemento", sa.String(20), nullable=False, server_default=""),
        sa.Column("nombre", sa.String(500), nullable=False),
        sa.Column("art_desc", sa.String(80), nullable=False, server_default=""),
        sa.Column("clasificador", sa.String(20), nullable=False, server_default=""),
        sa.Column("estado_catalogo", sa.String(20), nullable=False, server_default="no_esta"),
        sa.Column("codigos_catalogo", sa.String(200), nullable=False, server_default=""),
        sa.Column("nota", sa.Text(), nullable=False, server_default=""),
        sa.Column("seguimiento", sa.String(20), nullable=False, server_default="pendiente"),
        sa.Column("codigo_asignado", sa.String(40), nullable=False, server_default=""),
        sa.Column("actualizado_en", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_solicitudes_faltantes_items_solicitud_id", "solicitudes_faltantes_items", ["solicitud_id"])
    op.create_table(
        "solicitudes_faltantes_eventos",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("item_id", sa.Integer(), sa.ForeignKey("solicitudes_faltantes_items.id"), nullable=False),
        sa.Column("en", sa.DateTime(), nullable=False),
        sa.Column("quien", sa.String(120), nullable=False, server_default=""),
        sa.Column("detalle", sa.Text(), nullable=False, server_default=""),
    )
    op.create_index("ix_solicitudes_faltantes_eventos_item_id", "solicitudes_faltantes_eventos", ["item_id"])


def downgrade():
    op.drop_index("ix_solicitudes_faltantes_eventos_item_id", table_name="solicitudes_faltantes_eventos")
    op.drop_table("solicitudes_faltantes_eventos")
    op.drop_index("ix_solicitudes_faltantes_items_solicitud_id", table_name="solicitudes_faltantes_items")
    op.drop_table("solicitudes_faltantes_items")
    op.drop_table("solicitudes_faltantes")
