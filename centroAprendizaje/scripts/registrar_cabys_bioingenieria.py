"""Bioingeniería en /admin/solicitudes-faltantes (24/12/2026): los 36 pedidos de alta
(`Bioingenieria_para_cargar_CAByS_24-12-2026.xlsx`) cargados en TIMBÓ en dos CAByS y enviados a firma
por la usuaria el mismo día:
  - SDO-202600503788: renglones 1 a 18
  - SDO-202600503790: renglones 19 a 36 (el 36, DOSIMETRIA, es de Consejo/Dirección/DX/Electricidad)
Ninguno estaba en el Catálogo WEB del 24/12/2026. Quedan en «Alta pedida»: el control diario del
catálogo los vigila. El código del hospital (Cód. externo) va en la nota, no en el nombre, para que la
comparación con el catálogo use solo las palabras del artículo.

Idempotente. Uso: python scripts/registrar_cabys_bioingenieria.py [aplicar]
"""
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.admin.solicitudes_faltantes import crear_solicitud, registrar  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import SolicitudFaltantes  # noqa: E402

SERVICIO = "Bioingeniería"
CATALOGO = "Catálogo WEB del 24/12/2026"
DETALLE = "Cargado en TIMBÓ en el CAByS {sdo} y enviado a firma el 24/12/2026."

# (especie, familia, elemento, nombre, objeto del gasto, códigos del hospital); elemento vacío = elemento nuevo
FILAS = [
    ("38", "1", "69", "FUENTE SWITCHING PARA LAMPARA SCIALITICA", "2.9.6.0", "11781, 11782, 8535"),
    ("38", "1", "313", "SENSOR DE TEMPERATURA REUTILIZABLE PARA INCUBADORA PC 305", "2.9.5.0", "8910, 13534, 4588"),
    ("38", "17", "3", "SENSOR DE FLUJO REUTILIZABLE Y AUTOCLAVABLE PARA RESPIRADOR DE ALTA FRECUENCIA SLE", "2.9.5.0", "15468, 13116"),
    ("38", "1", "123", "PINZA DE AGARRE FENESTRADA DESMONTABLE", "4.3.3.0", "22785, 22786"),
    ("38", "1", "484", "TROCAR DE LAPAROSCOPIA", "2.9.5.0", "17905, 8671, 22309"),
    ("38", "6", "70", "AGUJA DE VERESS", "2.9.5.0", "9627, 22308"),
    ("38", "9", "81", "BOBINA PLANA PARA MAGNETOTERAPIA", "2.9.6.0", "23097"),
    ("38", "1", "484", "BOLSA DE GOMITAS PARA TROCAR", "2.9.5.0", "7299, 13024"),
    ("38", "1", "135", "BRAZAL NIBP", "2.9.5.0", "22878, 22879"),
    ("38", "1", "", "CABLE APTO HUMIDIFICADO", "2.9.5.0", "22490"),
    ("38", "1", "40", "CABLE PACIENTE PARA ELECTROCARDIOGRAFO", "2.9.5.0", "11054, 11055, 12768"),
    ("38", "1", "78", "CABLE MONOPOLAR PARA LAPAROSCOPIA", "2.9.5.0", "22305, 18778"),
    ("38", "19", "", "CARTUCHO DE CARBON ACTIVADO", "2.9.6.0", "15670"),
    ("38", "4", "30", "CASSETTE PARA IMPRESORA DE AUTOCLAVE", "2.9.6.0", "7626"),
    ("38", "1", "217", "CANULA DE ASPIRACION/IRRIGACION PARA LAPAROSCOPIA", "4.3.3.0", "17904"),
    ("38", "5", "", "DISPARADOR A DISTANCIA PARA EQUIPO DE RAYOS X", "2.9.6.0", "22734, 9379"),
    ("38", "1", "78", "ELECTRODO HOOK PARA LAPAROSCOPIA", "2.9.5.0", "22304, 10081"),
    ("38", "1", "", "EMPUJA NUDOS DE 5 MM PARA LAPAROSCOPIA", "4.3.3.0", "10087, 18457"),
    ("38", "1", "", "REPUESTO DE ELECTRONICA PARA EQUIPAMIENTO MEDICO", "2.9.6.0", ""),
    ("38", "1", "438", "GARRAFA DE GAS PARA CALIBRACION DE MONITOR", "2.9.5.0", "21973, 21939"),
    ("38", "1", "", "GENERADOR DE ALTO FLUJO", "4.3.3.0", "16397"),
    ("38", "1", "123", "GRASPING DELICADO DESMONTABLE PARA LAPAROSCOPIA", "4.3.3.0", "18472, 18452"),
    ("38", "17", "", "HALO DE ACRILICO", "4.3.3.0", "10657, 11367, 11369"),
    ("38", "1", "28", "HUMIDIFICADOR ACTIVO PARA RESPIRADOR", "4.3.3.0", "14888"),
    ("38", "8", "17", "OFTALMOSCOPIO A LED", "4.3.3.0", "22854"),
    ("38", "1", "", "REPUESTO PARA ENDOSCOPIO", "2.9.6.0", ""),
    ("38", "1", "484", "REDUCTOR DE TROCAR", "2.9.5.0", "10088, 22787"),
    ("502", "3", "", "REPARACION BTR", "3.3.3.0", "8413"),
    ("38", "5", "", "COLIMADOR PARA EQUIPO DE RAYOS X", "2.9.6.0", ""),
    ("38", "1", "390", "RESMA DE PAPEL PARA EQUIPAMIENTO MEDICO", "2.3.1.0", "6712, 23367"),
    ("38", "5", "2", "CHASIS DIGITAL PARA RAYOS X", "4.3.3.0", "19325, 19326"),
    ("38", "1", "390", "CAJA DE ROLLOS DE PAPEL PARA ELECTROCARDIOGRAFO", "2.3.1.0", "19290"),
    ("38", "1", "313", "REPUESTO PARA INCUBADORA", "2.9.6.0",
     "8912, 4827, 12805, 13241, 11342, 10938, 11339, 11341, 11928, 4848, 21327, 8872, 6717, 11340, 8913, 8914, 8873"),
    ("38", "4", "30", "REPUESTO PARA AUTOCLAVE", "2.9.6.0", "7632, 7630, 9367"),
    ("38", "1", "123", "PINZA DE AGARRE", "4.3.3.0", "10082, 10083, 22306, 22307, 21972, 22710"),
    ("503", "6", "", "DOSIMETRIA", "3.4.9.99", "7201"),
]
DOCUMENTOS = [("SDO-202600503788", 1, FILAS[:18]), ("SDO-202600503790", 19, FILAS[18:])]


