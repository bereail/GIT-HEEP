"""Planilla para repasar EN VIVO con el agente de Intendencia (se completa en la reunión):
todo lo que todavía necesita una decisión humana, sin nada técnico de más.

  1. QUEDARON AFUERA        — los «no es nuestro servicio» sin dueño (eran 90; salen los que pidió Depósito): para cada uno, decidir
                               si es de Intendencia o de qué otro servicio es.
  2. DUDAS A DECIDIR        — las 9 dudas reales que quedaron de la revisión (cada una, una sola
                               pregunta clara). Los 2 puntos que eran solo un aviso (no una duda
                               para preguntarle a Intendencia) van nombrados en el RESUMEN, no acá.
  3. SOLICITADOS PARA ALTA  — los 35 artículos que no existen en el Catálogo WEB: hay que decidir
                               cuáles se piden de verdad. 1 tiene una advertencia (ítem parecido
                               pero de otra variante: no alcanza para descartar el pedido).
  4. YA ESTÁN EN TIMBÓ      — los 65 artículos de Intendencia que ya tienen código: no hace falta
                               pedir nada, es solo para mostrarle al servicio qué ya está cubierto.

Uso: python scripts/armar_planilla_intendencia_reunion.py <catalogo.csv> <salida.xlsx>
"""
import json
import os
import sys

import openpyxl

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.datos_altas_intendencia import (  # noqa: E402
    ALTAS, GRUPOS_AFUERA, USAR, cargar, fuera_sin_dueno, hoja, validar, validar_grupos_afuera,
)

CATALOGO, SALIDA = sys.argv[1], sys.argv[2]
cat, elementos, d, por_n = cargar(CATALOGO)
validar(cat, elementos)
validar_grupos_afuera()
fuera = fuera_sin_dueno(d)

# ---------------------------------------------------------------- 1. quedaron afuera
# Los que Depósito pidió como propios en su revisión (17/12) ya tienen dueño: salen de esta hoja.
from scripts.armar_planilla_reunion_servicio import BASE, normal  # noqa: E402
_dep = json.load(open(os.path.join(BASE, "deposito", "control_altas_deposito_17-12-2026.json"), encoding="utf-8"))
DEL_DEPOSITO = {normal(f[4]) for f in _dep["PARA PEDIR EL ALTA"][1:]}
resueltos_deposito = [a for a in fuera if normal(a) in DEL_DEPOSITO]

filas_afuera, col_afuera = [], []
for nombre_grupo, ns in GRUPOS_AFUERA:
    quedan = [n for n in ns if normal(fuera[n - 1]) not in DEL_DEPOSITO]
    for j, n in enumerate(quedan):
        filas_afuera.append([nombre_grupo if j == 0 else "", n, fuera[n - 1], "", ""])
        col_afuera.append("rojo")
assert len(filas_afuera) + len(resueltos_deposito) == 90

