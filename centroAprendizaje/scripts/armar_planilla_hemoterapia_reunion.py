"""Planilla de reunión de Hemoterapia (29/12/2026), con el mismo método que Intendencia/Bioingeniería
(CLAUDE.md, «Metodología: planillas de alta por servicio»), simplificada a pedido de la usuaria:
sin pestaña de dudas ni de «ya están en TIMBÓ» — todo lo que había que decidir ya se resolvió como
«se pide igual» y quedó como nota dentro de «1. SOLICITADOS PARA ALTA».

Entrada: control-altas-HEMOTERAPIA.xlsx (Downloads de la usuaria) — control automático con 51
artículos «para pedir el alta», ya comparado contra el Catálogo WEB del mismo día (29/12,
catalogo_20261229-112328.csv, 18.581 ítems: no hace falta bajarlo de nuevo).

A diferencia de Intendencia/Bioingeniería, acá la clasificación NO usa la hoja automática «SE
PUEDEN PEDIR COMO UNO» del control: agrupa por una palabra suelta del nombre («tubo», «bolsa») y
junta cosas sin relación real (antisueros Anti-C/Anti-E con tapas de tubo; conectores y filtros
con bolsas de extracción). Se agrupó en cambio por el elemento sugerido del catálogo cuando era
coherente, y se dejaron sueltas las filas donde la sugerencia automática no sirve o no encontró nada.

Uso: python scripts/armar_planilla_hemoterapia_reunion.py <control-altas-HEMOTERAPIA.xlsx> <salida.xlsx>
"""
import os
import sys

import openpyxl

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.datos_altas_intendencia import hoja  # noqa: E402

SERVICIO = "Hemoterapia"


def leer_entrada(ruta):
    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb["PARA PEDIR EL ALTA"]
    filas = [list(r) for r in ws.iter_rows(min_row=2, values_only=True)]
    por_n = {i: f for i, f in enumerate(filas, 1)}
    return por_n


