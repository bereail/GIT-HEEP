"""Suma 3 aportes puntuales del taller de TIMBÓ Compras del 16/12/2026
(ver timboDocumentacion/circuito_compras/TALLER_TIMBO_COMPRAS_16-12-2026.md)
a lecciones ya existentes de content_timbo_compras.json, sin tocar lo demás.

Idempotente (busca una marca en el texto antes de insertar). Uso:
    python scripts/sumar_aportes_taller_timbo_compras.py
"""
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVO = os.path.join(RAIZ, "scripts", "content_timbo_compras.json")

MARCA = "taller del 16/12/2026"


def encontrar_leccion(data, slug):
    def recorrer(nodo):
        if isinstance(nodo, dict):
            if nodo.get("slug") == slug and "bloques" in nodo:
                return nodo
            for v in nodo.values():
                r = recorrer(v)
                if r:
                    return r
        elif isinstance(nodo, list):
            for item in nodo:
                r = recorrer(item)
                if r:
                    return r
        return None

    return recorrer(data)


def ya_tiene_marca(leccion):
    return any(MARCA in json.dumps(b, ensure_ascii=False) for b in leccion["bloques"])


def insertar_despues_de(leccion, condicion, nuevo_bloque):
    for i, b in enumerate(leccion["bloques"]):
        if condicion(b):
            leccion["bloques"].insert(i + 1, nuevo_bloque)
            return True
    return False


def main():
    with open(ARCHIVO, encoding="utf-8") as f:
        data = json.load(f)

    cambios = []

    # 1) "En estado Publicado": la publicación en TIMBÓ no reemplaza al Boletín Oficial.
    l1 = encontrar_leccion(data, None)  # placeholder, se busca por título más abajo
    leccion1 = None

    def buscar_por_titulo(nodo, titulo):
        if isinstance(nodo, dict):
            if nodo.get("titulo") == titulo and "bloques" in nodo:
                return nodo
            for v in nodo.values():
                r = buscar_por_titulo(v, titulo)
                if r:
                    return r
        elif isinstance(nodo, list):
            for item in nodo:
                r = buscar_por_titulo(item, titulo)
                if r:
                    return r
        return None

    leccion1 = buscar_por_titulo(data, "Gestor: mientras la compra está publicada")
    if leccion1 and not ya_tiene_marca(leccion1):
        ok = insertar_despues_de(
            leccion1,
            lambda b: b.get("type") == "step" and b.get("number") == 1,
            {
                "type": "warning",
                "text": (
                    "Publicar el pliego en TIMBÓ no reemplaza las publicaciones legales tradicionales: "
                    "TIMBÓ y el Boletín Oficial / el portal de la provincia son sistemas separados, sin "
                    "comunicación automática entre sí (confirmado en el taller del 16/12/2026). Seguí "
                    "publicando en Boletín Oficial, diarios y portal como siempre, y subí esa constancia "
                    "al expediente electrónico como respaldo."
                ),
            },
        )
        cambios.append(("En estado Publicado", ok))

    # 2) Subsanar/mejorar/aclarar (lado proveedor): plazo real (72 hs) y la garantía no se subsana.
    leccion2 = buscar_por_titulo(data, "Subsanar, mejorar precio o aclarar")
    if leccion2 and not ya_tiene_marca(leccion2):
        ok = insertar_despues_de(
            leccion2,
            lambda b: b.get("type") == "warning"
            and "descartado" in b.get("text", ""),
            {
                "type": "tip",
                "text": (
                    "Ejemplo real compartido en el taller del 16/12/2026: el plazo para subsanar suele "
                    "rondar las 72 horas (varía según lo que fije cada pedido). Si es la garantía la que "
                    "está mal constituida, no se puede subsanar — directamente cae la oferta."
                ),
            },
        )
        cambios.append(("Subsanar, mejorar precio o aclarar", ok))

    # 3) Después de adjudicar (Gestor): el OPIC y el orden correcto de los pasos.
    leccion3 = buscar_por_titulo(data, "Después de adjudicar: portal, recepción y pago")
    if leccion3 and not ya_tiene_marca(leccion3):
        ok = insertar_despues_de(
            leccion3,
            lambda b: b.get("type") == "step" and b.get("number") == 1,
            {
                "type": "tip",
                "text": (
                    "La Orden de Provisión se arma por fuera de TIMBÓ (con el sistema interno del hospital) "
                    "y se carga en el expediente electrónico como documento oficial IMPORTADO con firma "
                    "conjunta — ahí se lo suele llamar “OPIC”. Orden correcto de los pasos (aclarado en "
                    "el taller del 16/12/2026, porque generó dudas reales): primero el decisorio que adjudica, "
                    "DESPUÉS correr vista al Tribunal de Cuentas sobre ese decisorio, y RECIÉN DESPUÉS "
                    "incorporar la Orden de Provisión (OPIC) al expediente."
                ),
            },
        )
        cambios.append(("Después de adjudicar: portal, recepción y pago", ok))

    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

    for titulo, ok in cambios:
        print(f"{'OK' if ok else 'NO INSERTADO (revisar condicion)'}: {titulo}")
    if not cambios:
        print("Nada para hacer (ya estaba todo sumado, o no se encontraron las lecciones).")


if __name__ == "__main__":
    main()
