"""Genera el LC-01, el LC-03 y el LC-12 a partir de un «Reporte de Pedido»
(el .html que exporta el sistema de pedidos internos del hospital), para
cualquier servicio. Parte de plantillas ya oficiales, vacías, guardadas en
`recursos/archivos/formularios_lc/`; solo completa los datos, nunca toca el
diseño del formulario. Del pedido sale lo que cambia (fecha, sector, sector
destino, renglones, total); lo que depende de cada licitación (características,
modalidad, fundamento) se completa a mano en el Word, salvo que el circuito
traiga sus datos fijos (`fijo`, ej. `recursos/neumo_oxigenoterapia.json` para
/neumo).

El Reporte de Pedido es un .html que el sistema de pedidos arma siempre con
la misma forma general (encabezado con N° de pedido, una fila con
Solicitante/Sector/Sector destino/Fecha pedido, una tabla de renglones con 5
columnas, Comentarios y Responsable del servicio) pero puede variar en
detalles menores de maquetado de una exportación a otra — por eso el parser
busca por estructura (texto en negrita como etiqueta, filas de 5 celdas con
la primera numérica) en vez de por clases CSS exactas.
"""
import copy
import os
import re
from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser

import docx
from docx.enum.text import WD_BREAK

CARPETA_MODELOS = os.path.join(os.path.dirname(__file__), "..", "recursos", "archivos", "formularios_lc")
LC01_LC03_MODELO = os.path.join(CARPETA_MODELOS, "LC01_LC03_modelo.docx")
LC02_MODELO = os.path.join(CARPETA_MODELOS, "LC02_modelo.docx")
LC12_MODELO = os.path.join(CARPETA_MODELOS, "LC12_modelo.docx")
# /neumo siempre licita entre los mismos dos proveedores de oxigenoterapia
# (Air Liquide y Praxair): esta nómina ya los trae cargados por defecto.
LC12_NEUMO_MODELO = os.path.join(CARPETA_MODELOS, "LC12_neumo_modelo.docx")


class ErrorReportePedido(ValueError):
    pass


# --------------------------------------------------------------- parser ---

class _ParserTablas(HTMLParser):
    """Junta el HTML en una lista de filas de tabla; cada fila es una lista de
    celdas, y cada celda trae por separado su texto en negrita (la etiqueta,
    ej. «Solicitante») y su texto normal (el valor) — en este Reporte de
    Pedido ambos suelen compartir la misma celda. No le importan atributos ni
    clases: solo la estructura real de tr/td/b, para tolerar variaciones de
    export de una exportación a otra."""

    def __init__(self):
        super().__init__()
        self.filas = []
        self._fila_actual = None
        self._celda_negrita = None
        self._celda_normal = None
        self._negrita = 0

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self._fila_actual = []
        elif tag == "td":
            self._celda_negrita = []
            self._celda_normal = []
        elif tag == "b":
            self._negrita += 1
        elif tag == "br" and self._celda_normal is not None:
            self._celda_normal.append("\n")

    def handle_endtag(self, tag):
        if tag == "tr" and self._fila_actual is not None:
            self.filas.append(self._fila_actual)
            self._fila_actual = None
        elif tag == "td" and self._celda_normal is not None:
            negrita = "".join(self._celda_negrita).strip()
            normal = "".join(self._celda_normal).strip()
            if self._fila_actual is not None:
                self._fila_actual.append((negrita, normal))
            self._celda_negrita = self._celda_normal = None
        elif tag == "b" and self._negrita:
            self._negrita -= 1

    def handle_data(self, data):
        if self._celda_normal is None:
            return
        if self._negrita:
            self._celda_negrita.append(data)
        else:
            self._celda_normal.append(data)


def _a_decimal(texto):
    """'349.932,0000' / '$349.932,00' -> Decimal('349932.00')"""
    limpio = re.sub(r"[^\d,.-]", "", texto or "")
    limpio = limpio.replace(".", "").replace(",", ".")
    try:
        return Decimal(limpio)
    except InvalidOperation:
        return None


