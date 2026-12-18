"""Arma un Excel con todo lo necesario para completar a mano el formulario
"Timbó Compras: Alta de bienes y servicios CAByS" con los 26 pedidos de
Intendencia (ver scripts/datos_altas_intendencia.py). Hoja 1: encabezado del
documento (se completa una sola vez). Hoja 2: una fila por "Nueva línea"
dentro de "Bienes y servicios", lista para ir copiando.
"""
import os
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from scripts.datos_altas_intendencia import ALTAS  # noqa: E402

AZUL = "D9E1F2"
NEGRITA = Font(bold=True)


def hoja_encabezado(wb):
    ws = wb.active
    ws.title = "1. Encabezado del documento"
    ws.append(["Campo", "Qué poner"])
    filas = [
        ("Formulario", 'Timbó Compras: Alta de bienes y servicios CAByS'),
        ("Productor", "Yo mismo"),
        ("Mensaje (al guardar)", "Alta de artículos de Intendencia — Hospital Escuela Eva Perón"),
        ("Fecha", "la de hoy"),
        ("Jurisdicción solicitante", "Hospital Escuela Eva Perón"),
        ("Correo", "⚠️ EL MÁS IMPORTANTE — ahí llega el código de alta. Revisalo dos veces antes de enviar."),
        ("Teléfono", ""),
        ("Lugares de entrega", "Solo si el lugar no está ya en el catálogo — normalmente no hace falta"),
        ("Referencia / Destinatario", "SCyGB (Subsecretaría de Contrataciones y Gestión de Bienes)"),
        ("Firma conjunta", "el superior que corresponda controlar (el mismo de trámites anteriores)"),
        ("Acción final", 'Acciones → "Enviar a firma", con comentario "para su firma y control"'),
    ]
    for f in filas:
        ws.append(list(f))
    for c in ws[1]:
        c.font = NEGRITA
        c.fill = PatternFill("solid", fgColor=AZUL)
    for row in ws.iter_rows(min_row=2):
        row[0].font = NEGRITA
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 26
    ws.column_dimensions["B"].width = 90
    ws.freeze_panes = "A2"


def hoja_bienes(wb):
    ws = wb.create_sheet("2. Bienes y servicios")
    ws.append([
        "Rubro (especie)", "Subrubro (familia)", "Elemento (dejar vacío si dice NUEVO)",
        "Ítem específico", "Objeto del gasto", "Unidad de medida", "¿Ya cargado?",
    ])
    for rubro, subrubro, elemento, nombre, objeto, unidad, _filas in ALTAS:
        elem_valor = "" if elemento.startswith("NUEVO") else elemento.split()[0]
        ws.append([rubro, subrubro, elem_valor, nombre, objeto, unidad, ""])
    for c in ws[1]:
        c.font = NEGRITA
        c.fill = PatternFill("solid", fgColor=AZUL)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    anchos = [14, 14, 30, 45, 14, 14, 12]
    for i, a in enumerate(anchos, start=1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = a
    ws.freeze_panes = "A2"


def main():
    wb = openpyxl.Workbook()
    hoja_encabezado(wb)
    hoja_bienes(wb)
    out = os.path.join(
        RAIZ, "timboDocumentacion", "nomenclador", "revision_nomenclador_por_servicio",
        "intendencia", "Intendencia_para_cargar_CAByS_18-12-2026.xlsx",
    )
    wb.save(out)
    print("guardado:", out)


if __name__ == "__main__":
    main()
