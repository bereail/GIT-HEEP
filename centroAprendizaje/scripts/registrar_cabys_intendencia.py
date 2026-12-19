"""Intendencia en /admin/solicitudes-faltantes (19/12/2026): los 26 pedidos de alta
(`Intendencia_para_cargar_CAByS_18-12-2026.xlsx`) cargados en TIMBÓ en dos CAByS,
guardados como BORRADOR (sin enviar a firma):
  - SDO-202600490867: renglones 1 a 13 (limpieza, telas, costura)
  - SDO-202600492599: renglones 14 a 26 (matafuego, jardinería, autofregadora, servicios)
Ninguno estaba en el Catálogo WEB del 19/12/2026. Quedan en «Cargado en TIMBÓ (borrador)»;
cuando se envíen, pasar a «Alta pedida».

Idempotente. Uso: python scripts/registrar_cabys_intendencia.py [aplicar]
"""
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.admin.solicitudes_faltantes import crear_solicitud, registrar  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import SolicitudFaltantes  # noqa: E402

SERVICIO = "Intendencia"
CATALOGO = "Catálogo WEB del 19/12/2026"
DETALLE = "Cargado en TIMBÓ en el CAByS {sdo}, guardado como borrador (sin enviar a firma)."

# (especie, familia, elemento, nombre, objeto del gasto); elemento vacío = elemento nuevo
FILAS = [
    ("13", "1", "", "ARMAZON / BASTIDOR PARA MOPA BARREDORA", "2.9.1.0"),
    ("13", "1", "", "REPUESTO PARA MOPA BARREDORA", "2.9.1.0"),
    ("13", "1", "", "MOPA HUMEDA (MECHUDO) SIN CABO", "2.9.1.0"),
    ("13", "1", "", "SOPAPA DESTAPADORA DE GOMA", "2.9.1.0"),
    ("13", "1", "49", "PAÑO DE MICROFIBRA PARA LIMPIEZA", "2.9.1.0"),
    ("13", "1", "6", "BALDE DOBLE CON ESCURRIDOR Y CARRO", "2.9.1.0"),
    ("6", "1", "24", "TELA MILUSOS", "2.2.1.0"),
    ("6", "1", "", "TELA FISELINA", "2.2.1.0"),
    ("6", "1", "", "TELA TUL", "2.2.1.0"),
    ("6", "1", "", "TELA IMPERMEABLE TIPO SILVER", "2.2.1.0"),
    ("6", "1", "", "VELLON SILICONADO", "2.2.1.0"),
    ("8", "1", "1", "HILO DE POLIESTER EN CONO", "2.2.1.0"),
    ("8", "1", "", "CORTAHILACHAS (DESCOSEDOR)", "2.9.9.2"),
    ("4", "2", "", "MANOMETRO PARA MATAFUEGO", "2.9.6.0"),
    ("22", "20", "19", "CABEZAL DE CORTE PARA MOTOGUADAÑA", "2.9.6.0"),
    ("22", "20", "19", "CAJA DE ENGRANAJES PARA DESMALEZADORA", "2.9.6.0"),
    ("22", "20", "19", "CARRETEL PARA DESMALEZADORA", "2.9.6.0"),
    ("22", "20", "19", "CUCHILLA DE CORTE PARA DESMALEZADORA DE MANO", "2.9.6.0"),
    ("22", "21", "", "CADENA PARA MOTOSIERRA", "2.9.6.0"),
    ("22", "1", "19", "TIJERA DE PODAR EN ALTURA EXTENSIBLE", "2.7.5.0"),
    ("60", "1", "", "AUTOFREGADORA DE PISOS ELECTRICA", "4.3.9.0"),
    ("60", "1", "", "REPUESTO PARA AUTOFREGADORA DE PISOS", "2.9.6.0"),
    ("502", "3", "", "MANTENIMIENTO Y REPARACION DE MAQUINAS DE COSER", "3.3.3.0"),
    ("502", "3", "", "MANTENIMIENTO Y REPARACION DE AUTOFREGADORA DE PISOS", "3.3.3.0"),
    ("502", "3", "52", "REPARACION DE TRACTOR CORTACESPED", "3.3.3.0"),
    ("502", "2", "", "VERIFICACION TECNICA VEHICULAR (VTV)", "3.3.2.0"),
]
DOCUMENTOS = [("SDO-202600490867", FILAS[:13]), ("SDO-202600492599", FILAS[13:])]


def main(aplicar):
    app = create_app()
    with app.app_context():
        for sdo, filas in DOCUMENTOS:
            sol = SolicitudFaltantes.query.filter_by(servicio=SERVICIO, expediente=sdo).first()
            if sol:
                print(f"{SERVICIO} {sdo}: ya estaba cargada ({len(sol.items)} renglones)")
                continue
            print(f"{SERVICIO} {sdo}: se carga con {len(filas)} renglones")
            for f in filas:
                print(f"  {f[0]}.{f[1]}{'.' + f[2] if f[2] else ''}  {f[3]}")
            if not aplicar:
                continue
            datos = [{"especie": e, "familia": fa, "elemento": el, "nombre": n, "clasificador": c}
                     for e, fa, el, n, c in filas]
            sol = crear_solicitud(SERVICIO, sdo, date(2026, 12, 19), f"CAByS {sdo} (borrador)", datos, {},
                                  catalogo=CATALOGO)
            db.session.flush()
            for item in sol.items:
                item.seguimiento = "cargado"
                registrar(item, DETALLE.format(sdo=sdo))
        if aplicar:
            db.session.commit()
            print("Aplicado.")
        else:
            print("(solo muestra: agregar «aplicar» para hacerlo)")


if __name__ == "__main__":
    main(len(sys.argv) > 1 and sys.argv[1] == "aplicar")
