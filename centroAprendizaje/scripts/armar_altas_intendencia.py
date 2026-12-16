"""Arma Intendencia_altas_<fecha>.xlsx a partir de la revisión final automática de la llave «in».

Uso: python scripts/armar_altas_intendencia.py <catalogo.csv> <salida.xlsx>
  catalogo.csv: Catálogo WEB bajado con actualizar_catalogo.py.
  Datos de la clasificación manual (USAR, ALTAS, REVISAR): scripts/datos_altas_intendencia.py.
"""
import os
import sys

import openpyxl

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.datos_altas_intendencia import (  # noqa: E402
    ALTAS, REVISAR_FIJO, USAR, cargar, fila_fuera_dinamica, fuera_sin_dueno, hoja, nombre_rubro, nombre_sub, validar,
)

CATALOGO, SALIDA = sys.argv[1], sys.argv[2]
cat, elementos, d, por_n = cargar(CATALOGO)
validar(cat, elementos)

# ---------------------------------------------------------------- libro
wb = openpyxl.Workbook()

# Resumen
n_usar = len(USAR)
n_items_alta = sum(len(a[6]) for a in ALTAS)
resumen = [
    ["Servicio", "Intendencia (llave «in»)"],
    ["Revisión final automática", "control-altas-in.xlsx (15/12/2026 16:44), 100 artículos «para pedir el alta»"],
    ["Catálogo WEB usado", f"{os.path.basename(CATALOGO)}, {len(cat)} ítems."],
    ["Resultado", f"De 100 artículos: {n_usar} NO necesitan alta (ya hay un código en el catálogo, se usa con "
                  f"Especificación) y {n_items_alta} se cubren con {len(ALTAS)} pedidos de alta."],
    ["Errores corregidos", "La sugerencia automática estaba mal en muchos casos (lavandina → medicamento 37.6.4; "
                           "machete → hojas de bisturí; centímetro de costura → armario; reparación de motoguadaña → "
                           "mallas quirúrgicas; secadores de piso → contenedor de residuos; extintores → carro para "
                           "matafuegos; reparaciones de máquinas de coser → excavadora). Existían ESCOBA, PLUMERO, SECADOR "
                           "DE PISO, LIMPIAMETALES, MACHETE, TANZA, SERVICIO DE RECARGA DE MATAFUEGOS (13 recargas) y "
                           "REPARACION DE DESMALEZADORA, que la búsqueda automática no encontró."],
    ["Antes de cargar", "Mirar la hoja «REVISAR ANTES DE ENVIAR» (sobre todo el punto 1)."],
    ["Firma", "Destinatarios: Carolina Retamar y/o Maximiliano Sodero. Firma conjunta: responsable del área "
              "(en el SDO-202600469520 de Informática fue Vanesa Seguezzo, Secretaría Financiera / Compras)."],
]
hoja(wb, "RESUMEN", ["Dato", "Valor"], resumen, [26, 120], primera=True)

# Grilla
grilla, colores = [], []
for i, (ru, sub, ele, item, obj, unidad, ns) in enumerate(ALTAS, 1):
    externos = ", ".join(por_n[n][12] for n in ns if por_n[n][12])
    nombre = item + (f" — Cód. externo: {externos}" if externos else "")
    cubre = " | ".join(por_n[n][4] for n in ns)
    inciso, ppal, parc, subp = obj.split(".")
    nuevo = ele.startswith("NUEVO")
    control = ("Elemento nuevo: pedir el elemento y el ítem" if nuevo else "Ítem nuevo dentro de un elemento que ya existe")
    if ele.endswith("VERIFICACION TECNICA VEHICULAR"):
        control += ". Confirmar el objeto del gasto (puede ser una tasa, no un servicio)"
    if ele.startswith("NUEVO: AUTOFREGADORA") or ele.startswith("NUEVO: REPUESTO PARA AUTOFREGADORA"):
        control += ". Subrubro 60.1 EQUIPOS VARIOS propuesto: confirmar con la Unidad Rectora"
    grilla.append([i, nombre_rubro(cat, ru), nombre_sub(cat, sub), ele, nombre, inciso, ppal, parc, subp, unidad, "---", "No",
                   cubre, control, "", "", ""])
    colores.append("amarillo" if nuevo else "verde")
hoja(wb, "GRILLA PARA CARGAR",
     ["N°", "Rubro / especie", "Subrubro / familia", "Elemento", "Nombre o descripción / ítem específico (*)",
      "Inciso", "Partida principal", "Partida parcial", "Partida subparcial", "Unidad de medida", "Marca",
      "Aporta documentación", "Artículos del hospital que cubre (la medida/modelo va en la Especificación al comprar)",
      "Control", "N° de SDO", "¿Cargada?", "Código asignado por la Unidad Rectora"],
     grilla, [5, 26, 26, 34, 46, 7, 8, 8, 9, 11, 8, 11, 60, 40, 16, 9, 18], colores)