def _moneda(valor):
    texto = f"{valor:,.2f}"
    return texto.replace(",", "§").replace(".", ",").replace("§", ".")


def parsear_reporte_pedido(html_bytes):
    """Devuelve un dict con numero, solicitante, sector, sector_destino,
    fecha_pedido, renglones ([{numero, detalle, cantidad, precio_unitario,
    subtotal}]), comentarios, responsable_servicio y total."""
    texto_html = html_bytes.decode("windows-1252", errors="replace") if isinstance(html_bytes, bytes) \
        else html_bytes
    parser = _ParserTablas()
    parser.feed(texto_html)

    m = re.search(r"Pedido\s*N[°ºo.]*\s*(\d+)", texto_html, re.IGNORECASE)
    if not m:
        raise ErrorReportePedido("No encontré «Pedido N° …» en el archivo: ¿es un Reporte de Pedido real?")
    numero = m.group(1)

    datos = {"numero": numero, "solicitante": "", "sector": "", "sector_destino": "", "fecha_pedido": "",
             "renglones": [], "comentarios": "", "responsable_servicio": "", "total": None}

    etiquetas = {"solicitante": "solicitante", "sector": "sector", "sector destino": "sector_destino",
                 "fecha pedido": "fecha_pedido"}

    for idx_fila, fila in enumerate(parser.filas):
        # metadata: la etiqueta y el valor comparten la misma celda («<b>Solicitante</b> Jesica Villarreal»)
        for negrita, normal in fila:
            clave = etiquetas.get(negrita.strip().lower().rstrip(":"))
            if clave:
                datos[clave] = normal.strip()

        # responsable del servicio: la etiqueta va en esta fila, el nombre en la celda de abajo
        # (la fila de la firma trae una celda vacía y después el nombre, no alineado por columna)
        if any(neg.strip().lower().rstrip(":") == "responsable del servicio" for neg, _ in fila) \
                and idx_fila + 1 < len(parser.filas):
            fila_siguiente = parser.filas[idx_fila + 1]
            valor = next((normal.strip() for _, normal in fila_siguiente if normal.strip()), "")
            if valor:
                datos["responsable_servicio"] = valor

        # renglones: fila de 5 celdas de texto plano (sin etiquetas en negrita), la primera un número entero
        if len(fila) == 5 and not any(neg for neg, _ in fila):
            primero = fila[0][1].strip()
            if primero.isdigit():
                cantidad = _a_decimal(fila[2][1])
                precio = _a_decimal(fila[3][1])
                subtotal = _a_decimal(fila[4][1])
                datos["renglones"].append({
                    "numero": int(primero), "detalle": re.sub(r"\s+", " ", fila[1][1]).strip(),
                    "cantidad": int(cantidad) if cantidad == cantidad.to_integral_value() else cantidad,
                    "precio_unitario": precio, "subtotal": subtotal,
                })

        # total general: fila con una sola celda no vacía, que parsea como número grande
        if datos["total"] is None and fila:
            candidatos = [normal for _, normal in fila if normal.strip()]
            if len(candidatos) == 1 and re.match(r"^[\d.,]+$", candidatos[0].strip()):
                valor = _a_decimal(candidatos[0])
                if valor and datos["renglones"] and valor >= max(r["subtotal"] or 0 for r in datos["renglones"]):
                    datos["total"] = valor

        # comentarios: fila con «Comentarios» en negrita en una celda; el texto va en la fila de abajo
        if any(neg.strip().lower() == "comentarios" for neg, _ in fila) and idx_fila + 1 < len(parser.filas):
            siguiente = parser.filas[idx_fila + 1]
            texto = " ".join(normal for _, normal in siguiente if normal.strip())
            if texto:
                datos["comentarios"] = texto.strip()

    if not datos["renglones"]:
        raise ErrorReportePedido("No encontré ningún renglón en la tabla del pedido.")
    if datos["total"] is None:
        datos["total"] = sum((r["subtotal"] or 0 for r in datos["renglones"]), Decimal("0"))

    # Comentarios: vive en párrafos sueltos, fuera de cualquier tabla
    m = re.search(r"<b>\s*Comentarios\s*</b>.*?<p[^>]*>(.*?)</p>", texto_html, re.S | re.I)
    if m:
        datos["comentarios"] = re.sub(r"<[^>]+>", "", m.group(1)).strip()

    return datos