# ---------------------------------------------------------------- 2. dudas a decidir
# Cada una es UNA pregunta clara (contexto + pregunta en la misma frase).
DUDAS = [
    ("Recarga de matafuegos",
     "Los mismos artículos de recarga (ABC 1/5/10 kg, HALON 5 kg) también los tiene pedidos Mantenimiento. "
     "¿La recarga de matafuegos la pide Intendencia, Mantenimiento, o las dos?"),
    ("Bolsas de residuos y «cubre óbito»",
     "Hay bolsas (rojas, negras, cubre óbito) donde una variante ya tiene código y otra muy parecida no. "
     "¿La que no tiene código es la misma bolsa repetida, o es una distinta que hay que pedir?"),
    ("Frenos de vehículo oficial",
     "El código que existe es el del SERVICIO completo de frenos (mano de obra + repuestos). "
     "¿Intendencia compra ese servicio completo, o a veces compra solo los repuestos sueltos (pastillas, discos)?"),
    ("Hidrolavado",
     "El código que existe es específicamente «hidrolavado de paredes». "
     "¿El hidrolavado que pide Intendencia es de paredes, o es de otra cosa?"),
    ("Cambio de aceite y filtros",
     "Hay 3 códigos distintos según el vehículo (automóvil, camioneta o minibús). "
     "¿Para qué vehículo oficial es cada pedido de cambio de aceite?"),
    ("Polvo químico para matafuegos",
     "Si el polvo viene incluido en el service de recarga, ya está cubierto por ese código. "
     "¿Intendencia alguna vez compra el polvo suelto, sin el service, para rellenar ellos mismos?"),
    ("Cuerina y cepillo «planchita»",
     "El código de cuerina existente es «color oscuro, sin felpa»; el de cepillo planchita es de cerdas con base "
     "de madera. ¿Los dos coinciden con lo que compra Intendencia, o son otra cosa?"),
    ("Verificación Técnica Vehicular (VTV)",
     "La VTV puede ser una tasa que se paga (como una patente) en vez de un servicio que se contrata. "
     "¿La VTV es una tasa o un servicio?"),
    ("Artículos nuevos en el Catálogo WEB (17/12)",
     "Desde el 15/12 aparecieron «guantes de látex afelpados» (13.1.41.1), «esencia de desodorante» (13.1.43.1) y "
     "«batería 12 V 28 A» (21.1.76.4). ¿Los «Guantes de limpieza», el «Desodorante de ambiente concentrado» y la "
     "«Batería de 12 V» de la hoja «Quedaron afuera» son esos mismos?"),
]
filas_dudas = [[i, tema, duda, ""] for i, (tema, duda) in enumerate(DUDAS, 1)]
col_dudas = ["amarillo"] * len(filas_dudas)
assert len(filas_dudas) == 9

# Avisos: no son dudas para preguntarle a Intendencia, quedan resueltos. Solo se nombran en el RESUMEN.
AVISOS = [
    "Reparación de la autofregadora Scrubber S-17: se había cargado dos veces por error — se pide una sola vez.",
    "La hoja «SE PUEDEN PEDIR COMO UNO» que arma el sistema agrupa mal (junta artículos sin relación): no usarla.",
]

# ---------------------------------------------------------------- 3. solicitados para alta
# Primero reviso si alguno de los 35 ya apareció en el Catálogo WEB de hoy, buscando el nombre del
# ítem a pedir entre los ítems ya cargados bajo el mismo elemento (puede pasar: ver USAR[1] en
# datos_altas_intendencia.py, que es justo un caso de eso de una corrida anterior).
def _aparecio(ele, item_nombre):
    """Busca el nombre completo pedido DENTRO de un ítem ya cargado (no al revés: que el
    catálogo tenga solo la base del nombre no alcanza, por ejemplo «TIJERA DE PODAR» no
    cubre «TIJERA DE PODAR EN ALTURA EXTENSIBLE», que es justo la variante que falta)."""
    if ele.startswith("NUEVO"):
        return None  # el elemento ni existe: seguro no apareció
    ele_cod = ele.split()[0]
    item_norm = item_nombre.strip().upper()
    for r in cat.values():
        if r[2] == ele_cod and item_norm in r[6].upper():
            return r
    return None


# El nombre a veces aparece pero en otra variante que NO cubre el pedido (ej.: «Tela Milusos» existe
# en color verde, pero el servicio pidió color amarillo — no es el mismo artículo). Por eso esto queda
# como una advertencia a revisar a mano, no como un «ya está, no hace falta pedirlo» automático.
avisos_parecidos = []
siguen_sin_existir = []
for ru, sub, ele, item, obj, unidad, ns in ALTAS:
    cubre = " | ".join(por_n[n][4] for n in ns)
    encontrado = _aparecio(ele, item)
    nota = (f"Ojo: existe «{encontrado[6]}» (cód. {encontrado[5]}) — confirmar si es otra variante "
            "(color, medida) antes de descartar el pedido." if encontrado else "")
    siguen_sin_existir.append([item, cubre, nota, ""])
    if encontrado:
        avisos_parecidos.append(f"«{item}» — hay un ítem parecido con código {encontrado[5]} ({encontrado[6]}), "
                                 "revisar si de verdad es el mismo o es otra variante (otro color, otra medida).")

filas_pedir, col_pedir = [], []
for j, f in enumerate(siguen_sin_existir):
    filas_pedir.append((["TODAVÍA NO EXISTEN EN TIMBÓ — HAY QUE PEDIRLOS" if j == 0 else ""] + f))
    col_pedir.append("amarillo" if f[2] else "azul")
