"""Solicitudes de artículos faltantes al Nomenclador (planilla modelo por mail,
rubros 37/38: reactivos, insumos de laboratorio, medicamentos y productos
médicos) y su trazabilidad renglón por renglón: qué dice el Catálogo WEB,
qué se hizo con cada uno y quién lo cambió. Nada se borra: cada cambio queda
en `EventoSolicitudFaltante`."""
from datetime import datetime, timezone

from app.extensions import db


def _ahora():
    return datetime.now(timezone.utc)


# Qué encontramos en el Catálogo WEB para cada renglón. (texto, color)
ESTADOS_CATALOGO = {
    "ya_esta": ("Ya está", "verde"),
    "generico": ("Genérico", "azul"),
    "revisar": ("Revisar", "amarillo"),
    "no_esta": ("No está", "naranja"),
}
ORDEN_CATALOGO = ("ya_esta", "generico", "revisar", "no_esta")

# Qué pasó con el pedido de cada renglón.
SEGUIMIENTO = {
    "pendiente": ("Pendiente", "gris"),
    "usar_existente": ("Usa código existente", "verde"),
    "consultado": ("Consultado", "amarillo"),
    "cargado": ("Cargado en TIMBÓ (borrador)", "amarillo"),
    "pedido": ("Alta pedida", "azul"),
    "dado_de_alta": ("Dado de alta", "verde"),
    "rechazado": ("Rechazado", "naranja"),
}
ORDEN_SEGUIMIENTO = ("pendiente", "consultado", "usar_existente", "cargado", "pedido", "dado_de_alta", "rechazado")


class SolicitudFaltantes(db.Model):
    __tablename__ = "solicitudes_faltantes"

    id = db.Column(db.Integer, primary_key=True)
    servicio = db.Column(db.String(120), nullable=False)
    expediente = db.Column(db.String(60), nullable=False, default="")
    enviada_en = db.Column(db.Date)  # fecha de la planilla
    archivo = db.Column(db.String(200), nullable=False, default="")
    catalogo = db.Column(db.String(200), nullable=False, default="")  # copia del Catálogo WEB con que se chequeó
    chequeada_en = db.Column(db.DateTime)
    observaciones = db.Column(db.Text, nullable=False, default="")
    creada_en = db.Column(db.DateTime, nullable=False, default=_ahora)

    items = db.relationship("ItemSolicitudFaltante", back_populates="solicitud",
                            order_by="ItemSolicitudFaltante.renglon", cascade="all, delete-orphan")

    def cuenta(self, campo):
        claves = ORDEN_CATALOGO if campo == "estado_catalogo" else ORDEN_SEGUIMIENTO
        valores = [getattr(i, campo) for i in self.items]
        return {k: valores.count(k) for k in claves}


class ItemSolicitudFaltante(db.Model):
    __tablename__ = "solicitudes_faltantes_items"

    id = db.Column(db.Integer, primary_key=True)
    solicitud_id = db.Column(db.Integer, db.ForeignKey("solicitudes_faltantes.id"), nullable=False, index=True)
    renglon = db.Column(db.Integer, nullable=False)
    especie = db.Column(db.String(20), nullable=False, default="")
    familia = db.Column(db.String(20), nullable=False, default="")
    elemento = db.Column(db.String(20), nullable=False, default="")
    nombre = db.Column(db.String(500), nullable=False)
    art_desc = db.Column(db.String(80), nullable=False, default="")
    clasificador = db.Column(db.String(20), nullable=False, default="")
    estado_catalogo = db.Column(db.String(20), nullable=False, default="no_esta")  # ver ESTADOS_CATALOGO
    codigos_catalogo = db.Column(db.String(200), nullable=False, default="")  # ítems del Catálogo WEB que sirven o se parecen
    nota = db.Column(db.Text, nullable=False, default="")
    seguimiento = db.Column(db.String(20), nullable=False, default="pendiente")  # ver SEGUIMIENTO
    codigo_asignado = db.Column(db.String(40), nullable=False, default="")  # el que da la Unidad Rectora
    actualizado_en = db.Column(db.DateTime, nullable=False, default=_ahora)

    solicitud = db.relationship("SolicitudFaltantes", back_populates="items")
    eventos = db.relationship("EventoSolicitudFaltante", back_populates="item",
                              order_by="EventoSolicitudFaltante.en.desc()", cascade="all, delete-orphan")


class EventoSolicitudFaltante(db.Model):
    """Un cambio en un renglón (o la carga inicial). Nunca se borra."""

    __tablename__ = "solicitudes_faltantes_eventos"

    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey("solicitudes_faltantes_items.id"), nullable=False, index=True)
    en = db.Column(db.DateTime, nullable=False, default=_ahora)
    quien = db.Column(db.String(120), nullable=False, default="")
    detalle = db.Column(db.Text, nullable=False, default="")

    item = db.relationship("ItemSolicitudFaltante", back_populates="eventos")
