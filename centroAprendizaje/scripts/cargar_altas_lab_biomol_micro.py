"""Carga en /admin/solicitudes-faltantes las 3 solicitudes del 03/12/2026
(Laboratorio Central, Biología Molecular, Microbiología) ya con el resultado
final: verificadas el 14/12/2026 contra el Catálogo WEB real, los 425
renglones con su código y «Dado de alta». Datos en
timboDocumentacion/nomenclador/altas_lab_biomol_micro_14-12-2026.json.
No pisa nada: si ya existe una solicitud con el mismo servicio y expediente,
la saltea (igual que cargar_solicitudes_faltantes.py).

Uso: python scripts/cargar_altas_lab_biomol_micro.py
"""
import json
import os
import sys
from datetime import date, datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.admin.solicitudes_faltantes import registrar  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models.solicitud_faltantes import ItemSolicitudFaltante, SolicitudFaltantes  # noqa: E402

RUTA_JSON = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                         "timboDocumentacion", "nomenclador", "altas_lab_biomol_micro_14-12-2026.json")


def main():
    with open(RUTA_JSON, encoding="utf-8") as f:
        datos = json.load(f)
    app = create_app()
    with app.app_context():
        for s in datos["solicitudes"]:
            if SolicitudFaltantes.query.filter_by(servicio=s["servicio"], expediente=s["expediente"]).first():
                print(f"Ya estaba: {s['servicio']} ({s['expediente']})")
                continue
            sol = SolicitudFaltantes(servicio=s["servicio"], expediente=s["expediente"],
                                     enviada_en=date.fromisoformat(s["enviada"]), archivo=s["archivo"],
                                     catalogo=datos["catalogo"],
                                     chequeada_en=datetime.now(timezone.utc))
            db.session.add(sol)
            for it in s["items"]:
                item = ItemSolicitudFaltante(renglon=it["renglon"], especie=it["especie"], familia=it["familia"],
                                             elemento=it["elemento"], nombre=it["nombre"], art_desc=it["art_desc"],
                                             clasificador=it["clasificador"], estado_catalogo=it["estado_catalogo"],
                                             codigos_catalogo=it["codigos_catalogo"], nota=it["nota"],
                                             seguimiento=it["seguimiento"], codigo_asignado=it["codigo_asignado"])
                sol.items.append(item)
                registrar(item, f"Cargado ya verificado ({datos['catalogo']}): código {it['codigo_asignado']}, "
                                f"seguimiento «Dado de alta».", quien="Administración")
            db.session.commit()
            print(f"Cargada: {s['servicio']} ({len(s['items'])} renglones, todos Dado de alta)")


if __name__ == "__main__":
    main()
