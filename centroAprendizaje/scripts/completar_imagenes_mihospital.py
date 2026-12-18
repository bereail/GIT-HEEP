"""Completa con imágenes reales los bloques "step" que tenían image: null en
content_mihospital.json, a partir del relevamiento del 18/12/2026 en miHospitalDocumentacion/.

Idempotente: si ya tiene la imagen asignada, no vuelve a tocarlo. Uso:
    python scripts/completar_imagenes_mihospital.py
"""
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVO = os.path.join(RAIZ, "scripts", "content_mihospital.json")

# (id de la lección, number del step) -> (image, alt, caption)
COMPLETAR = {
    ("altas-del-dia", 1): (
        "altas-del-dia.jpg",
        "Pantalla Altas del día con el filtro de fecha y la tabla vacía",
        "Altas del día",
    ),
    ("turnos-efector", 1): (
        "turnos-efector.jpg",
        "Turnos del Efector con buscador y la leyenda de estados de presentismo",
        "Turnos del Efector",
    ),
    ("profesionales-y-agenda", 1): (
        "profesionales-efector.jpg",
        "Listado de Profesionales del Efector con Nombre, Matrícula y Especialidad",
        "Profesionales del Efector",
    ),
    ("profesionales-y-agenda", 2): (
        "consultorios-efector.jpg",
        "Consultorios del Efector con Especialidad, Profesional, Día y Horario",
        "Consultorios del Efector",
    ),
    ("tablero-inicio", 1): (
        "tablero-inicio.jpg",
        "Tablero de inicio de Internaciones con Internaciones Pendientes y Ocupación total de Camas",
        "Tablero de inicio de Internaciones",
    ),
    ("listados-internaciones-diagnosticos", 1): (
        "listado-internaciones.jpg",
        "Listado de Internaciones con Ingreso, Sala, Habitación, Documento, Nombre y Diagnóstico",
        "Listado de Internaciones",
    ),
    ("listados-internaciones-diagnosticos", 2): (
        "listado-diagnosticos.jpg",
        "Listado de Diagnósticos con Tipo de Diagnóstico, Sala, Nombre y Edad",
        "Listado de Diagnósticos",
    ),
    ("nomencladores", 1): (
        "nomenclador-cie10.jpg",
        "Nomenclador CIE-10, resultado real de buscar diabetes",
        "Nomenclador CIE-10",
    ),
    ("lista-espera-turno", 1): (
        "lista-espera.jpg",
        "Cirugías en Lista de Espera con las pestañas Quirófanos Centrales y Quirófanos Hosp Día",
        "Lista de Espera de Cirugías",
    ),
    ("acceder-red-salud", 1): (
        "accesos-externos.jpg",
        "Pantalla de Inicio con la tarjeta Accesos Externos y el botón Red Provincial de Salud",
        "Accesos Externos",
    ),
}


def recorrer_bloques(nodo):
    if isinstance(nodo, dict):
        if "lessons" in nodo:
            for leccion in nodo["lessons"]:
                yield leccion
        for v in nodo.values():
            yield from recorrer_bloques(v)
    elif isinstance(nodo, list):
        for item in nodo:
            yield from recorrer_bloques(item)


def main():
    with open(ARCHIVO, encoding="utf-8") as f:
        data = json.load(f)

    tocados = set()
    for leccion in recorrer_bloques(data):
        if not isinstance(leccion, dict) or "id" not in leccion or "blocks" not in leccion:
            continue
        for bloque in leccion["blocks"]:
            if bloque.get("type") != "step":
                continue
            clave = (leccion["id"], bloque.get("number"))
            if clave in COMPLETAR:
                image, alt, caption = COMPLETAR[clave]
                if bloque.get("image") == image:
                    continue
                bloque["image"] = image
                bloque["alt"] = alt
                bloque["caption"] = caption
                tocados.add(clave)

    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"Actualizados: {len(tocados)} de {len(COMPLETAR)}")
    faltantes = set(COMPLETAR) - tocados
    if faltantes:
        print("No encontrados (revisar ids/number):", faltantes)


if __name__ == "__main__":
    main()