# ----------------------------------------------------------- generación ---

def _clonar_filas(tabla, fila_molde_idx, cuantas_mas):
    molde = tabla.rows[fila_molde_idx]._tr
    anterior = molde
    for _ in range(cuantas_mas):
        nueva = copy.deepcopy(molde)
        anterior.addnext(nueva)
        anterior = nueva


def _marcar(parrafo, texto):
    for r in parrafo.runs:
        if r.text.strip() == texto:
            r.bold = True
            r.underline = True
            return True
    return False


def generar_lc01(datos, destinatario, fecha, utilizacion=""):
    """`utilizacion` va en «Utilización Prevista» de cada renglón; vacío, se
    completa a mano."""
    d = docx.Document(LC01_LC03_MODELO)
    # el documento modelo trae LC-01 y LC-03 juntos; para el LC-01 solo
    # dejamos la primera tabla y cortamos ahí (se sirve aparte del LC-03).
    t = d.tables[0]
    cab = t.rows[1].cells[0]
    cab.paragraphs[0].add_run(fecha)
    cab.paragraphs[1].add_run(" " + destinatario)

    renglones = datos["renglones"]
    _clonar_filas(t, 4, len(renglones) - 1)
    for fila, r in zip(t.rows[4:4 + len(renglones)], renglones):
        fila.cells[0].paragraphs[0].add_run(str(r["cantidad"]))
        fila.cells[1].paragraphs[0].add_run(r["detalle"])
        if utilizacion:
            fila.cells[4].paragraphs[0].add_run(utilizacion)

    # sacamos la segunda tabla (LC-03) y lo que haya alrededor: este archivo es solo el LC-01
    tbl2 = d.tables[1]._tbl
    tbl2.getparent().remove(tbl2)
    for p in list(d.paragraphs):
        if not p.text.strip():
            p._p.getparent().remove(p._p)

    return d


