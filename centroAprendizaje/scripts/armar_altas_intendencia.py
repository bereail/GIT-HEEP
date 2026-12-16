"""Arma Intendencia_altas_15-12-2026.xlsx a partir de la revisión final automática de la llave «in».

Uso: python scripts/armar_altas_intendencia.py <catalogo.csv> <salida.xlsx>
  catalogo.csv: Catálogo WEB bajado con actualizar_catalogo.py (el usado fue el del 15/12/2026 17:13, 18.339 ítems).
  Entrada: timboDocumentacion/nomenclador/control_altas_intendencia_15-12-2026.json (hojas de control-altas-in.xlsx).
"""
import csv, json, os, sys
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOGO, SALIDA = sys.argv[1], sys.argv[2]
cat = {r[5]: r for r in list(csv.reader(open(CATALOGO, encoding="utf-8-sig"), delimiter="|"))[1:] if r[5]}
elementos = {}
for r in cat.values():
    elementos.setdefault(r[2], r)
d = json.load(open(os.path.join(RAIZ, "timboDocumentacion", "nomenclador", "control_altas_intendencia_15-12-2026.json"),
               encoding="utf-8"))
filas = d["PARA PEDIR EL ALTA"][1:]
por_n = {i: f for i, f in enumerate(filas, 1)}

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

# ---------------------------------------------------------------- controles
cubiertas = sorted(list(USAR) + [n for a in ALTAS for n in a[6]])
assert cubiertas == list(range(1, 101)), set(range(1, 101)) ^ set(cubiertas)
for n, (cod, _, _) in USAR.items():
    assert cod in cat, (n, cod)
for a in ALTAS:
    if not a[2].startswith("NUEVO"):
        assert a[2].split()[0] in elementos, a[2]
    sub = [r for r in cat.values() if r[1].startswith(a[1] + " - ")]
    assert sub, a[1]


def nombre_sub(codigo):
    return next(r[1] for r in cat.values() if r[1].startswith(codigo + " - "))


def nombre_rubro(codigo):
    return next(r[0] for r in cat.values() if r[0].startswith(codigo + " - "))


# ---------------------------------------------------------------- libro
wb = openpyxl.Workbook()
NEGRITA = Font(bold=True)
COLORES = {"verde": "D9EAD3", "azul": "DDEBF7", "amarillo": "FFF2CC", "rojo": "F4CCCC", "gris": "EEEEEE"}


def hoja(titulo, encabezados, filas, anchos, colores=None, primera=False):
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


