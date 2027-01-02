"""Planilla de reunión de Depósito (02/01/2027), con el mismo formato que la de Hemoterapia que
quedó como final (Hemoterapia_reunion_30-12-2026.xlsx): RESUMEN + «1. QUEDÓ AFUERA» + «2. HAY QUE
AGREGAR», sin dudas ni «ya están».

Entrada: control-altas-deposito.xlsx (revisión final automática, ya comparada contra el Catálogo
WEB del 02/01/2027).
  - 1. QUEDÓ AFUERA = «No es de nuestro servicio», pero nadie más lo tiene (hoja REVISAR), con la
    nota del control y, si corresponde, «Quedó fuera, pero «…» sí se usa».
  - 2. HAY QUE AGREGAR = hoja «PARA PEDIR EL ALTA», en el mismo orden; nota solo si el control
    marcó un posible repetido.

Uso: python scripts/armar_planilla_deposito_reunion.py <control-altas-deposito.xlsx> <salida.xlsx>
"""
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

GRIS, GRIS_CLARO, ROJO, AMARILLO = "FFD0D0D0", "FFEEEEEE", "FFF4CCCC", "FFFFF2CC"


def pintar(celdas, color):
    for c in celdas:
        c.fill = PatternFill("solid", fgColor=color)


def hoja(ws, encabezado, filas, anchos, color=None):
    ws.append(encabezado)
    for c in ws[1]:
        c.font = Font(bold=True)
    pintar(ws[1], GRIS)
    for f in filas:
        ws.append(f)
        if color:
            pintar(ws[ws.max_row], color)
    for i, a in enumerate(anchos):
        ws.column_dimensions[chr(65 + i)].width = a
    for fila in ws.iter_rows(min_row=2):
        for c in fila:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"


def construir(entrada, salida):
    wb_in = openpyxl.load_workbook(entrada, data_only=True)
    revisar = [r for r in wb_in["REVISAR (POSIBLES ERRORES)"].iter_rows(min_row=2, values_only=True) if r[0]]
    usados = {r[1]: r[2] for r in revisar if r[0].startswith("Quedó fuera algo parecido")}
    afuera = sorted(((r[1], r[2] + (f" · {usados[r[1]]}" if r[1] in usados else ""), None)
                     for r in revisar if r[0].startswith("«No es de nuestro servicio»")),
                    key=lambda f: f[0].upper())
    pedir = [(r[4], r[12], f"Posible repetido con «{r[15]}»: si es el mismo, pedirlo una sola vez" if r[15] else None,
              None)
             for r in wb_in["PARA PEDIR EL ALTA"].iter_rows(min_row=2, values_only=True) if r[4]]

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "RESUMEN"
    hoja(ws, ["Dato", "Valor"], [
        ("ARTICULOS PARA SOLICITAR EL ALTA EN TIMBO", None),
        ("1. QUEDÓ AFUERA", f"{len(afuera)} artículos que el servicio marcó «no es de Depósito» y que ningún otro "
                            "servicio tiene en su lista: confirmar si igual corresponde pedirlos."),
        ("2. HAY QUE AGREGAR", f"{len(pedir)} artículos sin código en el Catálogo WEB, tal como quedaron en «PARA "
                               "PEDIR EL ALTA» del control que completó el servicio."),
    ], [30, 120])
    ws["A2"].font = Font(bold=True)
    pintar([ws["A2"]], GRIS_CLARO)
    pintar(ws[3], ROJO)
    pintar(ws[4], AMARILLO)
    hoja(wb.create_sheet("1. QUEDÓ AFUERA"), ["Artículo", "Nota", "¿Se pide igual?"], afuera, [65, 65, 14], ROJO)
    hoja(wb.create_sheet("2. HAY QUE AGREGAR"), ["Ítem a pedir / artículo del hospital", "Código del hospital",
                                                 "Nota", "¿Se pide?"], pedir, [65, 14, 65, 12])
    wb.save(salida)
    print(f"Depósito: afuera {len(afuera)} | hay que agregar {len(pedir)}")


if __name__ == "__main__":
    construir(sys.argv[1], sys.argv[2])
