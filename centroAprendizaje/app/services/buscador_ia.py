"""Buscador con IA del Catálogo WEB (solo admin).

La usuaria escribe en texto libre qué artículo quiere cargar y el buscador lo
busca en la última copia del Catálogo WEB POR COMPRENSIÓN (sinónimos, jerga,
descripciones largas), no solo por parecido de letras. Tres pasos:
1. Claude propone términos de búsqueda: sinónimos, nombres técnicos y cómo
   podría estar escrito en el catálogo.
2. Esos términos (y el texto original) se buscan con el buscador local de
   `control_altas` (rápido y sin costo).
3. Claude ordena los candidatos encontrados por relevancia, con % y motivo.

Usa la API de Anthropic: necesita ANTHROPIC_API_KEY en el entorno del
servidor (/etc/timbo-capacitaciones.env) y conexión a internet. Sin la clave,
`disponible()` da False y la pantalla muestra solo la búsqueda local (paso 2
con el texto original). Solo LEE el catálogo: no cambia nada.
"""
import json
import os

from app.services import catalogo_diario as cd
from app.services import control_altas as ca

MODELO = "claude-opus-5-5"
MAX_TERMINOS = 12
MAX_CANDIDATOS = 60      # lo que se le manda a Claude para ordenar
MAX_RESULTADOS = 15
MAX_TEXTO = 500          # caracteres del pedido de la usuaria

_cache = {"ruta": None, "mtime": None, "catalogo": None, "buscador": None}


