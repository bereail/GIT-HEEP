"""Planilla de reunión de Depósito (02/01/2027), con el mismo formato que la de Hemoterapia que
quedó como final (Hemoterapia_reunion_30-12-2026.xlsx): RESUMEN + «1. QUEDÓ AFUERA» + «2. HAY QUE
AGREGAR», sin dudas ni «ya están».

Entrada: control-altas-deposito.xlsx (revisión final automática, ya comparada contra el Catálogo
WEB del 02/01/2027).
  - 1. QUEDÓ AFUERA = «No es de nuestro servicio», pero nadie más lo tiene (hoja REVISAR), con la
    nota del control y, si corresponde, «Quedó fuera, pero «…» sí se usa». Como son cientos, van
    agrupados por tipo (primera palabra del nombre, en singular; dos palabras si la primera sola no
    dice nada: «PORTA AGUJA», «AIRE ACONDICIONADO») para decidir por grupo, y dentro de cada tipo se
    juntan los que solo cambian en medida, talle o número: se podrían pedir como uno (genérico +
    Especificación). Los tipos con un solo artículo van al final, en «OTROS».
  - 2. HAY QUE AGREGAR = hoja «PARA PEDIR EL ALTA», en el mismo orden; nota solo si el control
    marcó un posible repetido.

Uso: python scripts/armar_planilla_deposito_reunion.py <control-altas-deposito.xlsx> <salida.xlsx>
"""
import re
import sys
import unicodedata
from collections import defaultdict

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

GRIS, GRIS_CLARO, ROJO, AMARILLO = "FFD0D0D0", "FFEEEEEE", "FFF4CCCC", "FFFFF2CC"
ROJO_FUERTE, CELESTE = "FFE6A8A8", "FFDDEBF7"

# Primeras palabras que solas no dicen qué es: el tipo lleva también la segunda
DOS_PALABRAS = {"PORTA", "AIRE", "PAR", "JUEGO", "SET", "CAJA", "EQUIPO", "REPUESTO", "REPARACION", "CONFECCION",
                "PIE", "CORTA", "KIT", "MESA", "CARRO", "MAQUINA", "FUENTE", "BOMBA"}
# Lo que cambia entre variantes del mismo artículo (además de los números). «CON»/«SIN» no: cambian el artículo
VARIANTE = set("CM MM MTS MT M L LT LTS LITROS KG GR G ML CC TALLE TALLES N NRO NO X APROX MICR MICRONES V VOLTS "
               "W AH MAH HZ PULGADAS DE DEL LA EL EN Y P PARA TIPO O SIMILAR MEDIDA MEDIDAS".split())


def palabras(texto):
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z0-9 ]", " ", t).split()


def singular(p):
    # tipeos y formas distintas del mismo tipo que aparecen en la lista
    p = {"BOLS": "BOLSA", "PARES": "PAR", "TIEJRA": "TIJERA", "PORTAGUJA": "PORTA AGUJA", "PORTAGUJAS": "PORTA AGUJA",
         "PERIOSTOMO": "PERIOSTOTOMO", "ARNES": "ARNES"}.get(p, p)
    if p == "ARNES" or " " in p:
        return p
    if len(p) > 4 and p[-3:] in ("RES", "LES", "NES", "DES"):
        return p[:-2]
    return p[:-1] if len(p) > 4 and p.endswith("S") else p


def tipo(nombre):
    ps = palabras(nombre) or ["?"]
    t = singular(ps[0])
    resto = [p for p in ps[1:] if p not in VARIANTE]
    return f"{t} {singular(resto[0])}" if t in DOS_PALABRAS and resto else t


def base(nombre):
    return " ".join(singular(p) for p in palabras(nombre) if not re.search(r"\d", p) and p not in VARIANTE)