# Resumen
n_usar = len(USAR)
n_items_alta = sum(len(a[6]) for a in ALTAS)
resumen = [
    ["Servicio", "Intendencia (llave «in»)"],
    ["Revisión final automática", "control-altas-in.xlsx (15/12/2026 16:44), 100 artículos «para pedir el alta»"],
    ["Catálogo WEB usado", "Bajado de nuevo el 15/12/2026 a las 17:13: 18.339 ítems, igual que el del control. "
                           "Comparación repetida: mismo resultado y todos los códigos sugeridos siguen existiendo."],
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
hoja("RESUMEN", ["Dato", "Valor"], resumen, [26, 120], primera=True)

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
    grilla.append([i, nombre_rubro(ru), nombre_sub(sub), ele, nombre, inciso, ppal, parc, subp, unidad, "---", "No",
                   cubre, control, "", "", ""])
    colores.append("amarillo" if nuevo else "verde")
hoja("GRILLA PARA CARGAR",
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
hoja("USAR CÓDIGO EXISTENTE",
     ["Código del hospital", "Artículo del hospital", "Código en el Catálogo WEB", "Ítem del catálogo",
      "Objeto del gasto", "Especificación sugerida (al pedir la compra)", "Nota"],
     usar, [12, 50, 14, 50, 22, 44, 60], ["azul"] * len(usar))

# Revisar
fuera = [r[1] for r in d["REVISAR (POSIBLES ERRORES)"][1:] if r[0].startswith("«No es de nuestro")]
revisar = [
    [1, "MUY IMPORTANTE", f"{len(fuera)} artículos quedaron como «No es de nuestro servicio» y ningún otro servicio "
     "los tiene: si de verdad son de Intendencia, nadie los va a pedir. Muchos parecen de Intendencia: papel higiénico, "
     "toallas de papel, bolsas de polipropileno, vasos descartables, desodorante de ambiente, detergente desinfectante, "
     "guantes de limpieza, pilas/baterías, nylon cristal, cinta de papel.",
     "Confirmar con el servicio antes de enviar. Lista completa: " + " · ".join(fuera)],
    [2, "Respuestas distintas", "Recargas de extintor: el mismo artículo quedó «Hay que cargar» con un código y «Queda "
     "fuera» con otro (ABC 1/5/10 kg, HALON 5 kg). Además 4 figuran también en MANTENIMIENTO.",
     "No cambia el alta (todas van con 502.3.61.1), pero hay que decidir quién las pide: Intendencia o Mantenimiento."],
    [3, "Respuestas distintas", "REPARACION AUTOFREGADORA SCRUBBER S-17: cód. 15540 «Hay que cargar» y cód. 21832 «Queda fuera».",
     "Es el mismo servicio: se pide una sola vez (fila de la grilla de máquinas de limpieza)."],
    [4, "Respuestas distintas", "Bolsas rojas/negras/cadavéricas y «BOLSA CUBRE OBITO CON CREMALLERA»: unas «Ya están» y "
     "otras parecidas «Queda fuera».", "Confirmar que las que quedaron fuera son duplicados de la base de compras."],
    [5, "Agrupación automática equivocada", "La hoja «SE PUEDEN PEDIR COMO UNO» junta «BOTAS DE GOMA» con hilos en cono "
     "y «PALA LARGO»/«ALTURA EXTENSIBLE» con artículos distintos.", "No usarla: la grilla de esta planilla ya agrupa bien."],
    [6, "A confirmar", "Frenos vehículo oficial (502.2.7.1): ¿es el servicio o los repuestos?", "Si son repuestos: 18.2.11 / 18.2.13."],
    [7, "A confirmar", "Hidrolavado (505.12.4.1 HIDROLAVADO DE PAREDES): ¿es de paredes?", "Si es de otra cosa, sumar un alta."],
    [8, "A confirmar", "Cambio de aceite y filtros: elegir 502.2.13.1 (automóvil), .2 (camioneta) o .3 (minibús).", ""],
    [9, "A confirmar", "Polvo químico para reposición: ¿se compra suelto o va con la recarga?", "Con la recarga: 502.3.61.1. Suelto: alta."],
    [10, "A confirmar", "Cuerina (6.1.23.1 dice «color oscuro sin felpa») y cepillo planchita (13.1.22.1 cepillo de madera).",
     "Si no sirven, pedir el alta."],
    [11, "A confirmar", "Verificación técnica vehicular: puede ser una tasa y no un servicio de mantenimiento.",
     "Confirmar el objeto del gasto antes de cargarla."],
]
hoja("REVISAR ANTES DE ENVIAR", ["N°", "Tipo", "Qué pasa", "Qué hacer"], revisar, [5, 22, 80, 90],
     ["rojo"] + ["amarillo"] * (len(revisar) - 1))

# Paso a paso (el del sistema)
sys.path.insert(0, RAIZ)
from app.services.control_altas import PASO_A_PASO  # noqa: E402
ref = "«Alta de bienes para el Hospital — servicio Intendencia»"
hoja("PASO A PASO", ["Paso", "N°", "Qué hacer"], [[a, b, c.format(referencia=ref)] for a, b, c in PASO_A_PASO], [10, 8, 120])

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
hoja("LOS 100 ARTÍCULOS", ["N°"] + [f"(original) {e}" for e in original_enc] +
     ["DECISIÓN FINAL", "Código a usar / elemento del alta", "Especificación sugerida", "Nota"],
     todos, [5] + [16] * len(original_enc) + [30, 50, 40, 50], col_todos)

# Los «No es de nuestro servicio» sin dueño, para confirmar con el servicio
filas_fuera = [[i, r[1], r[2], ""] for i, r in enumerate(
    (r for r in d["REVISAR (POSIBLES ERRORES)"][1:] if r[0].startswith("«No es de nuestro")), 1)]
hoja("NO ES DE NUESTRO SERVICIO", ["N°", "Artículo", "Detalle (original)", "¿Es de Intendencia? (completar con el servicio)"],
     filas_fuera, [5, 60, 70, 30], ["rojo"] * len(filas_fuera))

# Las hojas del Excel original, tal cual
NOMBRES_ORIG = {"PARA PEDIR EL ALTA": "ORIG PARA PEDIR EL ALTA", "REVISAR (POSIBLES ERRORES)": "ORIG REVISAR POSIBLES ERRORES",
                "SE PUEDEN PEDIR COMO UNO": "ORIG SE PUEDEN PEDIR COMO UNO", "CÓMO SE HIZO": "ORIG CÓMO SE HIZO"}
for titulo, filas_o in d.items():
    nombre = NOMBRES_ORIG.get(titulo, ("ORIG " + titulo)[:31])
    hoja(nombre, filas_o[0], filas_o[1:], [24] * len(filas_o[0]), ["gris"] * (len(filas_o) - 1))

# Orden de pestañas
orden = ["RESUMEN", "REVISAR ANTES DE ENVIAR", "NO ES DE NUESTRO SERVICIO", "GRILLA PARA CARGAR", "USAR CÓDIGO EXISTENTE",
         "LOS 100 ARTÍCULOS", "PASO A PASO"]
wb._sheets = [wb[t] for t in orden] + [s for s in wb._sheets if s.title not in orden]

# Nada se pierde: cada hoja original copiada completa
for titulo, filas_o in d.items():
    nombre = NOMBRES_ORIG.get(titulo, ("ORIG " + titulo)[:31])
    copia = [["" if v is None else str(v) for v in r] for r in wb[nombre].iter_rows(values_only=True)]
    assert copia == filas_o, titulo
assert len(todos) == len(filas) == 100

wb.save(SALIDA)
print("usar:", n_usar, "| altas:", len(ALTAS), "filas de grilla, cubren", n_items_alta, "| revisar:", len(revisar))
print("fuera sin dueño:", len(fuera))
