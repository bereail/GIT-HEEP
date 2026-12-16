from datetime import datetime, timezone

from app.extensions import db


def _ahora():
    return datetime.now(timezone.utc)


class VideoCapacitacion(db.Model):
    """Video de una capacitación, grabado y subido a mano por la administradora.
    El archivo vive en app/static/videos_capacitacion/."""

    __tablename__ = "videos_capacitacion"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.String(500))
    resumen = db.Column(db.Text)
    nombre_archivo = db.Column(db.String(255), nullable=False)
    tema_id = db.Column(db.Integer, db.ForeignKey("temas.id"), nullable=True, index=True)
    subido_en = db.Column(db.DateTime, default=_ahora, index=True)

    tema = db.relationship("Tema")

    @property
    def resumen_items(self):
        """Cada línea no vacía del resumen, como lista de ítems para mostrar."""
        if not self.resumen:
            return []
        return [linea.strip() for linea in self.resumen.splitlines() if linea.strip()]
