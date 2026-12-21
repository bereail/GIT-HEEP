import json
import os
import re
import secrets
import time
from datetime import datetime, timedelta, timezone

from flask import (
    Blueprint,
    Response,
    abort,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from app import TEMAS_CON_GLOSARIO_PROPIO, csrf, recursos
from app.extensions import db
from app.models import Categoria, Consulta, EquivalenciaArticulo, Feedback, MensajeConsulta, Tema, Tutorial
from app.models.consulta import ESTADOS_CONSULTA, TIPOS_CONSULTA
from app.models.feedback import CATEGORIAS_FEEDBACK
from app.seguridad import limitar
from app.services import buscador, estadisticas, notificaciones, revision_servicio


# Por debajo de este puntaje (ver buscador.buscar_con_puntaje) el chatbot no
# responde directo: ofrece opciones "¿Te referís a...?". Equivale a una sola
# palabra que coincide apenas por su raíz.
CHATBOT_PUNTAJE_MINIMO = 2


ui_bp = Blueprint("ui", __name__, template_folder="../templates")


def _tema_o_404(tema_slug):
    tema = Tema.query.filter_by(slug=tema_slug, activo=True).first()
    if not tema:
        abort(404)
    return tema


def _categoria_o_404(tema, categoria_slug):
    categoria = Categoria.query.filter_by(tema_id=tema.id, slug=categoria_slug).first()
    if not categoria:
        abort(404)
    return categoria


def _tutorial_o_404(categoria, tutorial_slug):
    tutorial = Tutorial.query.filter_by(categoria_id=categoria.id, slug=tutorial_slug).first()
    if not tutorial:
        abort(404)
    return tutorial


# ---------------------------------------------------------------- portal ----

@ui_bp.route("/")
def portal_inicio():
    temas = Tema.query.filter_by(activo=True).order_by(Tema.orden).all()
    tema_nomenclador = next((t for t in temas if t.equivalencias_articulos), None)
    return render_template("portal_inicio.html", temas=temas, tema_nomenclador=tema_nomenclador,
                           avisos=recursos.novedades_vigentes(datetime.now(timezone(timedelta(hours=-3))).date()))


# ------------------------------------------- formularios LC (/formularios, /neumo) --
# /formularios sirve a cualquier servicio: del Reporte de Pedido salen fecha,
# sectores, renglones y total; lo propio de cada licitación se completa en el
# Word. /neumo es el mismo generador con los datos fijos de oxigenoterapia.

_MIME_DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _docx_response(doc, nombre_archivo):
    import io
    buf = io.BytesIO()
    doc.save(buf)
    # Sin esto, el navegador puede servir un .docx viejo (cacheado) en vez de
    # generarlo de nuevo con el pedido que se acaba de subir.
    return Response(buf.getvalue(), mimetype=_MIME_DOCX,
                    headers={"Content-Disposition": f'attachment; filename="{nombre_archivo}"',
                             "Cache-Control": "no-store"})


def _carpeta_sesiones_formularios():
    carpeta = os.path.join(current_app.instance_path, "tmp_formularios")
    os.makedirs(carpeta, exist_ok=True)
    return carpeta


def _limpiar_sesiones_formularios_viejas(carpeta, horas=24):
    """Autolimpieza: sin esto los archivos de pedidos abandonados quedan para siempre."""
    limite = time.time() - horas * 3600
    for nombre in os.listdir(carpeta):
        ruta = os.path.join(carpeta, nombre)
        try:
            if os.path.getmtime(ruta) < limite:
                os.remove(ruta)
        except OSError:
            pass


def _pedido_a_sesion(datos, clave):
    """Los Decimal no son serializables tal cual; se guardan como string.
    El pedido entero NO va en la cookie de sesión: un Reporte de Pedido con
    muchos renglones la hace demasiado grande y nginx corta la respuesta
    con 502 ("upstream sent too big header"). Se guarda en un archivo
    temporal del servidor y solo un token chico va en la cookie."""
    renglones = [{**r, "cantidad": str(r["cantidad"]), "precio_unitario": str(r["precio_unitario"]),
                  "subtotal": str(r["subtotal"])} for r in datos["renglones"]]
    cuerpo = {**datos, "renglones": renglones, "total": str(datos["total"])}

    carpeta = _carpeta_sesiones_formularios()
    _limpiar_sesiones_formularios_viejas(carpeta)
    token_viejo = session.get(clave)
    if token_viejo:
        ruta_vieja = os.path.join(carpeta, f"{token_viejo}.json")
        if os.path.isfile(ruta_vieja):
            os.remove(ruta_vieja)

    token = secrets.token_urlsafe(24)
    with open(os.path.join(carpeta, f"{token}.json"), "w", encoding="utf-8") as f:
        json.dump(cuerpo, f)
    session[clave] = token


def _pedido_de_sesion(clave):
    from decimal import Decimal

    token = session.get(clave)
    if not token:
        return None
    ruta = os.path.join(_carpeta_sesiones_formularios(), f"{token}.json")
    if not os.path.isfile(ruta):
        return None
    with open(ruta, encoding="utf-8") as f:
        datos = json.load(f)
    renglones = [{**r, "cantidad": Decimal(r["cantidad"]), "precio_unitario": Decimal(r["precio_unitario"]),
                  "subtotal": Decimal(r["subtotal"])} for r in datos["renglones"]]
    for r in renglones:
        if r["cantidad"] == r["cantidad"].to_integral_value():
            r["cantidad"] = int(r["cantidad"])
    return {**datos, "renglones": renglones, "total": Decimal(datos["total"])}


def _subir_pedido(plantilla, clave, *, validar_extension=False, limpiar_al_cargar=False):
    from app.services import formularios_lc as fl

    if request.method == "GET":
        # `limpiar_al_cargar`: al entrar o refrescar la página, arranca en
        # blanco en vez de mostrar el pedido de una visita anterior (la
        # sesión sigue viva para las descargas, pero la pantalla no debe
        # quedar pegada a un resultado viejo).
        pedido = None if limpiar_al_cargar else _pedido_de_sesion(clave)
        return render_template(plantilla, error=None, pedido=pedido)

    archivo = request.files.get("reporte_pedido")
    if not archivo or not archivo.filename:
        return render_template(plantilla, error="Subí el Reporte de Pedido (.html).", pedido=None)
    if validar_extension and not archivo.filename.lower().endswith((".html", ".htm")):
        return render_template(
            plantilla,
            error="El archivo tiene que ser el Reporte de Pedido en formato .html (el que exporta el sistema de pedidos). No se aceptan PDF, Word ni Excel.",
            pedido=None,
        )
    try:
        datos = fl.parsear_reporte_pedido(archivo.read())
    except fl.ErrorReportePedido as e:
        return render_template(plantilla, error=str(e), pedido=None)

    _pedido_a_sesion(datos, clave)
    return render_template(plantilla, error=None, pedido=datos)


def _hoy():
    from datetime import date
    return date.today().strftime("%d/%m/%Y")


def _descargar_lc12(modelo=None):
    from app.services import formularios_lc as fl
    kwargs = {"modelo": modelo} if modelo else {}
    return _docx_response(fl.generar_lc12(_hoy(), **kwargs), "LC-12_Nomina_de_oferentes.docx")


@ui_bp.route("/formularios", methods=["GET", "POST"])
def formularios_lc():
    return _subir_pedido("formularios.html", "formularios_pedido", validar_extension=True, limpiar_al_cargar=True)


@ui_bp.route("/formularios/lc01.docx")
def formularios_descargar_lc01():
    from app.services import formularios_lc as fl

    datos = _pedido_de_sesion("formularios_pedido")
    if not datos:
        return redirect(url_for("ui.formularios_lc"))
    destinatario = (datos["sector_destino"] or datos["sector"]).title()
    doc = fl.generar_lc01(datos, destinatario, _hoy())
    return _docx_response(doc, f"LC-01_Pedido{datos['numero']}.docx")


@ui_bp.route("/formularios/lc03.docx")
def formularios_descargar_lc03():
    from app.services import formularios_lc as fl

    datos = _pedido_de_sesion("formularios_pedido")
    if not datos:
        return redirect(url_for("ui.formularios_lc"))
    # «Área Solicitante» = el sector del pedido, tal cual figura (el sector destino no va en el LC-03)
    doc = fl.generar_lc03(datos, datos["sector"], _hoy())
    return _docx_response(doc, f"LC-03_Pedido{datos['numero']}.docx")


@ui_bp.route("/formularios/lc02.docx")
def formularios_descargar_lc02():
    from app.services import formularios_lc as fl

    datos = _pedido_de_sesion("formularios_pedido")
    if not datos:
        return redirect(url_for("ui.formularios_lc"))
    doc = fl.generar_lc02(datos, datos["sector"], _hoy())
    return _docx_response(doc, f"LC-02_Pedido{datos['numero']}.docx")


@ui_bp.route("/formularios/lc12.docx")
def formularios_descargar_lc12():
    return _descargar_lc12()


@ui_bp.route("/neumo", methods=["GET", "POST"])
def neumo_oxigenoterapia():
    return _subir_pedido("neumo.html", "neumo_pedido")


@ui_bp.route("/neumo/lc01.docx")
def neumo_descargar_lc01():
    from app.services import formularios_lc as fl

    datos = _pedido_de_sesion("neumo_pedido")
    if not datos:
        return redirect(url_for("ui.neumo_oxigenoterapia"))
    destinatario = (datos["sector_destino"] or "Neumonología").title()
    doc = fl.generar_lc01(datos, destinatario, _hoy(), utilizacion="Oxigenoterapia domiciliaria — " + destinatario)
    return _docx_response(doc, f"LC-01_Pedido{datos['numero']}.docx")


@ui_bp.route("/neumo/lc03.docx")
def neumo_descargar_lc03():
    from app.services import formularios_lc as fl

    datos = _pedido_de_sesion("neumo_pedido")
    if not datos:
        return redirect(url_for("ui.neumo_oxigenoterapia"))
    destinatario = (datos["sector_destino"] or "Neumonología").title()
    area_solicitante = f"{datos['sector'] or 'Auditoría Médica'} — {destinatario}"
    c = recursos.neumo_oxigenoterapia()
    doc = fl.generar_lc03(datos, area_solicitante, _hoy(), c["lc03_generador"], unidad="Mes")
    return _docx_response(doc, f"LC-03_Pedido{datos['numero']}.docx")


@ui_bp.route("/neumo/lc12.docx")
def neumo_descargar_lc12():
    from app.services import formularios_lc as fl
    return _descargar_lc12(modelo=fl.LC12_NEUMO_MODELO)


# ------------------------------------------------------------------ tema ----

@ui_bp.route("/temas/<tema_slug>/")
def ver_tema(tema_slug):
    # Guía rápida: lo esencial de cada módulo, con «Ver cómo se hace» para
    # desplegar el resumen de cada lección. Lo extenso queda en Capacitación.
    tema = _tema_o_404(tema_slug)
    orden = recursos.guia_rapida()["orden"].get(tema.slug, [])
    modulos = [c for c in tema.categorias if c.slug != "documentacion-oficial"]
    modulos.sort(key=lambda c: orden.index(c.slug) if c.slug in orden else len(orden))
    return render_template("tema_inicio.html", tema=tema, modulos=modulos,
                           sugerencias=buscador.sugerencias_iniciales(tema, 6),
                           fecha_contenido=current_app.config.get("FECHAS_CONTENIDO", {}).get(tema.slug))


def _en_corto(tutorial, largo=230):
    """El comienzo de la lección, cortado en un final de oración."""
    texto = " ".join(buscador.primer_bloque_de_texto(tutorial).split())
    if len(texto) <= largo:
        return texto
    corte = max(texto.rfind(". ", 0, largo), texto.rfind(": ", 0, largo))
    return texto[:corte + 1] if corte > 60 else texto[:largo].rsplit(" ", 1)[0] + "…"


@ui_bp.app_template_global()
def en_corto(tutorial):
    return _en_corto(tutorial)


@ui_bp.route("/temas/<tema_slug>/capacitacion")
def ver_capacitacion(tema_slug):
    tema = _tema_o_404(tema_slug)
    return render_template("capacitacion.html", tema=tema)


@ui_bp.route("/temas/<tema_slug>/quickstart")
def ver_quickstart(tema_slug):
    tema = _tema_o_404(tema_slug)
    return render_template("quickstart.html", tema=tema)


# -------------------------------------------------------------- categorías --

@ui_bp.route("/temas/<tema_slug>/categorias")
def ver_categorias(tema_slug):
    tema = _tema_o_404(tema_slug)
    return render_template("categorias.html", tema=tema)


@ui_bp.route("/temas/<tema_slug>/categorias/<categoria_slug>")
def ver_categoria(tema_slug, categoria_slug):
    tema = _tema_o_404(tema_slug)
    categoria = _categoria_o_404(tema, categoria_slug)
    estadisticas.registrar("vista_modulo", tema=tema, titulo=categoria.titulo)
    return render_template("categoria.html", tema=tema, categoria=categoria)


@ui_bp.route("/temas/<tema_slug>/categorias/<categoria_slug>/tutoriales/<tutorial_slug>")
def ver_tutorial(tema_slug, categoria_slug, tutorial_slug):
    tema = _tema_o_404(tema_slug)
    categoria = _categoria_o_404(tema, categoria_slug)
    tutorial = _tutorial_o_404(categoria, tutorial_slug)

    tutoriales_planos = [
        (c.slug, t.slug, t.titulo)
        for c in tema.categorias
        for t in c.tutoriales
    ]
    indice_actual = next(
        (i for i, (cs, ts, _) in enumerate(tutoriales_planos) if cs == categoria.slug and ts == tutorial.slug),
        -1,
    )
    anterior = tutoriales_planos[indice_actual - 1] if indice_actual > 0 else None
    siguiente = (
        tutoriales_planos[indice_actual + 1]
        if 0 <= indice_actual < len(tutoriales_planos) - 1
        else None
    )

    estadisticas.registrar("vista_tutorial", tema=tema, titulo=tutorial.titulo)

    return render_template(
        "tutorial.html",
        tema=tema,
        categoria=categoria,
        tutorial=tutorial,
        anterior=anterior,
        siguiente=siguiente,
    )


# ------------------------------------------------------------------ otras ---

@ui_bp.route("/temas/<tema_slug>/tareas")
def ver_tareas(tema_slug):
    tema = _tema_o_404(tema_slug)
    orden = recursos.guia_rapida()["orden"].get(tema.slug, [])
    grupos = {}
    for tarea in tema.tareas:
        grupos.setdefault(tarea.tutorial.categoria, []).append(tarea)
    grupos = sorted(grupos.items(), key=lambda g: (orden.index(g[0].slug) if g[0].slug in orden else len(orden),
                                                    g[0].orden))
    return render_template("tareas.html", tema=tema, grupos=grupos)


@ui_bp.route("/temas/<tema_slug>/problemas")
def ver_problemas(tema_slug):
    tema = _tema_o_404(tema_slug)
    grupos = []  # [(categoria_libre_o_None, [situaciones]), ...], en orden de aparición
    indice_por_grupo = {}
    for situacion in tema.situaciones:
        clave = situacion.categoria_libre
        if clave not in indice_por_grupo:
            indice_por_grupo[clave] = len(grupos)
            grupos.append((clave, []))
        grupos[indice_por_grupo[clave]][1].append(situacion)
    # Las situaciones sin categoría van primero, tal como se veían antes de
    # tener categorías (no se les fuerza una etiqueta que no tienen).
    grupos.sort(key=lambda g: (g[0] is not None, indice_por_grupo[g[0]]))
    return render_template("problemas.html", tema=tema, grupos=grupos)


# Hoja imprimible «<tema> en una página» para el personal nuevo. Sale del
# contenido ya cargado (lecciones y situaciones), sin texto propio: qué
# lecciones y qué problemas entran se elige acá.
HOJA_UNA_PAGINA = {
    "mihospital": {
        "lecciones": [
            ("🔑", "primeros-pasos", "ingresar"),
            ("🔎", "pacientes", "buscar-paciente"),
            ("📋", "pacientes", "ficha-paciente"),
            ("🛏️", "internaciones", "ocupacion-sala"),
        ],
        "situaciones": ["no-deja-guardar", "no-aparece-registro", "sesion-se-cierra-sola",
                        "boton-deshabilitado", "buscador-lento-no-responde"],
    },
}


@ui_bp.route("/temas/<tema_slug>/una-pagina")
def ver_una_pagina(tema_slug):
    tema = _tema_o_404(tema_slug)
    config = HOJA_UNA_PAGINA.get(tema.slug)
    if not config:
        abort(404)
    lecciones = []
    for icono, categoria_slug, tutorial_slug in config["lecciones"]:
        categoria = next((c for c in tema.categorias if c.slug == categoria_slug), None)
        tutorial = categoria and next((t for t in categoria.tutoriales if t.slug == tutorial_slug), None)
        if not tutorial:
            continue
        pasos = [b["doThis"] for b in tutorial.bloques if b.get("type") == "step" and b.get("doThis")]
        # Solo el primer aviso de cada lección: tiene que entrar en una hoja.
        aviso = next((b["text"] for b in tutorial.bloques if b.get("type") == "warning" and b.get("text")), None)
        lecciones.append({"icono": icono, "tutorial": tutorial, "categoria": categoria, "pasos": pasos, "aviso": aviso})
    por_slug = {s.slug: s for s in tema.situaciones}
    situaciones = [por_slug[s] for s in config["situaciones"] if s in por_slug]
    return render_template("una_pagina.html", tema=tema, lecciones=lecciones, situaciones=situaciones)


@ui_bp.route("/temas/<tema_slug>/glosario")
def ver_glosario(tema_slug):
    # Los temas con glosario propio (miHospital) tienen su página. Los de
    # TIMBÓ van al Diccionario de Recursos, que junta el de todos, ya filtrado.
    tema = _tema_o_404(tema_slug)
    if tema.slug not in TEMAS_CON_GLOSARIO_PROPIO:
        return redirect(url_for("ui.recursos_glosario", tema=tema.nombre, q=request.args.get("q")))
    # Son pocos términos: lista alfabética con el módulo de cada uno (agrupar
    # por módulo deja grupos de uno o dos).
    terminos = sorted((e for e in tema.entradas_glosario if e.verificado),
                      key=lambda e: e.termino.replace('"', "").lower())
    return render_template("glosario_tema.html", tema=tema, terminos=terminos)


@ui_bp.route("/temas/<tema_slug>/equivalencias")
def ver_equivalencias(tema_slug):
    tema = _tema_o_404(tema_slug)
    items = EquivalenciaArticulo.query.filter_by(tema_id=tema.id).all()
    origenes = sorted({e.origen for e in items if e.origen})
    bodegas = sorted({e.bodega for e in items if e.bodega})
    actualizado_en = max((e.creado_en for e in items if e.creado_en), default=None)
    from app.models.revision_nomenclador import hora_ar
    from app.services import catalogo_diario
    act = catalogo_diario.ultima_actualizacion()
    catalogo = catalogo_diario.catalogo_vigente(current_app.instance_path)
    con_aviso = sum(1 for e in items if e.confianza != "sin_match" and catalogo_diario.aviso_codigo(e.codigo_catalogo, catalogo))
    return render_template(
        "equivalencias.html", tema=tema, total=len(items), origenes=origenes,
        bodegas=bodegas, actualizado_en=actualizado_en,
        catalogo_al=hora_ar(act.en) if act else "", con_aviso=con_aviso,
        bodegas_revision=revision_servicio.bodegas_revisables(bodegas),
    )


@ui_bp.route("/temas/<tema_slug>/equivalencias/revision-servicio")
def descargar_revision_servicio(tema_slug):
    """Planilla HTML para que un servicio revise los artículos de su bodega.
    Es un archivo autónomo: guarda las respuestas en la PC de quien revisa y
    no le escribe nada a este servidor."""
    tema = _tema_o_404(tema_slug)
    bodega = (request.args.get("bodega") or "").strip()
    datos = revision_servicio.armar_planilla(tema, bodega)
    if not datos:
        abort(404)
    html = render_template(
        "revision_servicio/planilla.html", datos=datos,
        css=revision_servicio.recurso_estatico("css/revision_servicio.css"),
        js=revision_servicio.recurso_estatico("js/revision_servicio.js"),
    )
    respuesta = Response(html, mimetype="text/html")
    respuesta.headers["Content-Disposition"] = f'attachment; filename="{revision_servicio.nombre_archivo(bodega)}"'
    return respuesta


@ui_bp.route("/temas/<tema_slug>/equivalencias.json")
def equivalencias_json(tema_slug):
    # Son muchos miles de filas (el nomenclador interno completo del
    # hospital): se sirven aparte, no embebidas en el HTML, para no
    # bloquear la carga de la página en una conexión mala.
    tema = _tema_o_404(tema_slug)
    items = EquivalenciaArticulo.query.filter_by(tema_id=tema.id).order_by(
        EquivalenciaArticulo.nombre_interno
    ).all()
    from app.models.revision_nomenclador import hora_ar
    from app.models.revision_servicio import PedidoAlta
    from app.services import catalogo_diario
    catalogo = catalogo_diario.catalogo_vigente(current_app.instance_path)
    pedidos = {}
    for pa in PedidoAlta.query.filter(PedidoAlta.codigo_interno != ""):
        pedidos[pa.codigo_interno] = f"Alta pedida en TIMBÓ el {hora_ar(pa.pedido_en, '%d/%m/%Y')}" + (f" ({pa.sdo})" if pa.sdo else "")
    datos = [
        {
            "pedido": pedidos.get(e.codigo_interno or "", ""),
            "aviso": catalogo_diario.aviso_codigo(e.codigo_catalogo, catalogo) if e.confianza != "sin_match" else "",
            "nombre": e.nombre_interno,
            "codigo": e.codigo_catalogo or "",
            "bien": e.bien_o_servicio or "",
            "item": e.item_especifico or "",
            "confianza": e.confianza,
            "origen": e.origen or "",
            "notas": e.notas or "",
            "bodega": e.bodega or "",
            "codigo_articulo": e.codigo_articulo or "",
            "codigo_interno": e.codigo_interno or "",
        }
        for e in items
    ]
    return jsonify(datos)


@ui_bp.route("/temas/<tema_slug>/progreso")
def ver_progreso(tema_slug):
    tema = _tema_o_404(tema_slug)
    return render_template("progreso.html", tema=tema)


# ------------------------------------------------------- buscador / chatbot --

@ui_bp.route("/favicon.ico")
def favicon():
    # Los navegadores lo piden solos aunque la página declare el SVG.
    return redirect(url_for("static", filename="img/favicon.svg"), 301)


@ui_bp.route("/buscar.json")
def buscar_global_json():
    consulta = request.args.get("q", "")
    temas = Tema.query.filter_by(activo=True).order_by(Tema.orden).all()
    indice = buscador.construir_indice_global(temas) + recursos.indice_busqueda()
    resultados = buscador.buscar(indice, consulta, limite=15)
    # Las sugerencias del formulario de consulta no cuentan como búsquedas.
    if consulta.strip() and request.args.get("origen") != "consulta":
        estadisticas.registrar("busqueda_global", consulta=consulta, hubo_resultado=bool(resultados))
    return jsonify([
        {
            "kind": r["kind"], "title": r["title"], "url": r["url"],
            "tema_nombre": r["tema_nombre"], "tema_icono": r["tema_icono"],
        }
        for r in resultados
    ])


@ui_bp.route("/temas/<tema_slug>/buscar.json")
def buscar_json(tema_slug):
    tema = _tema_o_404(tema_slug)
    consulta = request.args.get("q", "")
    indice = buscador.construir_indice(tema)
    resultados = buscador.buscar(indice, consulta)
    if consulta.strip():
        estadisticas.registrar("busqueda", tema=tema, consulta=consulta, hubo_resultado=bool(resultados))
    return jsonify([
        {"kind": r["kind"], "title": r["title"], "url": r["url"]} for r in resultados
    ])


def _json_objeto():
    """El cuerpo JSON como diccionario; cualquier otra cosa (texto, lista,
    JSON roto) cuenta como vacío en vez de romper con un error 500."""
    datos = request.get_json(silent=True)
    return datos if isinstance(datos, dict) else {}


@ui_bp.route("/temas/<tema_slug>/chatbot", methods=["POST"])
@csrf.exempt
@limitar("chatbot", 60, 60)
def chatbot_responder(tema_slug):
    tema = _tema_o_404(tema_slug)
    consulta = str(_json_objeto().get("mensaje") or "")[:300]
    charla = buscador.respuesta_de_charla(consulta)
    if charla:
        # "Hola", "gracias", "chau": no es una duda, no va a estadísticas.
        return jsonify({"encontrado": False, "charla": charla, "sugerencias": buscador.sugerencias_iniciales(tema)})
    indice = buscador.construir_indice(tema)
    resultados = buscador.buscar_con_puntaje(indice, consulta, limite=8, ignorar=_palabras_del_nombre(tema))
    puntaje = resultados[0][0] if resultados else 0

    # ¿La pregunta es claramente de otro sistema? (ej.: "cargar una cirugía"
    # preguntado en TIMBÓ Compras). Solo si allá coincide el doble que acá,
    # para no mandar a otro tema algo que este también responde.
    otro = _buscar_en_otros_temas(
        tema, consulta, minimo=max(puntaje * 2, CHATBOT_PUNTAJE_MINIMO * 2), puntaje_local=puntaje
    )
    respondio = bool(otro) or puntaje >= CHATBOT_PUNTAJE_MINIMO
    if consulta.strip():
        estadisticas.registrar("chatbot", tema=tema, consulta=consulta, hubo_resultado=respondio)
    if otro:
        return jsonify({"encontrado": False, "otro_tema": otro})

    if puntaje < CHATBOT_PUNTAJE_MINIMO:
        if resultados:
            # Coincidencia floja: mejor preguntar que adivinar mal.
            return jsonify({"encontrado": False, "quiso_decir": _titulos_distintos(resultados)[:3]})
        return jsonify({"encontrado": False, "sugerencias": buscador.sugerencias_iniciales(tema)})

    mejor = resultados[0][1]
    # Para "También te puede servir": solo lo que también coincide bastante
    # y que no lleve a la misma lección que la respuesta principal.
    relevantes = [par for par in resultados if par[0] >= puntaje * 0.5]
    relacionadas = _titulos_distintos(relevantes, excluir=mejor)[:3]
    respuesta = buscador.armar_respuesta_chatbot(mejor)
    return jsonify({"encontrado": True, **respuesta, "relacionadas": relacionadas})


def _palabras_del_nombre(tema):
    return set(buscador.normalizar(tema.nombre).split())


def _nombra_otro_tema(consulta, tema, otro):
    """¿La pregunta menciona el nombre del otro sistema? ("un pase en timbo"
    preguntado en miHospital). Solo cuentan las palabras del nombre que no
    comparte con el tema actual: en TIMBÓ Compras, "timbo" no dice nada."""
    propias = _palabras_del_nombre(otro) - _palabras_del_nombre(tema)
    return bool(propias & set(buscador.normalizar(consulta).split()))


def _buscar_en_otros_temas(tema, consulta, minimo, puntaje_local=0):
    """Si la pregunta coincide claramente con otro sistema, lo dice en vez
    de contestar "no sé" (ej.: algo de miHospital preguntado en TIMBÓ).
    Si la pregunta nombra ese sistema, alcanza con que allá coincida más."""
    mejor = None
    for otro in Tema.query.filter(Tema.activo.is_(True), Tema.id != tema.id).all():
        # El nomenclador son nombres de artículos del depósito, no contenido
        # informativo: un nombre de producto que coincide por casualidad
        # ("pase" con "CAJA PASE 100X100X70") no debe mandar a otro tema. Por
        # eso ni se cargan sus miles de artículos acá (con_nomenclador=False).
        indice = buscador.construir_indice(otro, con_nomenclador=False)
        resultados = buscador.buscar_con_puntaje(
            indice, consulta, limite=1, ignorar=_palabras_del_nombre(otro),
            premiar_titulo_exacto=False,
        )
        minimo_otro = minimo
        if _nombra_otro_tema(consulta, tema, otro):
            minimo_otro = max(puntaje_local + 0.01, CHATBOT_PUNTAJE_MINIMO)
        if resultados and resultados[0][0] >= minimo_otro and (not mejor or resultados[0][0] > mejor[0]):
            mejor = (resultados[0][0], otro, resultados[0][1])
    if not mejor:
        return None
    _, otro, entrada = mejor
    return {"tema": otro.nombre, "titulo": entrada["title"], "url": entrada["url"]}


def _destino(entrada):
    # Las tareas y lecciones que apuntan a la misma lección son lo mismo para
    # quien pregunta; problemas y glosario comparten página pero no contenido.
    if entrada["kind"] in ("Tarea", "Leccion", "Modulo"):
        return entrada["url"]
    return entrada["title"]


def _titulos_distintos(resultados, excluir=None):
    vistos = {_destino(excluir)} if excluir else set()
    titulos = []
    for _, entrada in resultados:
        destino = _destino(entrada)
        if destino in vistos or entrada["title"] in titulos:
            continue
        vistos.add(destino)
        titulos.append(entrada["title"])
    return titulos


@ui_bp.route("/temas/<tema_slug>/chatbot/sugerencias")
def chatbot_sugerencias(tema_slug):
    tema = _tema_o_404(tema_slug)
    return jsonify(buscador.sugerencias_iniciales(tema))


@ui_bp.route("/temas/<tema_slug>/chatbot/feedback", methods=["POST"])
@csrf.exempt
@limitar("chatbot-feedback", 30, 600)
def chatbot_feedback(tema_slug):
    # Un 👎 cuenta como pregunta sin respuesta útil, para que aparezca en
    # las estadísticas del admin junto a las que el chatbot no supo.
    tema = _tema_o_404(tema_slug)
    datos = _json_objeto()
    pregunta = str(datos.get("pregunta", "")).strip()[:190]
    if datos.get("util") is False and pregunta:
        estadisticas.registrar("chatbot", tema=tema, consulta="👎 " + pregunta, hubo_resultado=False)
    return jsonify({"ok": True})


@ui_bp.route("/recursos/valorar", methods=["POST"])
@csrf.exempt
@limitar("feedback-recurso", 30, 600)
def recursos_valorar():
    # Solo se guarda la dirección de la página (de Recursos) y el voto.
    datos = _json_objeto()
    pagina = str(datos.get("pagina") or "").split("?")[0][:80]
    voto = datos.get("voto")
    if pagina.startswith("/recursos") and voto in ("si", "no"):
        estadisticas.registrar("feedback_recurso", titulo=pagina, hubo_resultado=(voto == "si"))
    return jsonify({"ok": True})


@ui_bp.route("/temas/<tema_slug>/feedback-tutorial", methods=["POST"])
@csrf.exempt
@limitar("feedback-tutorial", 30, 600)
def feedback_tutorial(tema_slug):
    tema = _tema_o_404(tema_slug)
    datos = _json_objeto()
    titulo = (datos.get("titulo") or "").strip()
    voto = datos.get("voto")
    if titulo and voto in ("si", "no"):
        estadisticas.registrar("feedback_tutorial", tema=tema, titulo=titulo, hubo_resultado=(voto == "si"))
    return jsonify({"ok": True})


# --------------------------------------------------------- consultas ---

def _generar_token():
    while True:
        token = secrets.token_urlsafe(12)
        if not Consulta.query.filter_by(token=token).first():
            return token


@ui_bp.route("/temas/<tema_slug>/consultas/nueva", methods=["GET", "POST"])
@limitar("consulta-nueva", 30, 600)
def consulta_nueva(tema_slug):
    tema = _tema_o_404(tema_slug)
    contexto = request.args.get("contexto", "")
    tipo_preseleccionado = request.args.get("tipo") if request.args.get("tipo") in TIPOS_CONSULTA else "consulta"
    if request.method == "POST":
        mensaje = (request.form.get("mensaje") or "").strip()
        tipo = request.form.get("tipo", "consulta")
        nombre = (request.form.get("nombre_contacto") or "").strip()
        email = (request.form.get("email") or "").strip()
        error = None
        if not mensaje or tipo not in TIPOS_CONSULTA:
            error = "Contanos tu consulta antes de enviarla."
        elif not nombre:
            error = "Escribí tu nombre: así sabemos a quién responderle."
        elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            error = "Escribí un email válido: ahí te avisamos cuando te respondamos."
        if error:
            flash(error, "error")
            return render_template("consulta_nueva.html", tema=tema, tipos=TIPOS_CONSULTA, valores=request.form, contexto=contexto)

        consulta = Consulta(
            token=_generar_token(),
            tema_id=tema.id,
            tipo=tipo,
            nombre_contacto=nombre[:150],
            email=email[:200],
        )
        db.session.add(consulta)
        db.session.flush()
        db.session.add(MensajeConsulta(consulta_id=consulta.id, autor="usuario", cuerpo=mensaje))
        db.session.commit()
        notificaciones.notificar_nueva_consulta(consulta, mensaje)
        return redirect(url_for("ui.consulta_ver", token=consulta.token, nueva="1"))

    return render_template(
        "consulta_nueva.html", tema=tema, tipos=TIPOS_CONSULTA, valores=None, contexto=contexto,
        tipo_preseleccionado=tipo_preseleccionado,
    )


@ui_bp.route("/consultas/<token>")
def consulta_ver(token):
    consulta = Consulta.query.filter_by(token=token).first_or_404()
    return render_template(
        "consulta_ver.html",
        consulta=consulta,
        tema=consulta.tema,
        es_nueva=request.args.get("nueva") == "1",
    )


@ui_bp.route("/consultas/<token>/responder", methods=["POST"])
@limitar("consulta-responder", 20, 600)
def consulta_responder(token):
    consulta = Consulta.query.filter_by(token=token).first_or_404()
    mensaje = (request.form.get("mensaje") or "").strip()
    if mensaje:
        db.session.add(MensajeConsulta(
            consulta_id=consulta.id, autor="usuario", cuerpo=mensaje,
            creado_en=_despues_de_la_vista_del_admin(consulta),
        ))
        consulta.estado = "abierta"
        db.session.commit()
    return redirect(url_for("ui.consulta_ver", token=token))


def _despues_de_la_vista_del_admin(consulta):
    """Hora para un mensaje nuevo del usuario, siempre posterior a la última
    vez que el admin abrió la consulta. El reloj de Windows a veces da la
    misma hora para dos instantes seguidos, y el mensaje quedaba como leído."""
    ahora = datetime.now(timezone.utc)
    vista = consulta.vista_por_admin_en
    if vista is None:
        return ahora
    if vista.tzinfo is None:  # SQLite devuelve las fechas sin zona horaria
        vista = vista.replace(tzinfo=timezone.utc)
    return max(ahora, vista + timedelta(microseconds=1))


# ------------------------------------------------------------- mis consultas --

@ui_bp.route("/mis-consultas")
def mis_consultas():
    """Página que lee del localStorage (con JS) los tokens de las consultas
    que el usuario inició en este navegador, y pide sus datos acá abajo."""
    return render_template("mis_consultas.html")


@ui_bp.route("/mis-consultas.json", methods=["POST"])
@csrf.exempt
@limitar("mis-consultas", 60, 60)
def mis_consultas_json():
    tokens = _json_objeto().get("tokens", [])
    if not isinstance(tokens, list) or not tokens:
        return jsonify([])
    tokens = [t for t in tokens if isinstance(t, str)][:100]  # tope defensivo
    consultas = Consulta.query.filter(Consulta.token.in_(tokens)).order_by(Consulta.actualizada_en.desc()).all()
    return jsonify([
        {
            "token": c.token,
            "tema_nombre": c.tema.nombre,
            "tema_icono": c.tema.icono,
            "tipo_label": c.tipo_label,
            "estado": c.estado,
            "estado_label": c.estado_label,
            "actualizada_en": c.actualizada_en.isoformat() if c.actualizada_en else None,
            "ultimo_autor": c.ultimo_mensaje.autor if c.ultimo_mensaje else None,
            "url": url_for("ui.consulta_ver", token=c.token),
        }
        for c in consultas
    ])


# ------------------------------------------------------------------ feedback --

def _opciones_tutoriales_tema(tema):
    opciones = [("", "— General, no es sobre una lección puntual —")]
    for categoria in tema.categorias:
        for tutorial in categoria.tutoriales:
            opciones.append((f"{categoria.slug}/{tutorial.slug}", f"{categoria.titulo} → {tutorial.titulo}"))
    return opciones


def _tutorial_desde_valor(tema, valor):
    if not valor:
        return None
    categoria_slug, _, tutorial_slug = valor.partition("/")
    categoria = Categoria.query.filter_by(tema_id=tema.id, slug=categoria_slug).first()
    if not categoria:
        return None
    return Tutorial.query.filter_by(categoria_id=categoria.id, slug=tutorial_slug).first()


@ui_bp.route("/temas/<tema_slug>/feedback", methods=["GET", "POST"])
@limitar("feedback-nuevo", 10, 600)
def feedback_nuevo(tema_slug):
    tema = _tema_o_404(tema_slug)
    if request.method == "POST":
        puntuacion_raw = request.form.get("puntuacion")
        puntuacion = int(puntuacion_raw) if puntuacion_raw in {"1", "2", "3", "4", "5"} else None
        comentario = (request.form.get("comentario") or "").strip() or None
        nombre = (request.form.get("nombre") or "").strip() or None
        categoria = request.form.get("categoria") or None
        if categoria not in CATEGORIAS_FEEDBACK:
            categoria = None

        if puntuacion is None and not comentario:
            flash("Dejá una puntuación o un comentario antes de enviar.", "error")
            return render_template(
                "feedback_nuevo.html", tema=tema, categorias=CATEGORIAS_FEEDBACK,
                opciones_tutoriales=_opciones_tutoriales_tema(tema), valores=request.form,
            )

        tutorial = _tutorial_desde_valor(tema, request.form.get("tutorial"))
        db.session.add(Feedback(
            tema_id=tema.id,
            tutorial_id=tutorial.id if tutorial else None,
            puntuacion=puntuacion,
            comentario=comentario,
            nombre=nombre,
            categoria=categoria,
        ))
        db.session.commit()
        flash("¡Gracias por tu feedback!", "ok")
        return redirect(url_for("ui.ver_tema", tema_slug=tema.slug))

    return render_template(
        "feedback_nuevo.html", tema=tema, categorias=CATEGORIAS_FEEDBACK,
        opciones_tutoriales=_opciones_tutoriales_tema(tema), valores=None,
    )


# ----------------------------------------------------------------- recursos --
# Consulta general (roles, glosario de todos los temas, biblioteca). Mismos
# datos y plantillas que el panel, con el diseño del sitio.

def _contexto_recursos():
    return {"estados": recursos.ESTADOS, "docs": recursos.documentos_por_id(), "layout": "base.html", "prefijo": "ui."}


@ui_bp.app_context_processor
def _recursos_ocultos():
    # Los menús del sitio no muestran lo que está oculto; en /admin se ve todo.
    return {"ocultos": recursos.OCULTOS_PUBLICO, "revisado_al": recursos.revisado_al(), "oficial": recursos.es_publico,
            "topes": recursos.topes(), "enlaces_oficiales": recursos.enlaces_oficiales()}


@ui_bp.route("/recursos")
def recursos_inicio():
    return render_template(
        "recursos/inicio.html", roles=recursos.roles(), biblioteca=recursos.biblioteca(), circuito=recursos.circuito(),
        glosario=recursos.glosario_publico(recursos.glosario_completo()), **_contexto_recursos(),
    )


@ui_bp.route("/recursos/roles")
def recursos_roles():
    return render_template(
        "recursos/roles.html", roles=recursos.roles(), circuito=recursos.circuito(),
        glosario=recursos.glosario_publico(recursos.glosario_completo()), **_contexto_recursos(),
    )


@ui_bp.route("/recursos/roles/ficha")
def recursos_ficha_roles():
    # Hoja A4 para que la jefatura anote a quién le asigna cada rol.
    return render_template("recursos/ficha_roles.html", **_contexto_recursos())


@ui_bp.route("/recursos/proveedores")
def recursos_proveedores():
    return render_template("recursos/proveedores.html", p=recursos.herramientas()["proveedores"], **_contexto_recursos())


@ui_bp.route("/recursos/glosario")
def recursos_glosario():
    return render_template("recursos/glosario.html", glosario=recursos.glosario_publico(recursos.glosario_completo()), **_contexto_recursos())


@ui_bp.route("/recursos/biblioteca")
def recursos_biblioteca():
    return render_template(
        "recursos/biblioteca.html", biblioteca=recursos.biblioteca(), glosario=recursos.glosario_publico(recursos.glosario_completo()),
        **_contexto_recursos(),
    )


@ui_bp.route("/recursos/aprender")
def recursos_aprender():
    return render_template("recursos/aprender.html", resumen=recursos.capacitacion()["resumen"], **_contexto_recursos())


@ui_bp.route("/recursos/simulador")
def recursos_simulador():
    if "simulador" in recursos.OCULTOS_PUBLICO:
        abort(404)
    return render_template(
        "recursos/simulador.html", simulador=recursos.simulador(), docs_min=recursos.docs_minimos(), **_contexto_recursos(),
    )


@ui_bp.route("/recursos/algoritmo")
def recursos_algoritmo():
    return render_template(
        "recursos/algoritmo.html", algoritmo=recursos.algoritmo_publico(), docs_min=recursos.docs_minimos(), **_contexto_recursos(),
    )


@ui_bp.route("/recursos/explicame")
def recursos_explicame():
    alg = recursos.algoritmo_publico()
    nodo_id = request.args.get("etapa")
    if nodo_id not in alg["nodos"]:
        nodo_id = "c-pliego"
    nodos = [(i, n) for i, n in alg["nodos"].items() if n["tipo"] != "decision" or i == nodo_id]
    return render_template(
        "recursos/explicame.html", algoritmo=alg, nodos=nodos, nodo_id=nodo_id,
        preguntas=recursos.capacitacion()["explicame"], ejemplo=None, **_contexto_recursos(),
    )


@ui_bp.route("/recursos/licencias-de-personal")
def recursos_licencias_personal():
    return render_template("recursos/licencias_personal.html", datos=recursos.licencias_personal(), **_contexto_recursos())


@ui_bp.route("/novedades")
def novedades():
    return render_template("novedades.html", novedades=recursos.novedades())


@ui_bp.route("/timbo-paso-a-paso")
def curso_timbo():
    return render_template("curso_timbo.html", curso=recursos.curso_timbo())


@ui_bp.route("/recursos/<clave>")
def recursos_herramienta(clave):
    if clave not in recursos.HERRAMIENTAS or clave in recursos.OCULTOS_PUBLICO:
        abort(404)
    seccion = recursos.HERRAMIENTAS[clave][0]
    return render_template(
        "recursos/herramienta.html", clave=clave, h=recursos.herramientas()[seccion],
        iconos={k: v[1] for k, v in recursos.HERRAMIENTAS.items()}, **_contexto_recursos(),
    )