# ---------------------------------------------------------------- 1. solicitados para alta
# Artículos que SÍ vienen de «PARA PEDIR EL ALTA» del control (elemento mostrado una sola vez por
# grupo, lista de n° de fila 1..51, nota opcional por n).
GRUPOS_ALTA = [
    ("37.2.343 / 37.2.175 — ANTISUEROS PARA GRUPO SANGUÍNEO (ABO/Rh/Kell). El elemento sugerido por "
     "el sistema NO sirve tal cual (37.2.343 es solo de Anti-D; 37.2.175 es de Suero Anti Salmonella, "
     "no de hemoterapia — coincidencia de texto, no de rubro): confirmar el código correcto con el "
     "área de Nomenclador antes de pedir.",
     [2, 3, 4, 19, 20, 21, 22, 29, 30, 31, 32, 37, 38, 39, 50],
     {19: "Ver duda: ¿es el mismo reactivo que «Anti-A tubo...» (cód. 11015), con otro código del hospital?",
      20: "Ver duda: ¿es el mismo reactivo que «Anti-AB tubo...» (cód. 11017), con otro código del hospital?",
      21: "Ver duda: ¿es el mismo reactivo que «Anti-B tubo...» (cód. 11016), con otro código del hospital?",
      22: "Ver duda: ¿es el mismo reactivo que «Anti-D tubo...» (cód. 11014), con otro código del hospital?"}),
    ("38.6.28 BOLSA DE EXTRACCION DE SANGRE", [5, 6, 7, 8], {}),
    ("BOLSA DE RECOLECCIÓN PARA PLASMA RICO EN PLAQUETAS — el hospital cargó el mismo artículo dos "
     "veces (cód. 16538 y 9795): pedir el alta una sola vez.", [28, 33], {}),
    ("38.1.379 EQUIPO SOLUCION", [9], {}),
    ("37.2.752 KIT PARA AFERESIS DE PLAQUETA CON VIDRIO", [10, 11, 12],
     {10: "Ver duda: ¿es el mismo «EQUIPO DESCARTABLE MULTIPROPOSITO PARA AFERESIS» (37.9.10.1), que ya está en TIMBÓ?",
      12: "Ver duda: ¿es el mismo «EQUIPO DESCARTABLE MULTIPROPOSITO PARA AFERESIS» (37.9.10.1), que ya está en TIMBÓ?"}),
    ("37.2.342 PANEL ERITROCITARIO", [13, 47, 48], {}),
    ("37.2.398 Panel ABO (A1-B)", [14], {}),
    ("38.4.60 PORTAOBJETOS — el hospital cargó el mismo artículo dos veces (cód. 16271 y 7237): pedir "
     "el alta una sola vez.", [15, 16], {}),
    ("37.16.960 SOLUCIÓN FISIOLÓGICA", [18, 34], {}),
    ("TUBOS CON EDTA (anticoagulante) PARA EXTRACCIÓN", [26, 35],
     {26: "Ver duda: ¿es el mismo «TUBO PLASTICO DE 5ML CON TAPA ALETA» (37.9.3.1), que ya está en TIMBÓ con otro código del hospital?"}),
    ("SIN ELEMENTO CONFIABLE — la sugerencia automática no sirve o no encontró nada parecido: revisar uno por uno.",
     [1, 17, 23, 24, 25, 27, 36, 40, 41, 42, 43, 44, 45, 46, 49, 51],
     {1: "Elemento sugerido 38.6.70 AGUJAS (aguja de fístula para diálisis 16G): confirmar que sirve igual para aféresis.",
      27: "Ver duda: ¿es el mismo «TUBO PLASTICO DE 5ML CON TAPA ALETA» (38.4.95.9), que ya está en TIMBÓ (forma y medida distintas)?",
      45: "Ver duda: ¿es la misma «MICROCUBETAS PARA HEMOGLOBINA» (38.1.359.2), que ya está en TIMBÓ con otro código del hospital (7731)?",
      51: "Elemento sugerido 37.2.762 HISTODECAL (reactivo de histología): no corresponde, coincidencia de texto. "
          "Ver además: ¿es el mismo producto que «solución anticoagulante F.A 600/500 ml» (más abajo, agregada sin "
          "código del hospital)?"}),
]

# Artículos que NO estaban en «PARA PEDIR EL ALTA» (no tienen código del hospital ni «posible
# repetido» del control): quedaron afuera como «no es de Hemoterapia» pero ningún otro servicio
# los tiene, así que se pide igual. (elemento, [(item, nota), ...])
EXTRA_ALTA = [
    ("AGUJAS (acceso vascular / fístula de diálisis) — quedaron como «no es de Hemoterapia» y ningún "
     "otro servicio las tiene en su lista: se piden igual, asumiendo que son de Hemoterapia (aféresis).", [
        ("Aguja acceso 10G x 6 cm/ Biopsia 12G x 10cm",
         "Confirmar en la reunión que son de Hemoterapia (aféresis) y no de otro servicio (Diálisis/Nefrología)."),
        ("Agujas de fistula dialisis calibre 16G",
         "Confirmar en la reunión que son de Hemoterapia (aféresis) y no de otro servicio (Diálisis/Nefrología)."),
    ]),
    ("SOLUCIÓN ANTICOAGULANTE — quedó como «no es de Hemoterapia» pero ningún otro servicio la tiene: "
     "se pide igual, con nota de posible repetido con la que ya estaba pedida.", [
        ("solucion anticoagulante F. A 600 ml.",
         "Ver si es el mismo producto que «solución anticoagulante a base de EDTA» (cód. 7719, más arriba): "
         "si es así, no pedirla dos veces."),
        ("solucion anticoagulante F. A en vol 500 ml.",
         "Ver si es el mismo producto que «solución anticoagulante a base de EDTA» (cód. 7719, más arriba): "
         "si es así, no pedirla dos veces."),
    ]),
]


