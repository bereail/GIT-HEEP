"""Completa la planilla modelo oficial (Modelo_Solic_Artículos_Faltantes_Nomenclador.xlsx) con los
51 artículos de «2. HAY QUE AGREGAR» de Hemoterapia_reunion_30-12-2026.xlsx.

Clasificación (especie/familia/elemento/Clasificador de Gastos) sacada a mano, artículo por
artículo, del Catálogo WEB real del 30/12/2026 (instance/catalogo/catalogo_20261230-095758.csv) —
NO del candidato automático bruto del Buscador (que para varios de estos artículos elegía mal: p.
ej. «ANTI-D» 37.2.343 para TODOS los antisueros, o «SUERO ANTI SALMONELLA» 37.2.175 para los sueros
de grupo sanguíneo, ambos descartados ya en la sesión anterior por no corresponder). Hallazgo clave:
existe una familia dedicada «37.9 - INSUMOS DE LABORATORIO PARA HEMOTERAPIA» (18 elementos) que el
Buscador no usaba bien, y el elemento genérico «37.2.174 ANTISUERO» para los antisueros de grupo
sanguíneo sin elemento propio por antígeno.

Dos artículos del hospital (cód. 16538 y 9795) son el MISMO pedido de alta («Bolsa de recolección
para Plasma Rico en Plaquetas», cargado dos veces por el hospital): va una sola vez.

Para lo que no tiene un elemento confiable en el catálogo, queda sin «elemento» (columna vacía) —
igual que se hizo con Intendencia — para que Nomenclador decida el número; especie/familia sí se
completan porque el rubro general no es dudoso.
"""
import os
import sys

import openpyxl

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# nombre tal cual en «HAY QUE AGREGAR» -> (especie, familia, elemento o None, clasificador de gastos)
CLASIFICACION = {
    "Aguja Fistula 16G": (38, 6, 70, "2.9.5.0"),
    "Anti-C tubo. Reactivo hemotipificador Anti-C (mayuscula) de origen monoclonal. Formulado con anticuerpos de tipo IgM. Uso recomendado para placa y tubo. Frasco gotero por 5 ml.": (37, 2, 174, "2.5.1.0"),
    "Anti-E tubo. Reactivo hemotipificador Anti-E de origen monoclonal. Formulado con anticuerpos de tipo IgM.Uso recomendado para tecnica en placa y tubo. Frasco gotero de 5 ml.": (37, 2, 174, "2.5.1.0"),
    "Anti-e tubo.Reactivo hemotipificador Anti-e de origen monoclonal. Formulado con anticuerpos de tipo IgM. Uso recomendado para tecnica en placa y tubo. Frasco gotero 5 ml.": (37, 2, 174, "2.5.1.0"),
    "bolsa de extraccion doble": (38, 6, 28, "2.9.9.2"),
    "Bolsa de extraccion simple": (38, 6, 28, "2.9.9.2"),
    "Bolsa extraccion de Plasma  Tipo S-68D": (38, 6, 28, "2.9.9.2"),
    "BOLSAS DE EXTRACCION TRIPLE": (38, 6, 28, "2.9.9.2"),
    "conectores equipos para transferencia de plasma": (37, 9, 12, "2.9.9.2"),
    "Kit de aferesis C5L": (37, 2, 752, "2.5.1.0"),
    "Kit de Aferesis para Plaquetas": (37, 2, 752, "2.5.1.0"),
    "Kit de aferesis PL1": (37, 2, 752, "2.5.1.0"),
    "Panel eritrocitario para agrupamiento ABO Inversor para 2 viales para tubos": (37, 2, 342, "2.5.1.0"),
    "Panel Reversa ABO": (37, 2, 398, "2.5.1.0"),
    "Porta Objeto": (38, 4, 60, "2.9.5.0"),
    "PORTA OBJETOS": (38, 4, 60, "2.9.5.0"),
    "Reactivo Anti Lewis- a": (37, 2, 174, "2.5.1.0"),
    "Solucion Fisiologica x 1000ml": (37, 16, 960, "2.5.2.0"),
    "Suero Anti A": (37, 2, 174, "2.5.1.0"),
    "Suero Anti AB": (37, 2, 174, "2.5.1.0"),
    "Suero Anti B": (37, 2, 174, "2.5.1.0"),
    "Suero Anti D": (37, 2, 174, "2.5.1.0"),
    "tapa para tubo conico": (37, 9, None, "2.9.9.2"),
    "Tarjeta para técnica en Gel fenotipo Rh Kell": (37, 2, 392, "2.5.1.0"),
    "TIPS AMARILLO 5-200ul sin corona X 1000": (38, 6, 48, "2.9.5.0"),
    "Tubo con EDTA": (37, 9, 3, "2.9.9.2"),
    "Tubos Secos fondo conico 16*100 MM con tapa": (37, 9, 1, "2.9.9.2"),
    "- Bolsa de recolección de sangre con sistema cerrado para la obtención de Plasma Rico en Plaquetas": (38, 6, None, "2.9.9.2"),
    "Anti-A tubo.Reactivo hemoclasificador Anti-A de origen policlonal.Formulado con anticuerpos de tipo IgM/IgG. Uso recomendado para la tecnica en placa y tubo. Frasco gotero 10 ml.": (37, 2, 174, "2.5.1.0"),
    "Anti-B tubo.Reactivo hemoclasificador Anti-B de origen policlonal. Formulado con anticuerpos de tipo IgM/IgG. Uso recomendado para la tecnica en placa y tubo. Frasco gotero de 10 ml.": (37, 2, 174, "2.5.1.0"),
    "Anti-D tubo Reactivo hemoclasificador Anti-D de origen policlonal.Formulado con anticuerpos de tipo IgM/IgG.Blend. uso recomendado para la tecnica en placa y tubo. Frasco Gotero de 10 ml.": (37, 2, 174, "2.5.1.0"),
    "Anti-K tubo. Reactivo hemoclasificador anti-Kell de origen monoclonal.Formulado con anticuerpos de tipo IgM.Uso recomendado para tecnica de tubo y placa.Frasco gotero 5 ml.": (37, 2, 174, "2.5.1.0"),
    "Bolsa para recolección de sangre con sistema cerrado para la obtención de Plasma Rico en Plaquetas.": None,  # duplicado del anterior: se omite
    "Solucion fisiologica de Cl Na 1000 cc doble pico": (37, 16, 960, "2.5.2.0"),
    "tubo 13 x 75 c/EDTA tapa lila x 2.5ml": (37, 9, 3, "2.9.9.2"),
    "ACD 750ml": (37, 9, 15, "2.9.9.2"),
    "Anti-AB tubo. Reactivohemoclasificador Anti-AB de origen policlonal. Formulado con anticuerpos de tipo IgM/IgG. Uso recomendado para la tecnica en placa y tubo. Frasco gotero por 10 ml.": (37, 2, 174, "2.5.1.0"),
    "ANTI-c (chica) tubo. Reactivo hemoclasificador Anti-c (chica) de origen monoclonal.Formulado con anticuerpos Ig M. Uso recomendado para tecnica en tubo y placa.Frasco gotero por 5 ml.": (37, 2, 174, "2.5.1.0"),
    "ANTI-CDE tubo.Reactivo hemoclasificador Anti-CDE de origen policlonal.Formulado con anticuerpos de tipo IgM/IgG.Uso recomendado para la tecnica en placa y tubo.frasco gotero de 5 ml.": (37, 2, 174, "2.5.1.0"),
    "bolsa quintuple con leucorreduccion S-105LR": (38, 6, 28, "2.9.9.2"),
    "Bolsas de extraccion triples con CPDA-1 para 450 cc, con bolsa de derivacion inicial de 25cc": (38, 6, 28, "2.9.9.2"),
    "Equipo para la administracion de sangre pediatrico con filtros flexibles o rigidos": (37, 9, 14, "2.9.9.2"),
    "Filtro de leuco reduccion con derivacion a una bolsa": (38, 6, 69, "2.9.5.0"),
    "LISS solucion/aditivo.Solucion potenciadora de adiccion, de baja fuerza ionica empleada en pruebas inmunohematologicas de compatibilidad,deteccion e identificacion de anticuerpos.Frasco gotero de 10 ml.": (37, 2, 743, "2.5.1.0"),
    "Microcubetas Diaspec": (38, 1, 359, "2.9.5.0"),
    "Panel detector de anticuerpos irregulares de 2 viales para técnica en gel 2x 10ml": (37, 2, 342, "2.5.1.0"),
    "Panel Eritrocitaio para investigacion de anticuerpos inesperados para 2 viales I/II para tubo": (37, 2, 342, "2.5.1.0"),
    "Panel Selector anticuerpos irregulares": (37, 2, 342, "2.5.1.0"),
    "Perfus para la administracion de sangre pediatrico con filtros flexibles o rigidos": (37, 9, 14, "2.9.9.2"),
    "Reactivo K minuscula hemotipificador de origen monoclonal IGM": (37, 2, 174, "2.5.1.0"),
    "solucion anticoagulante a base de EDTA": (37, 9, None, "2.9.9.2"),
}


