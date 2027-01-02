"""Bioingeniería en /admin/solicitudes-faltantes (28/12/2026): los 2 CAByS del 24/12
(SDO-202600503788 y SDO-202600503790) fueron RECHAZADOS (los consideraron equipamiento/proyectos
médicos). Se pidió lo mismo por mail el 28/12 con la Solicitud de Artículos Faltantes del Nomenclador:
35 renglones = las 35 familias de Bioingeniería (los de los CAByS menos DOSIMETRIA, cód. 7201, que es
de Consejo/Dirección/DX).

Hace dos cosas:
  1. Pasa a «Rechazado» los renglones de los 2 CAByS.
  2. Carga la solicitud por mail con los 35 renglones en «Alta pedida», chequeados contra la última
     copia del Catálogo WEB (el control diario los vigila).

Idempotente. Uso: python scripts/registrar_mail_bioingenieria.py [aplicar]
"""
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.admin.solicitudes_faltantes import chequeo_automatico, crear_solicitud, registrar  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import SolicitudFaltantes  # noqa: E402
from registrar_cabys_bioingenieria import DOCUMENTOS, FILAS, SERVICIO  # noqa: E402

EXPEDIENTE = "Mail 28/12/2026"
ARCHIVO = "Solicitud_Articulos_Faltantes_Bioingenieria_28-12-2026.xlsx"
RECHAZO = "CAByS rechazado el 28/12/2026 (equipamiento/proyectos médicos, no Alta de bienes). Se pidió por mail."
DETALLE = "Pedido por mail el 28/12/2026 (Solicitud de Artículos Faltantes del Nomenclador)."
FILAS_MAIL = [f for f in FILAS if f[3] != "DOSIMETRIA"]


def main(aplicar):
    app = create_app()
    with app.app_context():
        for sdo, _, _ in DOCUMENTOS:
            sol = SolicitudFaltantes.query.filter_by(servicio=SERVICIO, expediente=sdo).first()
            if not sol:
                print(f"{sdo}: no está cargado (correr antes registrar_cabys_bioingenieria.py)")
                continue
            a_cambiar = [i for i in sol.items if i.seguimiento != "rechazado"]
            print(f"{sdo}: {len(a_cambiar)} renglones pasan a «Rechazado»")
            if aplicar:
                for i in a_cambiar:
                    i.seguimiento = "rechazado"
                    registrar(i, RECHAZO)

        if SolicitudFaltantes.query.filter_by(servicio=SERVICIO, expediente=EXPEDIENTE).first():
            print(f"{EXPEDIENTE}: ya estaba cargada")
        else:
            veredictos, catalogo = chequeo_automatico([f[3] for f in FILAS_MAIL])
            estados = [veredictos.get(f[3], ("no_esta",))[0] for f in FILAS_MAIL]
            print(f"{EXPEDIENTE}: se carga con {len(FILAS_MAIL)} renglones, chequeados con {catalogo or 'NINGÚN catálogo'}"
                  f" → revisar {estados.count('revisar')}, no está {estados.count('no_esta')}")
            if aplicar:
                datos = [{"renglon": n, "especie": e, "familia": fa, "elemento": el, "nombre": nom, "clasificador": c}
                         for n, (e, fa, el, nom, c, _) in enumerate(FILAS_MAIL, 1)]
                sol = crear_solicitud(SERVICIO, EXPEDIENTE, date(2026, 12, 28), ARCHIVO, datos, veredictos,
                                      catalogo=catalogo)
                db.session.flush()
                for item, f in zip(sol.items, FILAS_MAIL):
                    item.seguimiento = "pedido"
                    cod = f"Cód. externo: {f[5]}" if f[5] else "Genérico: agrupa varios artículos de la bodega."
                    item.nota = f"{cod} {item.nota}".strip()
                    registrar(item, DETALLE)
        if aplicar:
            db.session.commit()
            print("Aplicado.")
        else:
            print("(solo muestra: agregar «aplicar» para hacerlo)")


if __name__ == "__main__":
    main(len(sys.argv) > 1 and sys.argv[1] == "aplicar")
