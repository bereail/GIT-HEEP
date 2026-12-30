"""Planilla de reunión de Depósito (30/12/2026), mismo criterio de 2 hojas que Hemoterapia
(«Quedó afuera» y «Hay que agregar»), a partir de la exportación completa del panel
(revision_por_servicio_deposito_2026-12-30.xlsx, hojas «PEDIR EL ALTA EN CATALOGO WEB»,
«NO CORRESPONDEN», «NO SON DE ESTE SERVICIO» y «NO SE USAN»).

Criterio (a pedido de la usuaria: «incluí todos los que quedaron afuera», sin filtrar):
- «Quedó afuera»: TODO lo de «NO SON DE ESTE SERVICIO» (con el servicio que sí lo reclama, si
  hay alguno) + TODO lo de «NO SE USAN».
- «Hay que agregar»: «PEDIR EL ALTA EN CATALOGO WEB» (no está en el catálogo o el código
  propuesto es otro artículo) + «NO CORRESPONDEN» (el servicio dijo que el código propuesto no
  corresponde → hay que agregarlo igual).

Suma, a pedido de la usuaria (30/12): rechequeo de «Hay que agregar» contra el Catálogo WEB
actualizado de HOY (no el que ya traía la exportación) por si algo apareció después, y agrupación
de los que se podrían pedir como UN solo genérico (mismo método que Intendencia/Hemoterapia,
`control_altas.agrupar`), con la aclaración al costado de cada fila agrupada.

Uso: python scripts/armar_planilla_deposito_v2.py <revision_por_servicio_deposito...xlsx> <salida.xlsx> <catalogo.csv>
"""
import os
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.services import control_altas  # noqa: E402

COLORES = {"amarillo": "FFF2CC", "rojo": "F4CCCC", "gris": "EEEEEE", "azul": "DDEBF7"}
NEGRITA = Font(bold=True)
SERVICIO = "Depósito"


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