def agrupar(afuera):
    """Filas de «1. QUEDÓ AFUERA»: (fila, color, negrita). Devuelve también cuántos tipos y
    cuántos grupos «como uno» quedaron."""
    por_tipo = defaultdict(list)
    for f in afuera:
        por_tipo[tipo(f[0])].append(f)
    grandes = sorted((t for t in por_tipo if len(por_tipo[t]) > 1), key=lambda t: (-len(por_tipo[t]), t))
    sueltos = sorted((f for t in por_tipo if len(por_tipo[t]) == 1 for f in por_tipo[t]), key=lambda f: f[0].upper())
    filas, como_uno = [], 0
    for t in grandes:
        filas.append(((t, f"{len(por_tipo[t])} artículos", None, None, None), ROJO_FUERTE, True))
        por_base = defaultdict(list)
        for f in por_tipo[t]:
            por_base[base(f[0])].append(f)
        juntos = sorted((b for b in por_base if len(por_base[b]) > 1), key=lambda b: (-len(por_base[b]), b))
        for b in juntos:
            como_uno += 1
            for j, f in enumerate(sorted(por_base[b], key=lambda f: f[0].upper())):
                etiqueta = f"{b} ({len(por_base[b])}: cambia solo medida, talle o número)" if j == 0 else ""
                filas.append((("", etiqueta, f[0], f[1], None), CELESTE, False))
        for f in sorted((f for b in por_base if len(por_base[b]) == 1 for f in por_base[b]), key=lambda f: f[0].upper()):
            filas.append((("", "", f[0], f[1], None), ROJO, False))
    filas.append((("OTROS", f"{len(sueltos)} artículos, uno de cada tipo", None, None, None), ROJO_FUERTE, True))
    filas += [(("", "", f[0], f[1], None), ROJO, False) for f in sueltos]
    return filas, len(grandes), como_uno


def pintar(celdas, color):
    for c in celdas:
        c.fill = PatternFill("solid", fgColor=color)


def hoja(ws, encabezado, filas, anchos, color=None):
    """`filas`: tuplas, o (tupla, color, negrita) para pintar fila por fila."""
    ws.append(encabezado)
    for c in ws[1]:
        c.font = Font(bold=True)
    pintar(ws[1], GRIS)
    for f in filas:
        fila, col, negrita = f if isinstance(f[0], tuple) else (f, color, False)
        ws.append(list(fila))
        if col:
            pintar(ws[ws.max_row], col)
        if negrita:
            for c in ws[ws.max_row]:
                c.font = Font(bold=True)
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

    filas_afuera, n_tipos, como_uno = agrupar(afuera)
    assert sum(1 for f, _, n in filas_afuera if not n) == len(afuera)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "RESUMEN"
    hoja(ws, ["Dato", "Valor"], [
        ("ARTICULOS PARA SOLICITAR EL ALTA EN TIMBO", None),
        ("1. QUEDÓ AFUERA", f"{len(afuera)} artículos que el servicio marcó «no es de Depósito» y que ningún otro "
                            f"servicio tiene en su lista, agrupados en {n_tipos} tipos + «OTROS»: se decide por grupo "
                            "(«¿Se pide igual?» en la fila del tipo). En celeste, {como_uno} grupos que cambian solo en "
                            "medida, talle o número: se podrían pedir como uno (genérico + Especificación)."
                            .replace("{como_uno}", str(como_uno))),
        ("2. HAY QUE AGREGAR", f"{len(pedir)} artículos sin código en el Catálogo WEB, tal como quedaron en «PARA "
                               "PEDIR EL ALTA» del control que completó el servicio."),
    ], [30, 120])
    ws["A2"].font = Font(bold=True)
    pintar([ws["A2"]], GRIS_CLARO)
    pintar(ws[3], ROJO)
    pintar(ws[4], AMARILLO)
    hoja(wb.create_sheet("1. QUEDÓ AFUERA"), ["Tipo", "Se podrían pedir como uno", "Artículo", "Nota",
                                              "¿Se pide igual?"], filas_afuera, [24, 40, 65, 45, 14])
    hoja(wb.create_sheet("2. HAY QUE AGREGAR"), ["Ítem a pedir / artículo del hospital", "Código del hospital",
                                                 "Nota", "¿Se pide?"], pedir, [65, 14, 65, 12])
    wb.save(salida)
    print(f"Depósito: afuera {len(afuera)} en {n_tipos} tipos + OTROS, {como_uno} grupos como uno | "
          f"hay que agregar {len(pedir)}")


if __name__ == "__main__":
    construir(sys.argv[1], sys.argv[2])