def construir(entrada, salida):
    por_n = leer_entrada(entrada)
    nombre = lambda n: por_n[n][4]  # noqa: E731
    codigo = lambda n: por_n[n][12]  # noqa: E731
    repetido = lambda n: por_n[n][15] or ""  # noqa: E731

    cubiertas = sorted(n for _, ns, _ in GRUPOS_ALTA for n in ns)
    assert cubiertas == list(range(1, 52)), set(range(1, 52)) ^ set(cubiertas)

    filas_alta, col_alta = [], []
    for ele, ns, notas in GRUPOS_ALTA:
        for j, n in enumerate(ns):
            nota = notas.get(n, "")
            filas_alta.append([ele if j == 0 else "", nombre(n), codigo(n), repetido(n), nota, ""])
            col_alta.append("amarillo" if (nota or repetido(n)) else "azul")
    for ele, items in EXTRA_ALTA:
        for j, (item, nota) in enumerate(items):
            filas_alta.append([ele if j == 0 else "", item, "", "", nota, ""])
            col_alta.append("amarillo")
    total_elementos = len(GRUPOS_ALTA) + len(EXTRA_ALTA)

    resumen = [
        ["Para qué es esta planilla", f"Repasar junto con {SERVICIO}, en la reunión, todo lo que todavía "
         "necesita una decisión. Se completa ahí mismo."],
        ["Catálogo WEB usado", "catalogo_20261229-112328.csv (18.581 ítems) — del mismo día del control "
         "automático (29/12), no hace falta bajarlo de nuevo."],
        ["Importante: no se usó la hoja automática «SE PUEDEN PEDIR COMO UNO»", "Agrupa por una palabra "
         "suelta del nombre («tubo», «bolsa») y junta cosas sin relación real (antisueros con tapas de "
         "tubo; conectores y filtros con bolsas de extracción). Se agrupó en cambio por el elemento "
         "sugerido del catálogo cuando tenía sentido, y se dejaron sueltas las filas sin un elemento confiable."],
        ["1. SOLICITADOS PARA ALTA", f"{len(filas_alta)} artículos sin código en el Catálogo WEB, agrupados en "
         f"{total_elementos} elementos. En amarillo: los que tienen una nota o un posible repetido (incluye las "
         "4 agujas/anticoagulante que habían quedado «afuera» y se piden igual porque nadie más las reclama)."],
        ["2. QUEDARON AFUERA", "0 — los 4 artículos que el control marcó «no es de Hemoterapia» y que ningún "
         "otro servicio (Intendencia, Depósito, Bioingeniería) tiene en su lista pasaron a pedirse igual, en "
         "la hoja 1 (con nota para confirmar en la reunión)."],
        ["Total", f"51 artículos «para pedir el alta» del control + 4 que habían quedado afuera = {len(filas_alta)} "
         "filas de pedido (algunas duplicadas entre sí, marcadas)."],
    ]

    wb = openpyxl.Workbook()
    hoja(wb, "RESUMEN", ["Dato", "Valor"], resumen, [30, 120],
         ["gris", "gris", "rojo", "azul", "gris", "gris"], primera=True)
    hoja(wb, "1. SOLICITADOS PARA ALTA", ["Elemento sugerido", "Ítem a pedir / artículo del hospital",
                                           "Código del hospital", "Posible repetido con", "Nota", "¿Se pide?"],
         filas_alta, [55, 65, 14, 40, 60, 12], col_alta)
    hoja(wb, "2. QUEDARON AFUERA", ["Grupo", "Artículo", "Otro servicio que lo tiene en su lista",
                                     f"¿Es de {SERVICIO}?", "Si no, ¿de qué servicio es?"],
         [], [40, 60, 40, 16, 28], [])
    wb.save(salida)
    print(f"{SERVICIO}: a pedir {len(filas_alta)} filas en {total_elementos} elementos | afuera 0")


if __name__ == "__main__":
    construir(sys.argv[1], sys.argv[2])