def generar_lc03(datos, area_solicitante, fecha, fijo=None, unidad=""):
    """`fijo` son los datos ya redactados de un circuito puntual (ej. el
    sub-dict `lc03_generador` de neumo_oxigenoterapia.json: características,
    modalidad, servicios adicionales y fundamento). Sin `fijo`, solo se
    completan fecha, área, renglones y total; el resto queda para el Word."""
    fijo = fijo or {}
    d = docx.Document(LC01_LC03_MODELO)

    # sacamos la tabla del LC-01: este archivo es solo el LC-03
    tbl1 = d.tables[0]._tbl
    tbl1.getparent().remove(tbl1)

    t = d.tables[0]
    cab = t.rows[1].cells[0]
    cab.paragraphs[0].add_run(fecha)
    cab.paragraphs[1].add_run(" " + area_solicitante)

    renglones = datos["renglones"]
    numeros = [str(i) for i in range(1, len(renglones) + 1)]
    _clonar_filas(t, 4, len(renglones) - 1)
    for fila, r, numero in zip(t.rows[4:4 + len(renglones)], renglones, numeros):
        p = fila.cells[0].paragraphs[0]
        p.clear()
        p.add_run(numero)
        fila.cells[1].paragraphs[0].add_run(str(r["cantidad"]))
        if unidad:
            fila.cells[2].paragraphs[0].add_run(unidad)
        fila.cells[4].paragraphs[0].add_run(r["detalle"])
        especif = fijo.get("especificaciones_por_renglon", {}).get(str(r["numero"]), "")
        if especif:
            fila.cells[7].paragraphs[0].add_run(especif)
        fila.cells[8].paragraphs[0].add_run("$" + _moneda(r["precio_unitario"]))

    corrido = len(renglones) - 1
    moneda = t.rows[7 + corrido].cells[0]
    p = moneda.paragraphs[0]
    _marcar(p, "Peso")
    p.add_run(" $" + _moneda(datos["total"]))

    if fijo:
        carac_izq = t.rows[10 + corrido].cells[0]
        carac_der = t.rows[10 + corrido].cells[6]
        for i, valor in enumerate(fijo["caracteristicas_si_no"]):
            _marcar(carac_der.paragraphs[i], valor)
        carac_izq.paragraphs[2].add_run(" " + fijo["normas_calidad"])
        carac_izq.paragraphs[5].add_run(" " + fijo["bienes_obs"])

        modal = t.rows[12 + corrido].cells[0]
        _marcar(modal.paragraphs[0], "SI")
        modal.paragraphs[0].add_run(" " + fijo["entregas_frecuencia"])
        modal.paragraphs[1].add_run(fijo["plazo_entrega"])
        modal.paragraphs[2].add_run(fijo["lugar_entrega"])
        _marcar(modal.paragraphs[3], "SI")
        modal.paragraphs[4].add_run(fijo["plazo_pago"])
        modal.paragraphs[5].add_run(fijo["forma_cotizacion"])
        _marcar(modal.paragraphs[6], "SI")
        _marcar(modal.paragraphs[7], "NO")
        _marcar(modal.paragraphs[8], "NO")

        serv = t.rows[14 + corrido].cells[0]
        _marcar(serv.paragraphs[0], "SI")
        serv.paragraphs[0].add_run(" " + fijo["garantia_obs"])
        _marcar(serv.paragraphs[1], "SI")
        serv.paragraphs[1].add_run(" " + fijo["servicio_tecnico_obs"])

        _marcar(t.rows[16 + corrido].cells[0].paragraphs[0], "NO")

        t.rows[18 + corrido].cells[0].paragraphs[0].add_run(fijo["fundamento"])

    # salto de página al principio por si este LC-03 se pega después de otro contenido
    if d.paragraphs:
        d.paragraphs[0].add_run().add_break(WD_BREAK.PAGE)

    return d


def generar_lc02(datos, area_solicitante, fecha):
    """Igual que el LC-03: completa fecha, área, renglones y total a partir
    del Reporte de Pedido. La planilla trae 36 renglones en blanco; si el
    pedido tiene más, se clonan filas (si tiene menos, las de más quedan
    vacías). Características específicas, modalidad, servicios adicionales y
    fundamento quedan para completar a mano (no salen del pedido)."""
    d = docx.Document(LC02_MODELO)
    d.paragraphs[0].add_run(fecha)
    d.paragraphs[1].add_run(area_solicitante)

    t = d.tables[0]
    renglones = datos["renglones"]
    if len(renglones) > 36:
        _clonar_filas(t, 37, len(renglones) - 36)
    for fila, r, numero in zip(t.rows[2:2 + len(renglones)], renglones, range(1, len(renglones) + 1)):
        p = fila.cells[0].paragraphs[0]
        p.clear()
        p.add_run(str(numero))
        fila.cells[1].paragraphs[0].add_run(str(r["cantidad"]))
        fila.cells[3].paragraphs[0].add_run(r["detalle"])
        fila.cells[5].paragraphs[0].add_run(_moneda(r["precio_unitario"]))

    fila_total = t.rows[2 + max(len(renglones), 36)]
    fila_total.cells[5].paragraphs[0].add_run(_moneda(datos["total"]))
    return d


def generar_lc12(fecha, modelo=LC12_MODELO):
    """Solo completa la fecha; la nómina de oferentes queda en blanco para
    cargarla a mano (varía de una licitación a otra). `modelo` permite usar
    una nómina con proveedores ya cargados por defecto (ver LC12_NEUMO_MODELO)."""
    d = docx.Document(modelo)
    t = d.tables[0]
    cab = t.rows[1].cells[3]
    cab.paragraphs[0].add_run(fecha)
    return d
