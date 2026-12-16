"""Datos y helpers compartidos de la clasificación manual de Intendencia (llave «in»,
15-16/12/2026): los usan armar_altas_intendencia.py y armar_planilla_intendencia_estados.py.

Entrada: timboDocumentacion/nomenclador/revision_nomenclador_por_servicio/intendencia/control_altas_intendencia_15-12-2026.json
(hojas de control-altas-in.xlsx, 100 artículos «para pedir el alta»).
"""
import csv
import json
import os

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- usar código existente
# n° de fila del Excel original -> (código ítem del catálogo, especificación, nota)
USAR = {
    1: ("13.1.47.1", "", "Apareció hoy en el Catálogo WEB: ya no hace falta pedirlo."),
    2: ("22.19.8.15", "De hierro, reforzada", ""),
    3: ("13.1.6.1", "Reforzado, 12 L aprox.", ""),
    4: ("7.1.2.2", "", "Es el mismo artículo."),
    5: ("13.1.21.1", "1,80 m, con rosca", ""),
    6: ("13.1.21.1", "Con rosca", "Lo cargó el servicio sin código del hospital."),
    7: ("13.1.21.1", "1,20 m, con rosca", ""),
    8: ("13.1.21.1", "1,50 m, con rosca", ""),
    9: ("502.2.13.1", "Vehículo oficial", "Elegir según el vehículo: .1 automóvil, .2 camioneta, .3 minibús."),
    10: ("13.1.37.1", "Cepillo sin cabo", ""),
    11: ("13.1.31.1", "Líquida natural, para piso de madera, frasco x 900 ml aprox.", ""),
    12: ("7.4.2.1", "Descarne de cuero", "La sugerencia automática era «delantal para soldar con plomo»: no corresponde."),
    13: ("4.2.5.1", "ABC x 1 kg", "La sugerencia automática era «carro para matafuegos»: no corresponde."),
    14: ("4.2.5.1", "BC x 20 kg", "Ídem."),
    15: ("4.2.5.1", "BC x 5 kg", "Ídem."),
    16: ("40.3.8.9", "Para podadora de altura Lusqtoff LP27", ""),
    17: ("502.2.7.1", "Frenos de vehículo oficial", "Si se compran los repuestos (no el servicio): 18.2.11 pastillas / 18.2.13 discos."),
    18: ("505.12.4.1", "", "Confirmar que es hidrolavado de paredes; si es de otra cosa, pedir el alta."),
    19: ("8.1.1.3", "En cono x 4000 m aprox., 100 % algodón, para máquina de coser industrial", "La sugerencia automática era la máquina de coser."),
    21: ("13.1.8.1", "Concentración 100 g/L. Presentar certificados.", "La sugerencia automática era 37.6.4 (medicamento): es lavandina de limpieza."),
    22: ("13.1.15.1", "Paquete de 10 rollos x 70 g", ""),
    23: ("4.1.31.1", "Forestal", "La sugerencia automática era 38.1.374 (máscara médica): no corresponde."),
    24: ("22.1.4.2", "Con cabo largo", ""),
    25: ("502.3.61.1", "Polvo químico para reposición", "Va dentro del servicio de recarga. Si se compra el polvo suelto, pedir el alta."),
    30: ("6.1.9.1", "Lienzo puro algodón, 1,60 m de ancho, resistente al cloro y al agua caliente", ""),
    31: ("6.1.9.1", "Lienzo puro algodón, 2,40 m de ancho, resistente al cloro y al agua caliente", ""),
    33: ("13.1.1.1", "Puro algodón, sin filamentos plásticos, tipo consorcio, 60 x 70 cm aprox.", ""),
    34: ("4.2.5.2", "", "Es el mismo artículo."),
    35: ("502.3.61.1", "Extintor ABC x 10 kg", "Repetido con el cód. 14648: va una sola vez."),
    36: ("502.3.61.1", "Extintor ABC x 5 kg", ""),
    37: ("502.3.61.1", "Extintor HALON x 5 kg", "Repetido con el cód. 8285: va una sola vez."),
    38: ("502.3.61.1", "Extintor ABC x 10 kg", "Repetido con el cód. 16411."),
    39: ("502.3.61.1", "Extintor HALON x 5 kg", "Repetido con el cód. 16412."),
    40: ("502.3.61.1", "Extintor ABC x 1 kg", ""),
    41: ("502.3.61.1", "Extintor ABC x 20 kg", ""),
    42: ("13.1.2.1", "De goma reforzado, 40 cm aprox.", "La sugerencia automática era «contenedor para residuos»."),
    43: ("13.1.2.1", "De goma reforzado, 50 cm aprox.", "Ídem."),
    44: ("13.1.2.1", "De goma reforzado, 80 cm aprox.", "Ídem."),
    45: ("30.1.1.3", "Para motor 2 tiempos", ""),
    50: ("18.2.8.4", "Para desmalezadora", "La sugerencia automática era una bujía urológica."),
    56: ("22.4.5.4", "De costura, 1,50 m", "La sugerencia automática era «armario»."),
    57: ("13.1.22.1", "Tipo «planchita», cerdas duras, con agarradera", "Confirmar que sirve; si no, pedir el alta."),
    63: ("13.1.7.1", "Neutro, para máquina lavadora de pisos", ""),
    64: ("13.1.4.1", "De paja de guinea, 5 hilos", ""),
    65: ("13.1.4.1", "Plástica, tipo domiciliaria, sin cabo", ""),
    66: ("13.1.44.1", "Con cabo a rosca", "El ítem dice 40 cm: si se usa otra medida, ponerla en la especificación."),
    67: ("4.2.5.4", "HCFC x 5 kg", "Haloclean es el agente HCFC 123."),
    68: ("30.2.1.2", "Para puntera de desmalezadora", ""),
    70: ("13.1.33.1", "Cremoso, tipo «Cif», x 750 g", ""),
    71: ("13.1.11.1", "Líquido", "La sugerencia automática era «jabón líquido»."),
    72: ("22.1.7.1", "Hoja de 50/60 cm", "La sugerencia automática era «hojas de bisturí»."),
    74: ("13.1.39.1", "Plástica, con mango largo", ""),
    76: ("13.1.12.1", "Perfumina líquida", "Lo cargó el servicio sin código del hospital."),
    77: ("13.1.3.1", "De techo, plástico", ""),
    78: ("502.3.61.1", "Extintor HALON x 2,5 kg", ""),
    79: ("502.3.61.1", "Extintor BC x 20 kg", ""),
    80: ("502.3.61.1", "Extintor BC x 5 kg", ""),
    81: ("502.3.61.1", "Extintor CO2 x 5 kg", ""),
    83: ("502.3.52.1", "Motoguadaña", "La sugerencia automática era «mallas para reparación de defectos parietales»."),
    84: ("502.3.52.1", "Podadora de altura Lusqtoff", ""),
    90: ("18.2.34.1", "Para arreglo de movilidad", ""),
    91: ("22.1.150.1", "Rollo, para desmalezadora", ""),
    92: ("13.1.2.1", "Reforzado, aluminio y goma, liviano, 100/80 cm", ""),
    93: ("502.3.52.1", "Service y cambio de cabezal de motoguadaña", ""),
    97: ("6.1.23.1", "Para forrar colchones, 1,40/1,60 m de ancho", "El ítem dice «color oscuro sin felpa»: si no sirve, pedir el alta."),
}

