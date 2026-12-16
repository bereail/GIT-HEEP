"""Frena la publicación si el contenido muestra datos de personas.

Regla de la usuaria (16/12/2026): en el Centro de Aprendizaje nunca se ven
datos de personas (pacientes, agentes): DNI, H.C., CUIL, legajo, etc. Este
control busca esos números en los textos que se publican (contenido de los
temas, recursos, plantillas y situaciones de los chats). Las capturas no se
pueden revisar solas: los datos se tapan en scripts/capturas/ (ver TAPAR).

Uso: python scripts/revisar_datos_personales.py   (sale con 1 si encuentra algo)
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ARCHIVOS = [
    *RAIZ.glob("scripts/content_*.json"),
    RAIZ / "scripts" / "importar_faq_chats.py",
    *RAIZ.glob("app/recursos/*.json"),
    *RAIZ.glob("app/templates/**/*.html"),
]
# Un número de 6 o más cifras justo después de DNI, H.C., CUIL, legajo, etc.
DATO = re.compile(
    r"(?i)\b(dni|d\.n\.i\.?|documento|h\.\s?c\.?|hc|historia cl[ií]nica|cuil|cuit|legajo|afiliado)"
    r"\s*(n[°ºro.]*\s*)?[:#\-]?\s*(\d[\d.\-]{4,}\d)"
)


def buscar():
    hallazgos = []
    for archivo in ARCHIVOS:
        texto = archivo.read_text(encoding="utf-8")
        for m in DATO.finditer(texto):
            linea = texto.count("\n", 0, m.start()) + 1
            hallazgos.append(f"{archivo.relative_to(RAIZ)}:{linea}: «{m.group(0)}»")
    return hallazgos


if __name__ == "__main__":
    encontrados = buscar()
    for h in encontrados:
        print(h)
    print(f"Datos personales: {len(encontrados)} encontrados" if encontrados else "Datos personales: ninguno")
    sys.exit(1 if encontrados else 0)