def construir(entrada, salida, catalogo_csv):
    wb_in = openpyxl.load_workbook(entrada, data_only=True)
    catalogo = control_altas.leer_completo(catalogo_csv)
    buscador = control_altas.Buscador(catalogo)

    # -------------------------------------------------- 1. quedó afuera
    filas_afuera, col_afuera = [], []

    for row in wb_in["NO SON DE ESTE SERVICIO"].iter_rows(min_row=2, values_only=True):
        _servicio, bodegas, tambien_en, cod_interno, cod_articulo, desc = row[:6]
        nota = f"No es de {SERVICIO}" + (f" — también figura en: {tambien_en}" if tambien_en else
                                          " — ningún otro servicio lo tiene en su lista")
        filas_afuera.append([desc, cod_interno, nota, ""])
        col_afuera.append("rojo" if not tambien_en else "")

    for row in wb_in["NO SE USAN"].iter_rows(min_row=2, values_only=True):
        _servicio, bodegas, tambien_en, cod_interno, cod_articulo, desc = row[:6]
        nota = "Ya no se usa" + (f" — también figura en: {tambien_en}" if tambien_en else "")
        filas_afuera.append([desc, cod_interno, nota, ""])
        col_afuera.append("")

    # -------------------------------------------------- 2. hay que agregar
    # OJO: «NO CORRESPONDEN» NO es una lista aparte — es la misma «PEDIR EL ALTA EN CATALOGO WEB»
    # vista desde la respuesta que dio el servicio (170 de sus 183 artículos tienen ahí la razón
    # por la que el código propuesto no corresponde). Sumarlas como listas separadas duplicaba
    # 170 artículos y rompía la agrupación (cadenas espurias por transitividad). Se arma una sola
    # vez por código interno, cruzando el detalle de ambas hojas.
    detalle_no_corresponde = {}
    for row in wb_in["NO CORRESPONDEN"].iter_rows(min_row=2, values_only=True):
        _servicio, bodegas, tambien_en, cod_interno, cod_articulo, desc, cod_propuesto, desc_timbo = row[:8]
        detalle_no_corresponde[cod_interno] = (cod_propuesto, desc_timbo)

    agregar = []   # [nombre, cod_interno, nota_base, color_base]
    for row in wb_in["PEDIR EL ALTA EN CATALOGO WEB"].iter_rows(min_row=2, values_only=True):
        _servicio, que_hacer, cod_interno, desc, bodegas, cod_propuesto = row[:6]
        nota = que_hacer + (f" (cód. propuesto: {cod_propuesto}, no sirve tal cual)" if cod_propuesto else "")
        color = ""
        if cod_interno in detalle_no_corresponde:
            cod_prop2, desc_timbo = detalle_no_corresponde[cod_interno]
            nota = "El código propuesto no corresponde: hay que agregarlo igual"
            if cod_prop2:
                nota += f" (se había sugerido {cod_prop2} «{desc_timbo}», no es lo mismo)"
            color = "amarillo"
        agregar.append([desc, cod_interno, nota, color])

    # Rechequeo contra el Catálogo WEB de HOY: ¿apareció algo parecido después de la exportación?
    apareció = 0
    for f in agregar:
        candidatos = buscador.buscar(f[0]) or []
        fuerte = next((c for c in candidatos if c["pct"] >= 80 and c["misma_medida"]), None)
        if fuerte:
            item = catalogo[fuerte["codigo"]]
            f[2] = (f"⚠ Posible YA ESTÁ en el Catálogo WEB de hoy: {fuerte['codigo']} «{item[3]} — {item[6]}» "
                    f"({fuerte['pct']}% parecido) — confirmar antes de pedirlo. " + f[2])
            f[3] = "azul"
            apareció += 1

    # Agrupación: los que se podrían pedir como UN genérico (≥2 palabras de verdad en común).
    # Salvaguarda: con listas grandes y heterogéneas, el método (unión por pares) puede encadenar
    # artículos sin relación real por transitividad (A se parece a B, B a C, pero A y C no tienen
    # nada que ver) y armar un «grupo» gigante sin sentido — ya pasó con Hemoterapia/Intendencia.
    # Un grupo real de «se puede pedir como uno» es de pocas variantes (medidas, colores): se
    # descarta cualquier grupo de más de 20 miembros, es señal de cadena espuria, no de un
    # genérico de verdad.
    # Además del tamaño, se filtra por COHESIÓN real: todo miembro tiene que compartir al menos
    # 2 palabras de verdad con el nombre genérico del grupo (no solo, por transitividad, con OTRO
    # miembro cualquiera). Sin este chequeo quedan mezclas como «CINTA HILERA DE ALGODÓN» con
    # «CINTA PARA CAMINAR... GIMNASIO» (comparten únicamente la palabra «cinta») o «DETERGENTE
    # DESINFECTANTE» con «FIJADOR SPRAY PARA CABELLOS» y «GUANTE DE NITRILO» (sin nada en común).
    filas_para_agrupar = [{"nombre": f[0], "codigo": f[1]} for f in agregar]
    grupos = []
    for g in control_altas.agrupar(filas_para_agrupar, buscador, catalogo):
        if len(g["miembros"]) > 20:
            continue
        clave_nombre = control_altas._clave(g["nombre"])
        if len(clave_nombre) < 2:
            continue
        if all(len(clave_nombre & control_altas._clave(m)) >= 2 for m in g["miembros"]):
            grupos.append(g)
    grupo_de = {}
    for g in grupos:
        for cod in g["codigos"]:
            grupo_de[cod] = g

    filas_agregar, col_agregar = [], []
    for nombre, cod_interno, nota, color in agregar:
        g = grupo_de.get(cod_interno)
        if g:
            aclaracion = f"Se podría pedir junto con los otros {len(g['miembros']) - 1} de este grupo, como «{g['nombre']}»"
            if g["existentes"]:
                aclaracion += f" — OJO: el Catálogo WEB ya tiene «{g['existentes'][0]['texto']}»: puede alcanzar sin pedir el alta"
            nota = f"{nota} — {aclaracion}" if nota else aclaracion
            if not color:
                color = "amarillo"
        filas_agregar.append([nombre, cod_interno, nota, ""])
        col_agregar.append(color)

    resumen = [
        ["Para qué es esta planilla", f"Repasar junto con {SERVICIO}, en la reunión, lo que todavía "
         "necesita una decisión. Se completa ahí mismo."],
        ["1. QUEDÓ AFUERA", f"{len(filas_afuera)} artículos: los que el control marcó «no es de "
         f"{SERVICIO}» (diga o no qué otro servicio sí lo tiene) y los que {SERVICIO} respondió que "
         "ya no usa."],
        ["2. HAY QUE AGREGAR", f"{len(filas_agregar)} artículos sin código en el Catálogo WEB: los que "
         f"no están de ninguna forma, y los que tenían un código sugerido que {SERVICIO} confirmó que "
         f"no corresponde. Rechequeados contra el Catálogo WEB de hoy ({len(catalogo)} ítems): "
         f"{apareció} tienen un parecido fuerte que podría ya cubrirlos (en azul). En amarillo: "
         f"los agrupables entre sí (misma aclaración al costado) y los del código descartado."],
    ]

    wb = openpyxl.Workbook()
    hoja(wb, "RESUMEN", ["Dato", "Valor"], resumen, [30, 120], ["gris", "rojo", "amarillo"], primera=True)
    hoja(wb, "1. QUEDÓ AFUERA", ["Artículo", "Código interno", "Nota", "¿Se pide igual?"],
         filas_afuera, [60, 14, 70, 16], col_afuera)
    hoja(wb, "2. HAY QUE AGREGAR", ["Artículo", "Código interno", "Nota", "¿Se pide?"],
         filas_agregar, [60, 14, 90, 12], col_agregar)
    wb.save(salida)
    print(f"{SERVICIO}: afuera {len(filas_afuera)} | a agregar {len(filas_agregar)} | "
          f"posible ya en catálogo {apareció} | grupos {len(grupos)}")


if __name__ == "__main__":
    construir(sys.argv[1], sys.argv[2], sys.argv[3])
