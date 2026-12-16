"""Registra en /admin/solicitudes-faltantes que los 5 artículos de Informática
(CAByS SDO-202600469520) ya están dados de alta, con su código.

Fuente: mail del Dpto. de Innovación y Estandarización (Subsecretaría de
Contrataciones y Gestión de Bienes), 16/12/2026, «Se han dado de alta los
bienes del formulario del asunto». Verificado el mismo día contra el Catálogo
WEB (los 5 códigos ya figuran, cada uno con su artículo).

Idempotente: lo que ya está «Dado de alta» no se toca.

Uso: python scripts/registrar_altas_informatica.py            (muestra qué haría)
     python scripts/registrar_altas_informatica.py aplicar    (lo hace)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.admin.solicitudes_faltantes import registrar  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import SolicitudFaltantes  # noqa: E402

SERVICIO = "Informática"
EXPEDIENTE = "SDO-202600469520"
# renglón → código asignado (como figura en el Catálogo WEB)
CODIGOS = {
    1: "19.1.78.5",    # FUENTE ATX 500W O SUPERIOR
    2: "19.1.79.4",    # COMBO ACTUALIZACION + MICRO + MOTHER + MEMORIA + GABINETE
    3: "12.2.99.2",    # CONECTOR VGA-HDMI
    4: "19.1.25.92",   # PC MINI CX INTEL I3 10110U + 8G + SSD 240GB
    5: "503.4.25.4",   # SERVICIO MENSUAL CM DIGITAL
}
DETALLE = ("Dado de alta con el código {codigo} (mail del Dpto. de Innovación y Estandarización, Subsecretaría "
           "de Contrataciones y Gestión de Bienes, 16/12/2026). Ya figura en el Catálogo WEB.")


def main(aplicar):
    app = create_app()
    with app.app_context():
        sol = SolicitudFaltantes.query.filter_by(servicio=SERVICIO, expediente=EXPEDIENTE).first()
        if not sol:
            print(f"No está cargada: {SERVICIO} ({EXPEDIENTE}). Correr antes scripts/marcar_altas_pedidas.py aplicar")
            sys.exit(1)
        for item in sol.items:
            codigo = CODIGOS.get(item.renglon)
            if not codigo:
                continue
            if item.seguimiento == "dado_de_alta":
                print(f"  ya estaba: renglón {item.renglon} {item.nombre[:50]} ({item.codigo_asignado})")
                continue
            print(f"  → Dado de alta {codigo}: renglón {item.renglon} {item.nombre[:50]}")
            if aplicar:
                item.seguimiento = "dado_de_alta"
                item.codigo_asignado = codigo
                item.estado_catalogo = "ya_esta"
                item.codigos_catalogo = codigo
                registrar(item, DETALLE.format(codigo=codigo))
        if aplicar:
            db.session.commit()
            print("Listo.")
        else:
            print("(prueba: no se cambió nada; para hacerlo, agregar «aplicar»)")


if __name__ == "__main__":
    main(len(sys.argv) > 1 and sys.argv[1] == "aplicar")