def main(ruta_reunion, ruta_modelo, ruta_salida):
    wb_reunion = openpyxl.load_workbook(ruta_reunion, data_only=True)
    ws = wb_reunion["2. HAY QUE AGREGAR"]
    nombres = [row[0] for row in ws.iter_rows(min_row=2, values_only=True)]

    wb = openpyxl.load_workbook(ruta_modelo)
    hoja = wb[wb.sheetnames[0]]

    fila = 2
    omitidos, sin_clasificar = [], []
    for nombre in nombres:
        clave = CLASIFICACION.get(nombre, "FALTA")
        if clave is None:
            omitidos.append(nombre)
            continue
        if clave == "FALTA":
            sin_clasificar.append(nombre)
            especie = familia = elemento = clasificador = None
        else:
            especie, familia, elemento, clasificador = clave
        hoja.cell(row=fila, column=1, value=especie)
        hoja.cell(row=fila, column=2, value=familia)
        hoja.cell(row=fila, column=3, value=elemento)
        hoja.cell(row=fila, column=4, value=nombre.strip(" -").upper())
        hoja.cell(row=fila, column=5, value=None)   # art_desc: vacío (no es Farmacia/SUFYD)
        hoja.cell(row=fila, column=6, value=clasificador)
        fila += 1

    wb.save(ruta_salida)
    print(f"Filas cargadas: {fila - 2} | omitidas (duplicado): {len(omitidos)} | sin clasificar: {len(sin_clasificar)}")
    for n in omitidos:
        print("  OMITIDA (duplicado):", n[:80])
    for n in sin_clasificar:
        print("  SIN CLASIFICAR:", n[:80])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