# ---------------------------------------------------------------- altas
# (rubro, subrubro, elemento — código si existe o «NUEVO: …», nombre del ítem a pedir, objeto, unidad, n° de filas que cubre)
ALTAS = [
    ("13", "13.1", "NUEVO: MOPA", "ARMAZON / BASTIDOR PARA MOPA BARREDORA", "2.9.1.0", "UNIDAD", [46, 47]),
    ("13", "13.1", "NUEVO: MOPA", "REPUESTO PARA MOPA BARREDORA", "2.9.1.0", "UNIDAD", [88, 89]),
    ("13", "13.1", "NUEVO: MOPA", "MOPA HUMEDA (MECHUDO) SIN CABO", "2.9.1.0", "UNIDAD", [58, 59]),
    ("13", "13.1", "NUEVO: SOPAPA DESTAPADORA", "SOPAPA DESTAPADORA DE GOMA", "2.9.1.0", "UNIDAD", [29]),
    ("13", "13.1", "NUEVO: PAÑO DE MICROFIBRA", "PAÑO DE MICROFIBRA PARA LIMPIEZA", "2.9.1.0", "UNIDAD", [75]),
    ("13", "13.1", "13.1.6 BALDE DE PLASTICO", "BALDE DOBLE CON ESCURRIDOR Y CARRO", "2.9.1.0", "UNIDAD", [49]),
    ("6", "6.1", "6.1.24 TELA MILUSOS", "TELA MILUSOS", "2.2.1.0", "METRO", [32]),
    ("6", "6.1", "NUEVO: TELA FISELINA", "TELA FISELINA", "2.2.1.0", "METRO", [95, 96]),
    ("6", "6.1", "NUEVO: TELA TUL", "TELA TUL", "2.2.1.0", "METRO", [98]),
    ("6", "6.1", "NUEVO: TELA IMPERMEABLE", "TELA IMPERMEABLE TIPO SILVER", "2.2.1.0", "METRO", [94]),
    ("6", "6.1", "NUEVO: VELLON SILICONADO", "VELLON SILICONADO", "2.2.1.0", "KILOGRAMO", [100]),
    ("8", "8.1", "8.1.1 HILO", "HILO DE POLIESTER EN CONO", "2.2.1.0", "UNIDAD", [20]),
    ("8", "8.1", "NUEVO: CORTAHILACHAS", "CORTAHILACHAS (DESCOSEDOR)", "2.9.9.2", "UNIDAD", [61]),
    ("4", "4.2", "NUEVO: MANOMETRO PARA MATAFUEGO", "MANOMETRO PARA MATAFUEGO", "2.9.6.0", "UNIDAD", [73]),
    ("22", "22.20", "22.20.19 REPUESTO PARA DESMALEZADORA", "CABEZAL DE CORTE PARA MOTOGUADAÑA", "2.9.6.0", "UNIDAD", [51]),
    ("22", "22.20", "22.20.19 REPUESTO PARA DESMALEZADORA", "CAJA DE ENGRANAJES PARA DESMALEZADORA", "2.9.6.0", "UNIDAD", [52]),
    ("22", "22.20", "22.20.19 REPUESTO PARA DESMALEZADORA", "CARRETEL PARA DESMALEZADORA", "2.9.6.0", "UNIDAD", [55]),
    ("22", "22.20", "22.20.19 REPUESTO PARA DESMALEZADORA", "CUCHILLA DE CORTE PARA DESMALEZADORA DE MANO", "2.9.6.0", "UNIDAD", [62]),
    ("22", "22.21", "NUEVO: REPUESTO PARA MOTOSIERRA", "CADENA PARA MOTOSIERRA", "2.9.6.0", "UNIDAD", [53, 54]),
    ("22", "22.1", "22.1.19 TIJERA DE PODAR", "TIJERA DE PODAR EN ALTURA EXTENSIBLE", "2.7.5.0", "UNIDAD", [99]),
    ("60", "60.1", "NUEVO: AUTOFREGADORA DE PISOS", "AUTOFREGADORA DE PISOS ELECTRICA", "4.3.9.0", "UNIDAD", [48]),
    ("60", "60.1", "NUEVO: REPUESTO PARA AUTOFREGADORA", "REPUESTO PARA AUTOFREGADORA DE PISOS", "2.9.6.0", "UNIDAD", [60, 86, 87]),
    ("502", "502.3", "NUEVO: MANTENIMIENTO Y REPARACION DE MAQUINAS DE COSER", "MANTENIMIENTO Y REPARACION DE MAQUINAS DE COSER", "3.3.3.0", "SERVICIO", [26, 27, 28]),
    ("502", "502.3", "NUEVO: MANTENIMIENTO Y REPARACION DE MAQUINAS DE LIMPIEZA", "MANTENIMIENTO Y REPARACION DE AUTOFREGADORA DE PISOS", "3.3.3.0", "SERVICIO", [82]),
    ("502", "502.3", "502.3.52 REPARACION DE DESMALEZADORA", "REPARACION DE TRACTOR CORTACESPED", "3.3.3.0", "SERVICIO", [85]),
    ("502", "502.2", "NUEVO: VERIFICACION TECNICA VEHICULAR", "VERIFICACION TECNICA VEHICULAR (VTV)", "3.3.2.0", "SERVICIO", [69]),
]

