"""Reordena la clasificación de Intendencia (ver scripts/datos_altas_intendencia.py) por
estado en vez de por grilla de carga, agrupando los artículos parecidos entre sí:

  1. QUEDARON AFUERA        — «no es nuestro servicio», huérfanos (90)
  2. PRESENTAN DUDAS        — a confirmar antes de enviar (11)
  3. YA ESTÁN               — no necesitan alta, usan un código existente (65)
  4. HAY QUE PEDIR EL ALTA  — no existen en el catálogo (26 pedidos, cubren 35)

Uso: python scripts/armar_planilla_intendencia_estados.py <catalogo.csv> <salida.xlsx>
"""
import os
import sys

import openpyxl

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.datos_altas_intendencia import (  # noqa: E402
    ALTAS, GRUPOS_AFUERA, REVISAR_FIJO, USAR, cargar, fila_fuera_dinamica, fuera_sin_dueno, hoja, nombre_rubro,
    nombre_sub, validar, validar_grupos_afuera,
)

CATALOGO, SALIDA = sys.argv[1], sys.argv[2]
cat, elementos, d, por_n = cargar(CATALOGO)
validar(cat, elementos)
validar_grupos_afuera()

# ---------------------------------------------------------------- 1. quedaron afuera, agrupados por parecido
fuera = fuera_sin_dueno(d)

filas_afuera, col_afuera = [], []
for nombre_grupo, ns in GRUPOS_AFUERA:
    for j, n in enumerate(ns):
        filas_afuera.append([nombre_grupo if j == 0 else "", n, fuera[n - 1]])
        col_afuera.append("rojo")

# ---------------------------------------------------------------- 2. presentan dudas
filas_dudas = [fila_fuera_dinamica(fuera, "1. QUEDARON AFUERA")] + REVISAR_FIJO
col_dudas = ["rojo"] + ["amarillo"] * (len(filas_dudas) - 1)

# ---------------------------------------------------------------- 3. ya están, agrupadas por código del Catálogo WEB
por_codigo = {}
for n, (cod, esp, nota) in USAR.items():
    por_codigo.setdefault(cod, []).append((n, esp, nota))
# Grupos más grandes primero; dentro de cada uno, en el orden original de la planilla.
grupos_cod = sorted(por_codigo.items(), key=lambda kv: (-len(kv[1]), kv[0]))

filas_estan, col_estan = [], []
for cod, items in grupos_cod:
    r = cat[cod]
    nombre_grupo = f"{cod} — {r[3]} / {r[6]}"
    for j, (n, esp, nota) in enumerate(sorted(items)):
        f = por_n[n]
        filas_estan.append([nombre_grupo if j == 0 else "", f[12], f[4], esp, nota])
        col_estan.append("verde")

# ---------------------------------------------------------------- 4. hay que pedir el alta (ya viene agrupado)
filas_pedir, col_pedir = [], []
for i, (ru, sub, ele, item, obj, unidad, ns) in enumerate(ALTAS, 1):
    cubre = " | ".join(por_n[n][4] for n in ns)
    inciso, ppal, parc, subp = obj.split(".")
    nuevo = ele.startswith("NUEVO")
    filas_pedir.append([i, nombre_rubro(cat, ru), nombre_sub(cat, sub), ele, item,
                        f"{inciso}.{ppal}.{parc}.{subp}", unidad, cubre])
    col_pedir.append("amarillo" if nuevo else "verde")

# ---------------------------------------------------------------- libro
wb = openpyxl.Workbook()

resumen = [
    ["Servicio", "Intendencia (llave «in»)"],
    ["Catálogo WEB usado", f"{os.path.basename(CATALOGO)}, {len(cat)} ítems."],
    ["Orden de esta planilla", "Por estado, no por grilla de carga: 1) quedaron afuera, 2) presentan dudas, "
                               "3) ya están (código existente), 4) no existen y hay que pedir el alta. Dentro de "
                               "cada hoja, los artículos parecidos entre sí van agrupados."],
    ["1. QUEDARON AFUERA", f"{len(fuera)} artículos — Intendencia dijo que no son suyos y ningún otro servicio "
                           "los tiene. Agrupados en 18 grupos por parecido (el resto, sueltos)."],
    ["2. PRESENTAN DUDAS", f"{len(filas_dudas)} puntos a confirmar antes de enviar."],
    ["3. YA ESTÁN", f"{len(USAR)} artículos no necesitan alta: ya hay un código en el Catálogo WEB. Agrupados por "
                    f"el código que comparten ({len(grupos_cod)} grupos)."],
    ["4. HAY QUE PEDIR EL ALTA", f"{len(ALTAS)} pedidos de alta, cubren {sum(len(a[6]) for a in ALTAS)} artículos."],
]
hoja(wb, "RESUMEN", ["Dato", "Valor"], resumen, [26, 120], primera=True)

hoja(wb, "1. QUEDARON AFUERA", ["Grupo", "N°", "Artículo"], filas_afuera, [40, 6, 90], col_afuera)
hoja(wb, "2. PRESENTAN DUDAS", ["N°", "Tipo", "Qué pasa", "Qué hacer"], filas_dudas, [5, 22, 80, 90], col_dudas)
hoja(wb, "3. YA ESTÁN", ["Grupo (código del Catálogo WEB)", "Código del hospital", "Artículo del hospital",
                         "Especificación sugerida", "Nota"], filas_estan, [40, 14, 50, 44, 60], col_estan)
hoja(wb, "4. HAY QUE PEDIR EL ALTA", ["N°", "Rubro / especie", "Subrubro / familia", "Elemento",
                                      "Nombre o descripción a pedir", "Objeto del gasto", "Unidad",
                                      "Artículos del hospital que cubre"], filas_pedir, [5, 26, 26, 34, 46, 12, 11, 60], col_pedir)

assert len(filas_afuera) == 90
assert len(filas_estan) == 65
assert sum(len(a[6]) for a in ALTAS) == 35

wb.save(SALIDA)
print("afuera:", len(filas_afuera), "| dudas:", len(filas_dudas), "| ya están:", len(filas_estan),
      "en", len(grupos_cod), "grupos | hay que pedir:", len(ALTAS), "filas")
