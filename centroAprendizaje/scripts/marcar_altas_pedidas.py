"""Marca en /admin/solicitudes-faltantes como «Alta pedida» lo que ya se pidió
y aprobó por expediente oficial pero todavía no figura en el Catálogo WEB
(15/12/2026): el BPAP del Servicio de Oxígeno (OP 1091) y los 5 artículos de
Informática del CAByS SDO-202600469520. Informática no estaba en la tabla: se
carga acá. Desde ese momento el control diario del catálogo
(`actualizar_catalogo.py` → `buscar_altas`) los busca cada mañana entre los
ítems nuevos y avisa por mail si aparecen.

Idempotente: lo que ya está en «Alta pedida» o «Dado de alta» no se toca.

Uso: python scripts/marcar_altas_pedidas.py            (muestra qué haría)
     python scripts/marcar_altas_pedidas.py aplicar    (lo hace)
"""
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.admin.solicitudes_faltantes import crear_solicitud, registrar  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import SolicitudFaltantes  # noqa: E402

DETALLE = "Alta pedida y aprobada por expediente oficial ({exp}); todavía no figura en el Catálogo WEB."

# (servicio contiene, expediente, renglones a marcar)
OXIGENO = ("Servicio de Oxígeno", "968/2026 · OP 1091", [1])

INFORMATICA_SERVICIO = "Informática"
INFORMATICA_EXPEDIENTE = "SDO-202600469520"
INFORMATICA = [
    {"nombre": "FUENTE ATX 500W O SUPERIOR", "art_desc": "19024", "especie": "19", "familia": "1",
     "elemento": "78", "clasificador": "2.9.3.0"},
    {"nombre": "COMBO ACTUALIZACION + MICRO + MOTHER + MEMORIA + GABINETE", "art_desc": "19681", "especie": "19",
     "familia": "1", "elemento": "79", "clasificador": "4.3.6.0"},
    {"nombre": "CONECTOR VGA-HDMI", "art_desc": "18649", "especie": "12", "familia": "2", "elemento": "99",
     "clasificador": "2.9.9.2"},
    {"nombre": "PC MINI CX INTEL I3 10110U + 8G + SSD 240GB", "art_desc": "21428", "especie": "19", "familia": "1",
     "elemento": "25", "clasificador": "4.3.6.0"},
    {"nombre": "SERVICIO MENSUAL CM DIGITAL", "art_desc": "22285", "especie": "503", "familia": "4",
     "elemento": "25", "clasificador": "3.4.6.0"},
]


def _marcar(item, expediente, aplicar):
    if item.seguimiento in ("pedido", "dado_de_alta"):
        print(f"  ya estaba ({item.seguimiento}): renglón {item.renglon} {item.nombre[:60]}")
        return
    print(f"  → Alta pedida: renglón {item.renglon} {item.nombre[:60]}")
    if aplicar:
        item.seguimiento = "pedido"
        registrar(item, DETALLE.format(exp=expediente))


def main(aplicar):
    app = create_app()
    with app.app_context():
        servicio, expediente, renglones = OXIGENO
        sol = SolicitudFaltantes.query.filter(SolicitudFaltantes.servicio.contains(servicio),
                                              SolicitudFaltantes.expediente == expediente).first()
        if not sol:
            print(f"No está cargada: {servicio} ({expediente})")
        else:
            print(sol.servicio)
            for item in sol.items:
                if item.renglon in renglones:
                    _marcar(item, "alta CAByS del BPAP", aplicar)

        sol = SolicitudFaltantes.query.filter_by(servicio=INFORMATICA_SERVICIO,
                                                 expediente=INFORMATICA_EXPEDIENTE).first()
        if not sol:
            print(f"Se carga: {INFORMATICA_SERVICIO} ({INFORMATICA_EXPEDIENTE}, {len(INFORMATICA)} renglones)")
            if aplicar:
                sol = crear_solicitud(INFORMATICA_SERVICIO, INFORMATICA_EXPEDIENTE, date(2026, 12, 10),
                                      "CAByS SDO-202600469520", INFORMATICA, {})
                db.session.flush()
        if sol:
            print(sol.servicio)
            for item in sol.items:
                _marcar(item, INFORMATICA_EXPEDIENTE, aplicar)

        if aplicar:
            db.session.commit()
            print("Listo.")
        else:
            print("(prueba: no se cambió nada; para hacerlo, agregar «aplicar»)")


if __name__ == "__main__":
    main(len(sys.argv) > 1 and sys.argv[1] == "aplicar")
