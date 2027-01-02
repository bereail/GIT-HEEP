"""Hemoterapia (02/01/2027): los 51 artículos aprobados («2. HAY QUE AGREGAR» de
Hemoterapia_reunion_30-12-2026.xlsx), revisados uno por uno contra el Catálogo WEB del 02/01/2027
(18.614 ítems). Todos son medicamentos y productos médicos (rubros 37 y 38), así que van por la
Solicitud de Artículos Faltantes del Nomenclador (planilla modelo).

Salen dos archivos:
  1. La planilla modelo completa, solo con lo que hay que pedir (ítem específico vacío, art_desc =
     descripción del artículo). Dos artículos del hospital que son el mismo producto van en un solo renglón.
  2. Un control para la usuaria: lo que ya está en el catálogo tal cual (no se pide) y lo dudoso.

Uso: python scripts/armar_solicitud_hemoterapia.py <modelo.xlsx> <catalogo.csv> <salida_modelo.xlsx> <salida_control.xlsx>
"""
import csv
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

# Ya están en el Catálogo WEB tal cual: (código del hospital, artículo, código del catálogo)
YA_ESTAN = [
    ("16550", "Aguja Fistula 16G", "38.6.70.70"),
    ("11021", "Anti-C tubo (monoclonal IgM, frasco gotero 5 ml)", "37.9.16.6"),
    ("11020", "Anti-E tubo (monoclonal IgM, frasco gotero 5 ml)", "37.9.16.10"),
    ("11018", "Anti-e tubo (monoclonal IgM, frasco gotero 5 ml)", "37.9.16.9"),
    ("7422", "Panel eritrocitario para agrupamiento ABO inverso, 2 viales para tubos", "37.2.331.3"),
    ("16242", "Panel Reversa ABO", "37.2.398.1"),
    ("16271", "Porta Objeto", "38.4.60.1"),
    ("7237", "PORTA OBJETOS", "38.4.60.1"),
    ("14072", "Solucion Fisiologica x 1000ml", "37.16.960.5"),
    ("16243", "Suero Anti A", "37.9.16.2"),
    ("16245", "Suero Anti AB", "37.9.16.3"),
    ("16244", "Suero Anti B", "37.9.16.4"),
    ("16246", "Suero Anti D", "37.2.1.185"),
    ("21396", "Tarjeta para técnica en Gel fenotipo Rh Kell", "37.2.392.3"),
    ("16270", "Tubo con EDTA", "37.9.3.1"),
    ("11015", "Anti-A tubo (policlonal IgM/IgG, frasco gotero 10 ml)", "37.9.16.2"),
    ("11016", "Anti-B tubo (policlonal IgM/IgG, frasco gotero 10 ml)", "37.9.16.4"),
    ("11014", "Anti-D tubo blend (policlonal IgM/IgG, frasco gotero 10 ml)", "37.9.16.8"),
    ("11047", "Anti-K tubo (monoclonal IgM, frasco gotero 5 ml)", "37.9.16.11"),
    ("16157", "tubo 13 x 75 c/EDTA tapa lila x 2.5ml", "37.2.1.347"),
    ("11017", "Anti-AB tubo (policlonal IgM/IgG, frasco gotero 10 ml)", "37.9.16.3"),
    ("11046", "Anti-c (chica) tubo (monoclonal IgM, frasco gotero 5 ml)", "37.9.16.5"),
    ("16263", "Microcubetas Diaspec", "38.1.359.2"),
    ("17402", "Panel detector de anticuerpos irregulares de 2 viales para técnica en gel 2 x 10 ml", "37.2.397.2"),
    ("7421", "Panel eritrocitario para investigación de anticuerpos inesperados, 2 viales I/II para tubo", "37.2.331.2"),
    ("16241", "Panel Selector anticuerpos irregulares", "37.2.397.1"),
]

