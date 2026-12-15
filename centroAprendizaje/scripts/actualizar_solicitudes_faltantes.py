"""Aplica un JSON de `timboDocumentacion/nomenclador/solicitudes_*.json` (el
mismo formato de cargar_solicitudes_faltantes.py) a solicitudes que ya están
cargadas: por renglón, actualiza estado en el Catálogo WEB, códigos, nota y
datos de clasificación, y las observaciones de la solicitud. Cada cambio de
renglón queda en el historial. No toca el
seguimiento ni el código asignado, y no crea solicitudes nuevas.

Uso: python scripts/actualizar_solicitudes_faltantes.py <archivo.json>
"""
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.admin.solicitudes_faltantes import registrar  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import SolicitudFaltantes  # noqa: E402
from app.models.solicitud_faltantes import ESTADOS_CATALOGO  # noqa: E402

CAMPOS = {"estado": "estado_catalogo", "codigos": "codigos_catalogo", "nota": "nota", "especie": "especie",
          "familia": "familia", "elemento": "elemento", "clasificador": "clasificador"}


def main(ruta):
    with open(ruta, encoding="utf-8") as f:
        datos = json.load(f)
    app = create_app()
    with app.app_context():
        for s in datos["solicitudes"]:
            sol = SolicitudFaltantes.query.filter_by(servicio=s["servicio"], expediente=s["expediente"]).first()
            if not sol:
                print(f"No está cargada: {s['servicio']} ({s['expediente']})")
                continue
            por_renglon = {i.renglon: i for i in sol.items}
            cambiados = 0
            for it in s["items"]:
                item = por_renglon.get(it["renglon"])
                if not item:
                    print(f"  Falta el renglón {it['renglon']}")
                    continue
                if all(getattr(item, c) == it[k] for k, c in CAMPOS.items()):
                    continue
                for k, c in CAMPOS.items():
                    setattr(item, c, it[k])
                item.actualizado_en = datetime.now(timezone.utc)
                registrar(item, f"Rechequeado ({datos['catalogo']}): {ESTADOS_CATALOGO[it['estado']][0]}"
                                + (f" ({it['codigos']})" if it["codigos"] else "") + ".", "Administración")
                cambiados += 1
            if s.get("observaciones", sol.observaciones) != sol.observaciones:
                sol.observaciones = s["observaciones"]
                print(f"{s['servicio']}: observaciones actualizadas")
            sol.catalogo = datos["catalogo"]
            sol.chequeada_en = datetime.fromisoformat(datos["revisado"]).replace(tzinfo=timezone.utc)
            db.session.commit()
            print(f"{s['servicio']}: {cambiados} renglones actualizados")


if __name__ == "__main__":
    main(sys.argv[1])
