"""Intendencia: los 2 CAByS (SDO-202600490867 y SDO-202600492599) se enviaron a firma el 19/12/2026
(firma conjunta Vanesa Seguezzo) → los 26 renglones pasan de «Cargado en TIMBÓ (borrador)» a «Alta pedida»,
y el control diario del catálogo los vigila.

Idempotente. Uso: python scripts/marcar_cabys_intendencia_enviado.py [aplicar]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.admin.solicitudes_faltantes import registrar  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import SolicitudFaltantes  # noqa: E402

SDOS = ("SDO-202600490867", "SDO-202600492599")
DETALLE = "CAByS {sdo} enviado a firma el 19/12/2026 (estado «Firmar Documento Oficial»)."


def main(aplicar):
    app = create_app()
    with app.app_context():
        for sdo in SDOS:
            sol = SolicitudFaltantes.query.filter_by(servicio="Intendencia", expediente=sdo).first()
            if not sol:
                print(f"No está cargada: {sdo} (correr antes registrar_cabys_intendencia.py)")
                continue
            for item in sol.items:
                if item.seguimiento != "cargado":
                    continue
                print(f"  {sdo} → Alta pedida: renglón {item.renglon} {item.nombre[:60]}")
                if aplicar:
                    item.seguimiento = "pedido"
                    registrar(item, DETALLE.format(sdo=sdo))
        if aplicar:
            db.session.commit()
            print("Aplicado.")
        else:
            print("(solo muestra: agregar «aplicar» para hacerlo)")


if __name__ == "__main__":
    main(len(sys.argv) > 1 and sys.argv[1] == "aplicar")