def main(aplicar):
    app = create_app()
    with app.app_context():
        for sdo, desde, filas in DOCUMENTOS:
            sol = SolicitudFaltantes.query.filter_by(servicio=SERVICIO, expediente=sdo).first()
            if sol:
                print(f"{SERVICIO} {sdo}: ya estaba cargada ({len(sol.items)} renglones)")
                continue
            print(f"{SERVICIO} {sdo}: se carga con {len(filas)} renglones")
            for i, f in enumerate(filas, desde):
                print(f"  {i:2} {f[0]}.{f[1]}{'.' + f[2] if f[2] else ''}  {f[3]}")
            if not aplicar:
                continue
            datos = [{"renglon": i, "especie": e, "familia": fa, "elemento": el, "nombre": n, "clasificador": c}
                     for i, (e, fa, el, n, c, _) in enumerate(filas, desde)]
            sol = crear_solicitud(SERVICIO, sdo, date(2026, 12, 24), f"CAByS {sdo}", datos, {}, catalogo=CATALOGO)
            db.session.flush()
            for item, f in zip(sol.items, filas):
                item.seguimiento = "pedido"
                item.nota = f"Cód. externo: {f[5]}" if f[5] else "Genérico: agrupa varios artículos de la bodega (sin código del hospital)."
                registrar(item, DETALLE.format(sdo=sdo))
        if aplicar:
            db.session.commit()
            print("Aplicado.")
        else:
            print("(solo muestra: agregar «aplicar» para hacerlo)")


if __name__ == "__main__":
    main(len(sys.argv) > 1 and sys.argv[1] == "aplicar")
