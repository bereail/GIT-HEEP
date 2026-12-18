"""Seguimiento de las solicitudes de Oxígeno y Anatomía Patológica en /admin/solicitudes-faltantes (17/12/2026).

- Oxígeno (OP 1090 / OP 1091): las 3 altas pedidas aparecieron en el Catálogo WEB del 17/12/2026, con el
  mismo texto que las órdenes de provisión → «Dado de alta» con su código.
- Anatomía Patológica: los 19 renglones se mandaron por mail a nomencladorms@santafe.gov.ar el 11/12/2026
  (confirmado por la usuaria) → «Alta pedida», para que el control diario los vigile.

Idempotente. Uso: python scripts/registrar_altas_oxigeno_anatpat.py [aplicar]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.admin.solicitudes_faltantes import registrar  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import SolicitudFaltantes  # noqa: E402

# (parte del nombre de la solicitud, renglón) → (código que apareció en el Catálogo WEB, fecha en que apareció)
OXIGENO = {
    ("OP 1090", 4): ("501.2.37.1", "17/12/2026"),  # ALQUILER DE CONCENTRADOR DE OXIGENO ...
    ("OP 1090", 5): ("501.2.38.1", "17/12/2026"),  # ALQUILER DE TANQUE MADRE DE OXIGENO LIQUIDO ... MOCHILA PORTATIL
    ("OP 1091", 1): ("501.2.39.1", "18/12/2026"),  # ALQUILER DE SISTEMA RESPIRATORIO BPAP CON MASCARA TUBULADORA
}
DETALLE_OX = "Apareció en el Catálogo WEB el {fecha} con el código {codigo}, con el mismo texto que la orden de provisión."
DETALLE_AP = "Pedido de alta enviado por mail a nomencladorms@santafe.gov.ar el 11/12/2026 (sin expediente FORM)."


def main(aplicar):
    app = create_app()
    with app.app_context():
        for sol in SolicitudFaltantes.query.all():
            if "Oxígeno" in sol.servicio:
                for item in sol.items:
                    par = next(((c, f) for (op, r), (c, f) in OXIGENO.items()
                                if r == item.renglon and op in f"{sol.servicio} {sol.expediente}"), None)
                    if not par or item.seguimiento == "dado_de_alta":
                        continue
                    codigo, fecha = par
                    print(f"  Oxígeno → Dado de alta {codigo}: renglón {item.renglon} {item.nombre[:60]}")
                    if aplicar:
                        item.seguimiento, item.codigo_asignado = "dado_de_alta", codigo
                        item.estado_catalogo, item.codigos_catalogo = "ya_esta", codigo
                        registrar(item, DETALLE_OX.format(codigo=codigo, fecha=fecha))
            elif "Anatomía Patológica" in sol.servicio:
                for item in sol.items:
                    if item.seguimiento != "pendiente":
                        continue
                    print(f"  Anatomía Patológica → Alta pedida: renglón {item.renglon} {item.nombre[:60]}")
                    if aplicar:
                        item.seguimiento = "pedido"
                        registrar(item, DETALLE_AP)
        if aplicar:
            db.session.commit()
            print("Aplicado.")
        else:
            print("(solo muestra: agregar «aplicar» para hacerlo)")


if __name__ == "__main__":
    main(len(sys.argv) > 1 and sys.argv[1] == "aplicar")
