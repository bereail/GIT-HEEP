"""Oxígeno OP 1091: CPAP (Rg.2) y tubo de oxígeno (Rg.3) ya tenían código en el Catálogo WEB desde el 14/12/2026
(501.2.35.1 y 501.2.28.1, rechequeados el 19/12) pero seguían «Pendiente» → «Usa código existente».

Idempotente. Uso: python scripts/marcar_oxigeno_existentes.py [aplicar]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.admin.solicitudes_faltantes import registrar  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import SolicitudFaltantes  # noqa: E402

CODIGOS = {2: "501.2.35.1", 3: "501.2.28.1"}  # renglón de la OP 1091 → código existente
DETALLE = "Usa el código existente {codigo} (en el Catálogo WEB desde el 14/12/2026, rechequeado el 19/12/2026)."


def main(aplicar):
    app = create_app()
    with app.app_context():
        sol = SolicitudFaltantes.query.filter(SolicitudFaltantes.servicio.contains("Oxígeno"),
                                              SolicitudFaltantes.expediente.contains("OP 1091")).first()
        for item in sol.items if sol else []:
            codigo = CODIGOS.get(item.renglon)
            if not codigo or item.seguimiento != "pendiente":
                continue
            print(f"  → Usa código existente {codigo}: renglón {item.renglon} {item.nombre[:60]}")
            if aplicar:
                item.seguimiento, item.codigo_asignado = "usar_existente", codigo
                registrar(item, DETALLE.format(codigo=codigo))
        if aplicar:
            db.session.commit()
            print("Aplicado.")
        else:
            print("(solo muestra: agregar «aplicar» para hacerlo)")


if __name__ == "__main__":
    main(len(sys.argv) > 1 and sys.argv[1] == "aplicar")