# Usar código existente
usar = []
for n in sorted(USAR):
    cod, esp, nota = USAR[n]
    f = por_n[n]
    r = cat[cod]
    usar.append([f[12], f[4], cod, f"{r[3]} / {r[6]}", r[4], esp, nota])
hoja(wb, "USAR CÓDIGO EXISTENTE",
     ["Código del hospital", "Artículo del hospital", "Código en el Catálogo WEB", "Ítem del catálogo",
      "Objeto del gasto", "Especificación sugerida (al pedir la compra)", "Nota"],
     usar, [12, 50, 14, 50, 22, 44, 60], ["azul"] * len(usar))

# Revisar
fuera = fuera_sin_dueno(d)
revisar = [fila_fuera_dinamica(fuera, "NO ES DE NUESTRO SERVICIO")] + REVISAR_FIJO
hoja(wb, "REVISAR ANTES DE ENVIAR", ["N°", "Tipo", "Qué pasa", "Qué hacer"], revisar, [5, 22, 80, 90],
     ["rojo"] + ["amarillo"] * (len(revisar) - 1))

# Paso a paso (el del sistema)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.services.control_altas import PASO_A_PASO  # noqa: E402
ref = "«Alta de bienes para el Hospital — servicio Intendencia»"
hoja(wb, "PASO A PASO", ["Paso", "N°", "Qué hacer"], [[a, b, c.format(referencia=ref)] for a, b, c in PASO_A_PASO], [10, 8, 120])

# Los 100 artículos: todo lo original + la decisión final
fila_grilla = {n: i for i, a in enumerate(ALTAS, 1) for n in a[6]}
todos, col_todos = [], []
for n, f in por_n.items():
    if n in USAR:
        cod, esp, nota = USAR[n]
        decision, destino = "No necesita alta: usar código existente", f"{cod} — {cat[cod][3]} / {cat[cod][6]}"
        col_todos.append("azul")
    else:
        a = ALTAS[fila_grilla[n] - 1]
        decision, destino, esp = f"Pedir alta (fila {fila_grilla[n]} de la grilla)", f"{a[2]} → {a[3]}", ""
        nota = "Se pide junto con otros artículos en la misma fila" if len(a[6]) > 1 else ""
        col_todos.append("verde" if not a[2].startswith("NUEVO") else "amarillo")
    todos.append([n] + f + [decision, destino, esp, nota])
original_enc = d["PARA PEDIR EL ALTA"][0]
hoja(wb, "LOS 100 ARTÍCULOS", ["N°"] + [f"(original) {e}" for e in original_enc] +
     ["DECISIÓN FINAL", "Código a usar / elemento del alta", "Especificación sugerida", "Nota"],
     todos, [5] + [16] * len(original_enc) + [30, 50, 40, 50], col_todos)

# Los «No es de nuestro servicio» sin dueño, para confirmar con el servicio
filas_fuera = [[i, r[1], r[2], ""] for i, r in enumerate(
    (r for r in d["REVISAR (POSIBLES ERRORES)"][1:] if r[0].startswith("«No es de nuestro")), 1)]
hoja(wb, "NO ES DE NUESTRO SERVICIO", ["N°", "Artículo", "Detalle (original)", "¿Es de Intendencia? (completar con el servicio)"],
     filas_fuera, [5, 60, 70, 30], ["rojo"] * len(filas_fuera))

# Las hojas del Excel original, tal cual
NOMBRES_ORIG = {"PARA PEDIR EL ALTA": "ORIG PARA PEDIR EL ALTA", "REVISAR (POSIBLES ERRORES)": "ORIG REVISAR POSIBLES ERRORES",
                "SE PUEDEN PEDIR COMO UNO": "ORIG SE PUEDEN PEDIR COMO UNO", "CÓMO SE HIZO": "ORIG CÓMO SE HIZO"}
for titulo, filas_o in d.items():
    nombre = NOMBRES_ORIG.get(titulo, ("ORIG " + titulo)[:31])
    hoja(wb, nombre, filas_o[0], filas_o[1:], [24] * len(filas_o[0]), ["gris"] * (len(filas_o) - 1))

# Orden de pestañas
orden = ["RESUMEN", "REVISAR ANTES DE ENVIAR", "NO ES DE NUESTRO SERVICIO", "GRILLA PARA CARGAR", "USAR CÓDIGO EXISTENTE",
         "LOS 100 ARTÍCULOS", "PASO A PASO"]
wb._sheets = [wb[t] for t in orden] + [s for s in wb._sheets if s.title not in orden]

# Nada se pierde: cada hoja original copiada completa
for titulo, filas_o in d.items():
    nombre = NOMBRES_ORIG.get(titulo, ("ORIG " + titulo)[:31])
    copia = [["" if v is None else str(v) for v in r] for r in wb[nombre].iter_rows(values_only=True)]
    assert copia == filas_o, titulo
assert len(todos) == len(por_n) == 100

wb.save(SALIDA)
print("usar:", n_usar, "| altas:", len(ALTAS), "filas de grilla, cubren", n_items_alta, "| revisar:", len(revisar))
print("fuera sin dueño:", len(fuera))