def disponible():
    """True si hay clave de API y la librería está instalada."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return False
    try:
        import anthropic  # noqa: F401
    except ImportError:
        return False
    return True


def _catalogo(instancia):
    """(catálogo completo, Buscador) de la última copia; en memoria mientras
    no cambie el archivo (armar el índice de ~17.800 ítems lleva un rato)."""
    ruta = cd.ultima_copia(instancia)
    if not ruta:
        return None, None
    mtime = os.path.getmtime(ruta)
    if _cache["ruta"] != ruta or _cache["mtime"] != mtime:
        catalogo = ca.leer_completo(ruta)
        _cache.update(ruta=ruta, mtime=mtime, catalogo=catalogo, buscador=ca.Buscador(catalogo))
    return _cache["catalogo"], _cache["buscador"]


def _ficha(codigo, fila, pct=None, motivo=""):
    return {"codigo": codigo, "elemento": fila[3], "item": fila[6], "rubro": fila[0], "familia": fila[1],
            "codigo_elemento": fila[2], "objeto_gasto": fila[4], "pct": pct, "motivo": motivo}


def candidatos(textos, buscador, limite=MAX_CANDIDATOS):
    """Búsqueda local de varios textos juntos: {código: mejor % de parecido},
    del más parecido al menos. Por cada texto se toman los primeros, así un
    término raro no queda tapado por uno muy común."""
    mejores = {}
    por_texto = max(10, limite // max(1, len(textos)))
    for texto in textos:
        for h in (buscador.buscar(texto) or [])[:por_texto]:
            if h["pct"] > mejores.get(h["codigo"], -1):
                mejores[h["codigo"]] = h["pct"]
    orden = sorted(mejores.items(), key=lambda x: (-x[1], x[0]))
    return dict(orden[:limite])


# ---------------------------------------------------------------- Claude

_SISTEMA = (
    "Ayudás a buscar artículos en el Catálogo WEB de compras de la Provincia de Santa Fe "
    "(Argentina), que usa un hospital público. Cada ítem del catálogo tiene un «Bien o Servicio / "
    "Elemento» (nombre general, en mayúsculas) y un «Ítem Específico» (descripción). Los nombres "
    "del catálogo son técnicos y abreviados (p. ej. «PENDRIVE», «CARTUCHO P/IMPRESORA», "
    "«JERINGA DESCARTABLE»), mientras que la gente pide con palabras comunes, marcas o jerga del "
    "hospital. Respondé siempre en español."
)

_ESQUEMA_TERMINOS = {
    "type": "object",
    "properties": {"terminos": {"type": "array", "items": {"type": "string"}}},
    "required": ["terminos"],
    "additionalProperties": False,
}

_ESQUEMA_ORDEN = {
    "type": "object",
    "properties": {"resultados": {"type": "array", "items": {
        "type": "object",
        "properties": {"codigo": {"type": "string"}, "pct": {"type": "integer"}, "motivo": {"type": "string"}},
        "required": ["codigo", "pct", "motivo"],
        "additionalProperties": False,
    }}},
    "required": ["resultados"],
    "additionalProperties": False,
}


class ErrorIA(Exception):
    """Falla de la API explicada para la pantalla."""


def _cliente():
    import anthropic
    return anthropic.Anthropic(timeout=60.0, max_retries=2)


def _preguntar(cliente, texto, esquema, esfuerzo, max_tokens=4000):
    """Un pedido a Claude con salida JSON validada por el esquema. Si una
    salvaguarda declina el pedido, la API lo reintenta sola en el modelo
    recomendado (fallbacks «default»)."""
    import anthropic
    try:
        resp = cliente.beta.messages.create(
            model=MODELO,
            max_tokens=max_tokens,
            system=_SISTEMA,
            messages=[{"role": "user", "content": texto}],
            output_config={"effort": esfuerzo, "format": {"type": "json_schema", "schema": esquema}},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
    except anthropic.AuthenticationError:
        raise ErrorIA("La clave de API no es válida: revisá ANTHROPIC_API_KEY en el servidor.")
    except anthropic.PermissionDeniedError:
        raise ErrorIA("La clave de API no tiene permiso para usar el modelo.")
    except anthropic.RateLimitError:
        raise ErrorIA("Se hicieron demasiadas búsquedas seguidas: esperá un minuto y probá de nuevo.")
    except anthropic.APIStatusError as e:
        if e.status_code >= 500:
            raise ErrorIA("El servicio de IA no respondió bien (error del lado de Anthropic): probá en un rato.")
        raise ErrorIA(f"La IA rechazó el pedido (error {e.status_code}).")
    except anthropic.APIConnectionError:
        raise ErrorIA("No hay conexión con el servicio de IA desde el servidor.")
    if resp.stop_reason == "refusal":
        raise ErrorIA("La IA no quiso responder esta búsqueda. Probá escribirla de otra forma.")
    if resp.stop_reason == "max_tokens":
        raise ErrorIA("La respuesta de la IA quedó cortada. Probá con una descripción más corta.")
    texto_json = next((b.text for b in resp.content if b.type == "text"), "")
    try:
        return json.loads(texto_json)
    except ValueError:
        raise ErrorIA("La IA respondió en un formato inesperado. Probá de nuevo.")


def terminos(cliente, pedido):
    """Paso 1: términos para buscar en el catálogo (sin repetir, en mayúsculas)."""
    datos = _preguntar(cliente, (
        f"Pedido de la persona: «{pedido}»\n\n"
        f"Proponé hasta {MAX_TERMINOS} términos cortos (1 a 4 palabras) para buscar este artículo en el "
        "catálogo: el nombre genérico, sinónimos, el nombre técnico, abreviaturas habituales y cómo "
        "podría figurar escrito en el catálogo. Sin marcas salvo que la marca sea el nombre común del "
        "producto. Del más probable al menos probable."
    ), _ESQUEMA_TERMINOS, "low", max_tokens=2000)
    vistos, salida = set(), []
    for t in datos.get("terminos", []):
        t = " ".join(str(t).split()).upper()[:60]
        if t and t not in vistos:
            vistos.add(t)
            salida.append(t)
    return salida[:MAX_TERMINOS]


def ordenar(cliente, pedido, fichas):
    """Paso 3: Claude ordena los candidatos. Solo se aceptan códigos de la
    lista (nada inventado) y el % queda entre 0 y 100."""
    lista = "\n".join(f"{f['codigo']} | {f['elemento']} | {f['item']} | {f['familia']}" for f in fichas)
    datos = _preguntar(cliente, (
        f"Pedido de la persona: «{pedido}»\n\n"
        "Candidatos del catálogo (código | elemento | ítem específico | familia):\n"
        f"{lista}\n\n"
        f"Elegí hasta {MAX_RESULTADOS} candidatos que sirvan para este pedido, del más al menos adecuado. "
        "Para cada uno: el código tal cual figura arriba, un % de qué tan bien corresponde al pedido "
        "(100 = es exactamente eso) y un motivo de una línea. Usá solo códigos de la lista; si ninguno "
        "sirve, devolvé la lista vacía."
    ), _ESQUEMA_ORDEN, "medium")
    por_codigo = {f["codigo"]: f for f in fichas}
    salida, vistos = [], set()
    for r in datos.get("resultados", []):
        codigo = str(r.get("codigo", "")).strip()
        if codigo in por_codigo and codigo not in vistos:
            vistos.add(codigo)
            ficha = dict(por_codigo[codigo])
            ficha["pct"] = max(0, min(100, int(r.get("pct", 0))))
            ficha["motivo"] = " ".join(str(r.get("motivo", "")).split())[:300]
            salida.append(ficha)
    return salida[:MAX_RESULTADOS]


def buscar(pedido, instancia, usar_ia=None, cliente=None):
    """Resultado para la pantalla:
    {pedido, ia (si se usó), terminos, resultados, locales, error, sin_catalogo}.
    `resultados` = orden de Claude; `locales` = búsqueda local del texto
    original (siempre, para comparar o si la IA no está/falla)."""
    pedido = " ".join((pedido or "").split())[:MAX_TEXTO]
    salida = {"pedido": pedido, "ia": False, "terminos": [], "resultados": [], "locales": [],
              "error": "", "sin_catalogo": False}
    if not pedido:
        return salida
    catalogo, buscador = _catalogo(instancia)
    if not catalogo:
        salida["sin_catalogo"] = True
        return salida
    salida["locales"] = [_ficha(c, catalogo[c], pct) for c, pct in candidatos([pedido], buscador, MAX_RESULTADOS).items()]
    if usar_ia is None:
        usar_ia = disponible()
    if not usar_ia:
        return salida
    salida["ia"] = True
    try:
        cliente = cliente or _cliente()
        salida["terminos"] = terminos(cliente, pedido)
        encontrados = candidatos([pedido] + salida["terminos"], buscador)
        if encontrados:
            fichas = [_ficha(c, catalogo[c]) for c in encontrados]
            salida["resultados"] = ordenar(cliente, pedido, fichas)
    except ErrorIA as e:
        salida["error"] = str(e)
    return salida