# Parecidos: hay algo casi igual; decide la usuaria si se pide o se usa el existente
CONFIRMAR = [
    ("7739", "conectores equipos para transferencia de plasma", "37.9.12.1",
     "¿Es el «CONECTOR DESCARTABLE ESTERIL»? Si es el mismo, no se pide."),
    ("12882", "Kit de Aferesis para Plaquetas", "37.2.752.1",
     "En el catálogo está «KIT DE AFERESIS DE PLAQUETA CON VIDRIO». ¿Es el mismo kit?"),
    ("11045", "ANTI-CDE tubo, frasco gotero de 5 ml", "37.9.16.7",
     "En el catálogo está «ANTI CDE X 10 ML» (10 ml, no 5). ¿Alcanza con ese o se pide el de 5 ml?"),
]

# A pedir: (especie, familia, elemento, art_desc, clasificador, códigos del hospital)
PEDIR = [
    ("38", "6", "28", "BOLSA DE EXTRACCION DE SANGRE DOBLE", "2.9.9.2", "7738"),
    ("38", "6", "28", "BOLSA DE EXTRACCION DE SANGRE SIMPLE", "2.9.9.2", "11049"),
    ("38", "6", "28", "BOLSA DE EXTRACCION DE PLASMA TIPO S-68D", "2.9.9.2", "15550"),
    ("38", "6", "28", "BOLSA DE EXTRACCION DE SANGRE TRIPLE", "2.9.9.2", "5155"),
    ("38", "6", "28", "BOLSA DE EXTRACCION DE SANGRE TRIPLE CON CPDA-1 PARA 450 ML CON BOLSA DE DERIVACION INICIAL DE 25 ML",
     "2.9.9.2", "12810"),
    ("38", "6", "28", "BOLSA DE EXTRACCION DE SANGRE QUINTUPLE CON LEUCORREDUCCION S-105LR", "2.9.9.2", "7810"),
    ("38", "6", "28", "BOLSA DE RECOLECCION DE SANGRE CON SISTEMA CERRADO PARA OBTENCION DE PLASMA RICO EN PLAQUETAS",
     "2.9.9.2", "16538, 9795"),
    ("37", "9", "10", "KIT DE AFERESIS C5L", "2.9.9.2", "15136"),
    ("37", "9", "10", "KIT DE AFERESIS PL1", "2.9.9.2", "15135"),
    ("37", "9", "16", "REACTIVO ANTI LEWIS A", "2.9.9.2", "16505"),
    ("37", "9", "16", "REACTIVO ANTI K (K MINUSCULA) MONOCLONAL IGM", "2.9.9.2", "7730"),
    ("37", "9", "15", "SOLUCION ACD FORMULA A X 750 ML", "2.9.9.2", "21455"),
    ("37", "9", "14", "EQUIPO PARA ADMINISTRACION DE SANGRE PEDIATRICO CON FILTRO (PERFUS)", "2.9.9.2", "7734, 17261"),
    ("38", "6", "69", "FILTRO DE LEUCORREDUCCION CON DERIVACION A UNA BOLSA", "2.9.5.0", "12174"),
    ("37", "2", "393", "SOLUCION LISS POTENCIADORA DE BAJA FUERZA IONICA FRASCO GOTERO X 10 ML", "2.5.1.0", "11019"),
    ("37", "2", "293", "TIPS AMARILLO 5-200 UL SIN CORONA X 1000", "2.5.2.0", "7244"),
    ("37", "2", "1", "TUBO SECO FONDO CONICO 16 X 100 MM CON TAPA", "2.5.1.0", "11050"),
    ("38", "4", "143", "TAPA PARA TUBO CONICO", "2.9.5.0", "8717"),
    ("37", "2", "105", "SOLUCION ANTICOAGULANTE A BASE DE EDTA", "2.5.1.0", "7719"),
    ("37", "16", "960", "SOLUCION FISIOLOGICA ENVASE FLEXIBLE DOBLE PICO INY. X 1000 ML", "2.5.2.0", "12482"),
]

AZUL, VERDE, AMARILLO = "FFDCE6F1", "FFD9EAD3", "FFFFF2CC"


