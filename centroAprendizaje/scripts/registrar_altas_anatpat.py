"""Anatomía Patológica en /admin/solicitudes-faltantes: los 19 renglones pedidos por mail el 11/12/2026, dados de
alta (mail de nomencladorms del 19/12/2026, verificado contra el Catálogo WEB del 19/12/2026) → «Dado de alta».

Idempotente. Uso: python scripts/registrar_altas_anatpat.py [aplicar]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.admin.solicitudes_faltantes import registrar  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import SolicitudFaltantes  # noqa: E402

# renglón de la planilla del 11/12 → código que apareció en el Catálogo WEB
CODIGOS = {
    1: "38.6.14.1",    # NAVAJAS DESCARTABLES S-35 → genérico HOJAS DE BISTURI (como se pidió)
    2: "37.2.754.1",   # PARAFINA HISTOPLAST WAX
    3: "37.2.760.3",   # HISTOKIT HONGOS GROCOTT
    4: "37.2.762.1",   # HISTODECAL NITRIC
    5: "37.2.762.2",   # HISTODECAL EXTRA
    6: "37.2.755.1",   # DESHIDRATANTE 100°
    7: "37.2.756.1",   # TINTA MARCADORA QUIRURGICA
    8: "37.2.757.1",   # GIEMSA (en el catálogo: «GIEMNSA»)
    9: "38.4.277.1",   # PATHOBOX RACK
    10: "38.4.277.2",  # PATHOBOX CAJA DE ARCHIVO
    11: "37.2.758.1",  # FIJADOR DE BOUIN
    12: "38.4.276.1",  # ADHESIVO USO HISTOLOGICO
    13: "37.2.761.1",  # COLORACION DE PAS
    14: "37.2.759.1",  # CLORURO DE ORO
    15: "38.4.275.1",  # LIMPIADOR DE PARAFINA R-WAX
    16: "38.4.60.4",   # PORTAOBJETOS BORDE ESMERILADO 7102
    17: "38.4.60.5",   # PORTAOBJETOS BORDE ESMERILADO 7105
    18: "37.2.760.1",  # HISTOKIT TRICROMICA DE MASSON
    19: "37.2.760.2",  # HISTOKIT RETICULINA
}
DETALLE = "Dado de alta: avisado por mail de nomencladorms el 19/12/2026; verificado en el Catálogo WEB del 19/12/2026 con el código {codigo}."


def main(aplicar):
    app = create_app()
    with app.app_context():
        for sol in SolicitudFaltantes.query.all():
            if "Anatomía Patológica" not in sol.servicio:
                continue
            for item in sol.items:
                codigo = CODIGOS.get(item.renglon)
                if not codigo or item.seguimiento == "dado_de_alta":
                    continue
                print(f"  Dado de alta {codigo}: renglón {item.renglon} {item.nombre[:60]}")
                if aplicar:
                    item.seguimiento, item.codigo_asignado = "dado_de_alta", codigo
                    item.estado_catalogo, item.codigos_catalogo = "ya_esta", codigo
                    registrar(item, DETALLE.format(codigo=codigo))
        if aplicar:
            db.session.commit()
            print("Aplicado.")
        else:
            print("(solo muestra: agregar «aplicar» para hacerlo)")


if __name__ == "__main__":
    main(len(sys.argv) > 1 and sys.argv[1] == "aplicar")