assert len(siguen_sin_existir) == len(ALTAS) == 26
assert sum(len(a[6]) for a in ALTAS) == 35

# ---------------------------------------------------------------- 4. ya están en timbó (de Intendencia, no hace falta pedir nada)
por_codigo = {}
for n, (cod, esp, nota) in USAR.items():
    por_codigo.setdefault(cod, []).append(n)
grupos_cod = sorted(por_codigo.items(), key=lambda kv: (-len(kv[1]), kv[0]))

filas_ya_estan, col_ya_estan = [], []
for cod, ns in grupos_cod:
    r = cat[cod]
    nombre_grupo = f"{r[3]} / {r[6]}"
    for j, n in enumerate(sorted(ns)):
        f = por_n[n]
        filas_ya_estan.append([nombre_grupo if j == 0 else "", f[4]])
        col_ya_estan.append("verde")
assert len(filas_ya_estan) == len(USAR) == 65

# ---------------------------------------------------------------- libro
wb = openpyxl.Workbook()
resumen = [
    ["Para qué es esta planilla", "Repasar junto con el agente de Intendencia, en la reunión, todo lo que todavía "
                                   "necesita una decisión. Se completa ahí mismo: nada debe quedar sin respuesta."],
    ["1. QUEDARON AFUERA", f"{len(filas_afuera)} artículos. Intendencia dijo que no son suyos y ningún otro "
                           "servicio los tiene. Para cada uno: ¿es de Intendencia? Si no, ¿de qué servicio es? "
                           f"(Eran 90: {len(resueltos_deposito)} ya los pidió Depósito como propios, así que salen de la "
                           "lista: " + "; ".join(resueltos_deposito) + ".)"],
    ["2. DUDAS A DECIDIR", f"{len(filas_dudas)} preguntas puntuales para decidir ahí mismo. Aparte, 2 puntos ya "
                           "quedaron resueltos (no hace falta preguntarlos): " + " · ".join(AVISOS)],
    ["3. SOLICITADOS PARA ALTA", f"35 artículos sin código en el Catálogo WEB, agrupados en {len(ALTAS)} pedidos. "
                                 f"Ninguno apareció todavía tal cual se pidió (revisado contra el catálogo del "
                                 f"{os.path.basename(CATALOGO)}) — hay que decidir cuáles se piden de verdad." +
                                 (f" Ojo: {len(avisos_parecidos)} tiene un ítem parecido pero de otra variante "
                                  "(no cubre el pedido): " + " · ".join(avisos_parecidos) if avisos_parecidos else "")],
    ["4. YA ESTÁN EN TIMBÓ", f"{len(filas_ya_estan)} artículos de Intendencia que ya tienen código en el Catálogo "
                             "WEB: no hace falta pedir nada, es solo para mostrarle al servicio qué ya está cubierto."],
]
colores_resumen = ["gris", "rojo", "amarillo", "azul", "verde"]
hoja(wb, "RESUMEN", ["Dato", "Valor"], resumen, [26, 120], colores_resumen, primera=True)
hoja(wb, "1. QUEDARON AFUERA",
     ["Grupo", "N°", "Artículo", "¿Es de Intendencia?", "Si no, ¿de qué servicio es?"],
     filas_afuera, [34, 6, 80, 18, 30], col_afuera)
hoja(wb, "2. DUDAS A DECIDIR",
     ["N°", "Tema", "Cuál es la duda", "Decisión"],
     filas_dudas, [6, 32, 90, 30], col_dudas)
hoja(wb, "3. SOLICITADOS PARA ALTA",
     ["Grupo", "Artículo", "Artículos del hospital que cubre", "Advertencia automática", "¿Se pide?"],
     filas_pedir, [40, 50, 70, 50, 14], col_pedir)
hoja(wb, "4. YA ESTÁN EN TIMBÓ",
     ["Ítem del Catálogo WEB", "Artículo de Intendencia"],
     filas_ya_estan, [50, 80], col_ya_estan)

wb.save(SALIDA)
print("afuera:", len(filas_afuera), "| dudas:", len(filas_dudas), "(+", len(AVISOS), "avisos) | a pedir:",
      len(siguen_sin_existir), "(", len(avisos_parecidos), "con variante parecida a revisar) | ya están:",
      len(filas_ya_estan))