# ---------------------------------------------------------------- revisar antes de enviar
# El punto 1 (MUY IMPORTANTE, los artículos «fuera sin dueño») se arma aparte con
# fila_fuera_dinamica(), porque depende de la lista fuera_sin_dueno(d).
REVISAR_FIJO = [
    [2, "Respuestas distintas", "Recargas de extintor (ABC 1/5/10 kg, HALON 5 kg): para el mismo tipo de recarga, el "
     "servicio a veces cargó un artículo que dio «Hay que pedir el alta» y otras veces uno parecido que dio «Ya está». "
     "No es un error de código: todas van igual, con 502.3.61.1 (ya está en la hoja 4). El problema es otro: estas "
     "mismas recargas también las pide Mantenimiento.",
     "Decidir quién pide la recarga de matafuegos: Intendencia o Mantenimiento (para no pedirla duplicada)."],
    [3, "Mismo trámite cargado dos veces", "REPARACIÓN AUTOFREGADORA SCRUBBER S-17: el servicio la cargó dos veces, con "
     "dos códigos internos distintos (15540 y 21832) — uno dio «Hay que pedir el alta» y el otro «Ya está». Es un solo "
     "trámite, no dos servicios diferentes.",
     "No pedirla dos veces: ya está contemplada una sola vez en la fila de la grilla de reparación de máquinas de limpieza."],
    [4, "Respuestas distintas en artículos parecidos", "Bolsas de residuos (rojas, negras) y la «BOLSA CUBRE OBITO CON "
     "CREMALLERA»: algunas variantes dieron «Ya están» (tienen código) y otras muy parecidas dieron «Queda fuera».",
     "Confirmar que las que quedaron fuera son el mismo artículo repetido (no una bolsa distinta que haga falta pedir)."],
    [5, "Una hoja del sistema no sirve acá", "El sistema armó por su cuenta una hoja llamada «SE PUEDEN PEDIR COMO UNO» "
     "que agrupa artículos sin relación entre sí (botas de goma con hilo de coser, por ejemplo): la agrupación automática "
     "se equivocó.",
     "No usar esa hoja. La agrupación correcta para pedir el alta es la de la hoja 4 (HAY QUE PEDIR EL ALTA), armada a mano."],
    [6, "A confirmar con el servicio", "Frenos de vehículo oficial: el código 502.2.7.1 es el SERVICIO completo de "
     "frenos (mano de obra + repuestos). Falta saber si Intendencia compra ese servicio completo, o si a veces compra "
     "solo los repuestos sueltos (pastillas, discos) sin el service.",
     "Si compran el servicio completo: 502.2.7.1 (ya está bien). Si compran solo repuestos: pastillas 18.2.11 / discos 18.2.13."],
    [7, "A confirmar con el servicio", "Hidrolavado: el código 505.12.4.1 es específicamente «hidrolavado de paredes». "
     "Falta confirmar que el hidrolavado que pide Intendencia es de paredes y no de otra cosa (veredas, vehículos, etc.).",
     "Si es de paredes: 505.12.4.1 (ya está bien). Si es de otra cosa, hay que pedir el alta de un código nuevo."],
    [8, "A confirmar con el servicio", "Cambio de aceite y filtros: hay 3 códigos distintos según el vehículo — "
     "502.2.13.1 automóvil, .2 camioneta, .3 minibús. Falta saber a qué vehículo oficial corresponde cada pedido.",
     "Elegir el código según el tipo de vehículo antes de cargar el pedido."],
    [9, "A confirmar con el servicio", "Polvo químico para matafuegos: si viene incluido dentro del servicio de "
     "recarga, ya está cubierto por 502.3.61.1. Pero si Intendencia a veces compra el polvo suelto (para rellenar ellos "
     "mismos, sin tercerizar la recarga), es un artículo distinto.",
     "Si va con la recarga: 502.3.61.1 (ya está bien). Si se compra suelto, pedir el alta de un código nuevo."],
    [10, "A confirmar con el servicio", "Cuerina y cepillo «planchita»: el código de cuerina existente dice «color "
     "oscuro, sin felpa» — falta confirmar que es la que usa Intendencia. El cepillo planchita existente es de cerdas "
     "sobre base de madera — falta confirmar que coincide con el que compran.",
     "Si coinciden tal cual están descriptos: usar esos códigos. Si no, pedir el alta de uno nuevo."],
    [11, "A confirmar con el servicio", "Verificación Técnica Vehicular (VTV): en muchos casos es una TASA que se paga "
     "(como una patente), no un servicio que se contrata — si es así, el objeto del gasto es otro, no «servicio».",
     "Confirmar si es tasa o servicio antes de cargarla, para no pedir el alta con el objeto del gasto equivocado."],
]