def leer_catalogo(ruta):
    with open(ruta, encoding="utf-8") as f:
        filas = list(csv.reader(f, delimiter="|"))[1:]
    return {r[5]: r for r in filas}, {r[2]: r for r in filas}


def validar(items, elementos):
    codigos = [c for f in YA_ESTAN + CONFIRMAR for c in [f[0]]] + \
              [c.strip() for f in PEDIR for c in f[5].split(",")]
    assert len(codigos) == 51 and len(set(codigos)) == 51, (len(codigos), len(set(codigos)))
    for f in YA_ESTAN + CONFIRMAR:
        assert f[2] in items, f"{f[2]} no está en el catálogo"
    for e, fa, el, nombre, clasif, _ in PEDIR:
        clave = f"{e}.{fa}.{el}"
        assert clave in elementos, f"elemento {clave} no está en el catálogo"
        assert e in ("37", "38")
        assert elementos[clave][4].startswith(clasif), (clave, elementos[clave][4], clasif)
        assert not any(r[6].strip().upper() == nombre for r in items.values()), f"ya existe: {nombre}"


def hoja(ws, encabezado, filas, color, anchos):
    ws.append(encabezado)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor=color)
    for f in filas:
        ws.append(list(f))
    for i, a in enumerate(anchos):
        ws.column_dimensions[chr(65 + i)].width = a
    for fila in ws.iter_rows(min_row=2):
        for c in fila:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"


def main(modelo, catalogo, salida_modelo, salida_control):
    items, elementos = leer_catalogo(catalogo)
    validar(items, elementos)

    wb = openpyxl.load_workbook(modelo)
    ws = wb.active
    for i, fila in enumerate(PEDIR, 2):  # el modelo trae filas vacías con formato: no usar append
        for j, v in enumerate([fila[0], fila[1], fila[2], None, fila[3], fila[4]], 1):
            ws.cell(i, j, v)
    ws.column_dimensions["E"].width = 90
    wb.save(salida_modelo)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "RESUMEN"
    hoja(ws, ["Qué", "Cantidad"], [
        ("Artículos aprobados (hoja «2. HAY QUE AGREGAR»)", 51),
        ("Se piden en la planilla modelo (renglones)", len(PEDIR)),
        ("Ya están en el Catálogo WEB tal cual: NO se piden", len(YA_ESTAN)),
        ("Parecidos a confirmar antes de mandar", len(CONFIRMAR)),
        ("Catálogo WEB usado", "02/01/2027 (18.614 ítems)"),
        ("Todos son medicamentos o productos médicos", "Sí: rubros 37 y 38"),
    ], AZUL, [55, 30])
    hoja(wb.create_sheet("SE PIDEN"), ["Rubro.Familia.Elemento", "Elemento del catálogo", "Se pide como",
                                       "Código del hospital"],
         [(f"{e}.{fa}.{el}", elementos[f"{e}.{fa}.{el}"][3], n, cod) for e, fa, el, n, _, cod in PEDIR],
         AZUL, [20, 40, 70, 18])
    hoja(wb.create_sheet("YA ESTÁN (no se piden)"), ["Código del hospital", "Artículo", "Código en TIMBÓ",
                                                     "Cómo figura en el catálogo"],
         [(cod, art, c, items[c][6]) for cod, art, c in YA_ESTAN], VERDE, [18, 60, 16, 60])
    hoja(wb.create_sheet("A CONFIRMAR"), ["Código del hospital", "Artículo", "Parecido en TIMBÓ",
                                          "Cómo figura en el catálogo", "Pregunta", "¿Se pide?"],
         [(cod, art, c, items[c][6], p, None) for cod, art, c, p in CONFIRMAR], AMARILLO, [18, 45, 16, 45, 60, 12])
    wb.save(salida_control)
    print(f"Se piden {len(PEDIR)} · ya están {len(YA_ESTAN)} · a confirmar {len(CONFIRMAR)}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
