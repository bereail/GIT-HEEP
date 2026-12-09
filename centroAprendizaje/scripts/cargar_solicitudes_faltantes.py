"""Carga en /admin/solicitudes-faltantes las solicitudes de un JSON ya
revisado a mano (ver `timboDocumentacion/nomenclador/solicitudes_faltantes_*.json`).
No pisa nada: si ya hay una solicitud con el mismo servicio y expediente, la
saltea.

Uso: python scripts/cargar_solicitudes_faltantes.py <archivo.json>
"""
import json
import os
import sys
from datetime import date, datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.admin.solicitudes_faltantes import crear_solicitud  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import SolicitudFaltantes  # noqa: E402


def main(ruta):
    with open(ruta, encoding="utf-8") as f:
        datos = json.load(f)
    revisado = datetime.fromisoformat(datos["revisado"]).replace(tzinfo=timezone.utc)
    app = create_app()
    with app.app_context():
        for s in datos["solicitudes"]:
            if SolicitudFaltantes.query.filter_by(servicio=s["servicio"], expediente=s["expediente"]).first():
                print(f"Ya estaba: {s['servicio']} ({s['expediente']})")
                continue
            veredictos = {i["nombre"]: (i["estado"], i["codigos"], i["nota"]) for i in s["items"]}
            crear_solicitud(s["servicio"], s["expediente"], date.fromisoformat(s["enviada"]), s["archivo"],
                            s["items"], veredictos, datos["catalogo"], revisado, quien="Revisión inicial")
            print(f"Cargada: {s['servicio']} ({len(s['items'])} renglones)")
        db.session.commit()


if __name__ == "__main__":
    main(sys.argv[1])