# ---------------------------------------------------------------- quedaron afuera, agrupados por parecido
# (nombre del grupo, posiciones 1-90 dentro de la lista fuera_sin_dueno(), en ese orden)
GRUPOS_AFUERA = [
    ("Pilas y baterías", [12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26]),
    ("Bolsas de polipropileno", [28, 29, 30, 31, 32, 33, 34, 35, 36, 90]),
    ("Vehículos oficiales (reparaciones y repuestos)", [38, 44, 68, 69, 72, 79, 80, 81, 88, 89]),
    ("Papel descartable (higiénico y toallas)", [62, 63, 74, 75, 84]),
    ("Sanitizantes / antisépticos de piel y manos", [2, 58, 76, 77, 78]),
    ("Antiparras y anteojos de protección", [3, 4, 5, 6, 7]),
    ("Insumos para esterilización / autoclave", [9, 42, 48]),
    ("Vasos descartables", [86, 87]),
    ("Detergentes y desinfectantes de superficies", [51, 52]),
    ("Desodorante de ambiente", [49, 50]),
    ("Nylon cristal", [59, 60]),
    ("Desincrustante para caldera", [46, 47]),
    ("Extintores (pintura y reparación de válvula)", [65, 70]),
    ("Sillas de ruedas", [82, 83]),
    ("Servicios fúnebres / morgue", [27, 85]),
    ("Residuos", [1, 8]),
    ("Cintas de papel / técnicas", [41, 61]),
    ("Sueltos (sin un grupo claro)", [10, 11, 37, 39, 40, 43, 45, 53, 54, 55, 56, 57, 64, 66, 67, 71, 73]),
]


