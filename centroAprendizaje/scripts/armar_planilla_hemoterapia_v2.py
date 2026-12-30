"""Planilla de reunión de Hemoterapia (30/12/2026), rehecha a pedido de la usuaria: solo 2
hojas, «Quedó afuera» y «Hay que agregar», a partir de lo que completó el médico del servicio en
control-altas-HEMOTERAPIA (1).xlsx (hojas «PARA PEDIR EL ALTA» y «REVISAR (POSIBLES ERRORES)»).

Criterio:
- «Quedó afuera»: los artículos que el control automático marcó «no es de nuestro servicio» y que
  ningún otro servicio tiene en su lista (hoja REVISAR, motivo "«No es de nuestro servicio», pero
  nadie más lo tiene") — se confirma en la reunión si corresponde pedirlos.
- «Hay que agregar»: TODA la hoja «PARA PEDIR EL ALTA» (51 artículos) tal cual la dejó el médico,
  con su observación si la escribió (col. "Observación del servicio"). La hoja «YA ESTÁN - REVISAR
  CÓDIGO» del control está vacía (0 filas): ninguno de estos 51 ya está en TIMBÓ con otro código,
  así que no se descarta ninguno por ese motivo. Los 5 que el control marca como «parecido a algo
  que ya está en TIMBÓ» (hoja REVISAR) quedan igual en la lista, en amarillo, con esa advertencia
  como nota — es una duda a confirmar en la reunión, no una certeza de que ya estén cubiertos.

Uso: python scripts/armar_planilla_hemoterapia_v2.py <control-altas-HEMOTERAPIA (1).xlsx> <salida.xlsx>
"""
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

COLORES = {"amarillo": "FFF2CC", "rojo": "F4CCCC", "gris": "EEEEEE", "azul": "DDEBF7"}
NEGRITA = Font(bold=True)
SERVICIO = "Hemoterapia"


def hoja(wb, titulo, encabezados, filas, anchos, colores=None, primera=False):
    ws = wb.active if primera else wb.create_sheet()
    ws.title = titulo
    ws.append(encabezados)
    for c in ws[1]:
        c.font = NEGRITA
        c.fill = PatternFill("solid", fgColor="D0D0D0")
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, f in enumerate(filas):
        ws.append(f)
        for c in ws[ws.max_row]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if colores and colores[i]:
                c.fill = PatternFill("solid", fgColor=COLORES[colores[i]])
    for i, a in enumerate(anchos):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i + 1)].width = a
    ws.freeze_panes = "A2"
    return ws


def leer_entrada(ruta):
    wb = openpyxl.load_workbook(ruta, data_only=True)

    ws = wb["PARA PEDIR EL ALTA"]
    pedir = [list(r) for r in ws.iter_rows(min_row=2, values_only=True)]

    ws2 = wb["REVISAR (POSIBLES ERRORES)"]
    revisar = [list(r) for r in ws2.iter_rows(min_row=2, values_only=True)]

    return pedir, revisar


def construir(entrada, salida):
    pedir, revisar = leer_entrada(entrada)

    # -------------------------------------------------- 1. quedó afuera
    huerfanos = {art: det for motivo, art, det in revisar
                 if motivo == "«No es de nuestro servicio», pero nadie más lo tiene"}
    notas_parecido = {art: det for motivo, art, det in revisar
                       if motivo == "Quedó fuera algo parecido a lo que sí usan"}

    filas_afuera, col_afuera = [], []
    for art, det in huerfanos.items():
        nota = det
        if art in notas_parecido:
            nota += f" — {notas_parecido[art]}"
        filas_afuera.append([art, nota, ""])
        col_afuera.append("rojo")

    # -------------------------------------------------- 2. hay que agregar
    parecidos = {art: det for motivo, art, det in revisar
                 if motivo == "Para pedir el alta, pero parecido a algo que ya está en TIMBÓ"}

    filas_agregar, col_agregar = [], []
    for fila in pedir:
        nombre, codigo = fila[4], fila[12]
        obs_servicio = fila[17] or ""
        nota = parecidos.get(nombre, "")
        if obs_servicio:
            nota = f"{nota} — Nota del servicio: {obs_servicio}" if nota else f"Nota del servicio: {obs_servicio}"
        filas_agregar.append([nombre, codigo, nota, ""])
        col_agregar.append("amarillo" if nota else "")

    resumen = [
        ["Para qué es esta planilla", f"Repasar junto con {SERVICIO}, en la reunión, lo que todavía "
         "necesita una decisión. Se completa ahí mismo."],
        ["1. QUEDÓ AFUERA", f"{len(filas_afuera)} artículos que el control marcó «no es de "
         f"{SERVICIO}» y que ningún otro servicio tiene en su lista: confirmar si igual corresponde "
         "pedirlos."],
        ["2. HAY QUE AGREGAR", f"{len(filas_agregar)} artículos sin código en el Catálogo WEB, tal "
         "como quedaron en «PARA PEDIR EL ALTA» del control que completó el servicio. En amarillo: "
         "los que tienen una advertencia o nota del servicio a confirmar en la reunión."],
    ]

    wb = openpyxl.Workbook()
    hoja(wb, "RESUMEN", ["Dato", "Valor"], resumen, [30, 120], ["gris", "rojo", "amarillo"], primera=True)
    hoja(wb, "1. QUEDÓ AFUERA", ["Artículo", "Nota", "¿Se pide igual?"],
         filas_afuera, [65, 80, 16], col_afuera)
    hoja(wb, "2. HAY QUE AGREGAR", ["Ítem a pedir / artículo del hospital", "Código del hospital",
                                     "Nota", "¿Se pide?"],
         filas_agregar, [65, 14, 65, 12], col_agregar)
    wb.save(salida)
    print(f"{SERVICIO}: afuera {len(filas_afuera)} | a agregar {len(filas_agregar)}")


if __name__ == "__main__":
    construir(sys.argv[1], sys.argv[2])