def validar_grupos_afuera():
    cubiertas = sorted(n for _, ns in GRUPOS_AFUERA for n in ns)
    assert cubiertas == list(range(1, 91)), set(range(1, 91)) ^ set(cubiertas)


COLORES = {"verde": "D9EAD3", "azul": "DDEBF7", "amarillo": "FFF2CC", "rojo": "F4CCCC", "gris": "EEEEEE"}
NEGRITA = Font(bold=True)


def cargar(catalogo_csv):
    """(cat, elementos, d, por_n) a partir del catálogo del día y el JSON de control."""
    cat = {r[5]: r for r in list(csv.reader(open(catalogo_csv, encoding="utf-8-sig"), delimiter="|"))[1:] if r[5]}
    elementos = {}
    for r in cat.values():
        elementos.setdefault(r[2], r)
    d = json.load(open(os.path.join(RAIZ, "timboDocumentacion", "nomenclador", "revision_nomenclador_por_servicio",
                   "intendencia", "control_altas_intendencia_15-12-2026.json"), encoding="utf-8"))
    filas = d["PARA PEDIR EL ALTA"][1:]
    por_n = {i: f for i, f in enumerate(filas, 1)}
    return cat, elementos, d, por_n


def nombre_sub(cat, codigo):
    return next(r[1] for r in cat.values() if r[1].startswith(codigo + " - "))


def nombre_rubro(cat, codigo):
    return next(r[0] for r in cat.values() if r[0].startswith(codigo + " - "))


def validar(cat, elementos):
    cubiertas = sorted(list(USAR) + [n for a in ALTAS for n in a[6]])
    assert cubiertas == list(range(1, 101)), set(range(1, 101)) ^ set(cubiertas)
    for n, (cod, _, _) in USAR.items():
        assert cod in cat, (n, cod)
    for a in ALTAS:
        if not a[2].startswith("NUEVO"):
            assert a[2].split()[0] in elementos, a[2]
        sub = [r for r in cat.values() if r[1].startswith(a[1] + " - ")]
        assert sub, a[1]


def fuera_sin_dueno(d):
    """Los 90 artículos que Intendencia marcó «no es nuestro servicio» y no
    están en la bodega de ningún otro servicio (ver app/services/control_altas.py,
    aviso «huerfano»)."""
    return [r[1] for r in d["REVISAR (POSIBLES ERRORES)"][1:] if r[0].startswith("«No es de nuestro")]


def fila_fuera_dinamica(fuera, hoja_detalle):
    """hoja_detalle: nombre de la hoja de este mismo libro donde está el detalle
    artículo por artículo (no se repiten acá los 90 nombres en una sola celda)."""
    return [1, "MUY IMPORTANTE", f"{len(fuera)} artículos quedaron como «No es de nuestro servicio» y ningún otro servicio "
            "los tiene: si de verdad son de Intendencia, nadie los va a pedir. Muchos parecen de Intendencia: papel higiénico, "
            "toallas de papel, bolsas de polipropileno, vasos descartables, desodorante de ambiente, detergente desinfectante, "
            "guantes de limpieza, pilas/baterías, nylon cristal, cinta de papel.",
            f"Confirmar con el servicio antes de enviar. Detalle artículo por artículo en la hoja «{hoja_detalle}»."]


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
