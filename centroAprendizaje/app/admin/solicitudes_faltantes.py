"""Trazabilidad de las solicitudes de artículos faltantes al Nomenclador
(planilla modelo que se manda por mail para medicamentos y productos médicos).

Cada renglón guarda qué encontramos en el Catálogo WEB y qué se hizo con el
pedido; cada cambio queda en el historial del renglón (nunca se borra). Una
planilla nueva se sube desde acá y se compara sola contra la última copia del
Catálogo WEB (`control_altas`): ese resultado es un punto de partida, se
confirma renglón por renglón."""
import re
from datetime import date, datetime, timezone

from flask import Response, abort, current_app, flash, redirect, render_template, request, url_for

from app.admin.auth import requiere_admin
from app.admin.routes import admin_bp
from app.extensions import db
from app.models.solicitud_faltantes import (
    ESTADOS_CATALOGO,
    ORDEN_CATALOGO,
    ORDEN_SEGUIMIENTO,
    SEGUIMIENTO,
    EventoSolicitudFaltante,
    ItemSolicitudFaltante,
    SolicitudFaltantes,
)
from app.services import xlsx

QUIEN = "Administración"


def _ahora():
    return datetime.now(timezone.utc)


def registrar(item, detalle, quien=QUIEN):
    item.eventos.append(EventoSolicitudFaltante(detalle=detalle, quien=quien, en=_ahora()))
    item.actualizado_en = _ahora()


def filas_planilla(datos):
    """Renglones de la planilla modelo (especie, familia, elemento, ítem
    específico, art_desc, clasificador) a partir de los bytes del .xlsx."""
    hojas = xlsx.leer(datos)
    if not hojas:
        raise ValueError("El archivo no tiene hojas.")
    filas = hojas[0]
    if not filas or "item" not in " ".join(str(c) for c in filas[0]).lower():
        raise ValueError("No parece la planilla modelo: falta el encabezado «Item especifico».")
    salida = []
    for f in filas[1:]:
        f = list(f) + [""] * (6 - len(f))
        nombre = " ".join(str(f[3]).split())
        if nombre:
            salida.append({"especie": str(f[0]).strip(), "familia": str(f[1]).strip(), "elemento": str(f[2]).strip(),
                           "nombre": nombre, "art_desc": str(f[4]).strip(), "clasificador": str(f[5]).strip()})
    return salida


def chequeo_automatico(nombres):
    """{nombre: (estado, códigos, nota)} comparando contra la última copia del
    Catálogo WEB. Devuelve también el nombre de la copia usada."""
    from app.services import catalogo_diario, control_altas

    vigente = catalogo_diario.ultima_copia(current_app.instance_path)
    if not vigente:
        return {}, ""
    catalogo = control_altas.leer_completo(vigente)
    entrada = [{"codigo": "", "nombre": n, "accion": "", "propuesto": "", "observacion": ""} for n in nombres]
    resultado = control_altas.comparar(entrada, catalogo)
    pasar = {"puede_existir": "revisar", "otra_medida": "revisar", "aparecio": "revisar",
             "repetido": "no_esta", "limpio": "no_esta", "sin_buscar": "revisar"}
    salida = {}
    for f in resultado["filas"]:
        codigos = ", ".join(p["codigo"] for p in f["parecidos"])
        nota = ("Automático: " + control_altas.ESTADOS[f["estado"]][0] + "."
                + (" Parecidos: " + "; ".join(p["texto"] for p in f["parecidos"]) if f["parecidos"] else ""))
        salida[f["nombre"]] = (pasar.get(f["estado"], "no_esta"), codigos, nota)
    m = re.search(r"(\d{4})(\d{2})(\d{2})", vigente.replace("\\", "/").split("/")[-1])
    return salida, (f"Catálogo WEB del {m.group(3)}/{m.group(2)}/{m.group(1)}" if m else "Catálogo WEB")


def crear_solicitud(servicio, expediente, enviada_en, archivo, filas, veredictos, catalogo="", chequeada_en=None,
                    quien=QUIEN):
    """Crea la solicitud con sus renglones. `veredictos`: {nombre: (estado,
    códigos, nota)}; lo que no esté queda «no_esta»."""
    sol = SolicitudFaltantes(servicio=servicio, expediente=expediente, enviada_en=enviada_en, archivo=archivo,
                             catalogo=catalogo, chequeada_en=chequeada_en or _ahora())
    db.session.add(sol)
    for i, f in enumerate(filas, 1):
        estado, codigos, nota = veredictos.get(f["nombre"], ("no_esta", "", ""))
        item = ItemSolicitudFaltante(renglon=f.get("renglon", i), especie=f["especie"], familia=f["familia"],
                                     elemento=f["elemento"], nombre=f["nombre"], art_desc=f.get("art_desc", ""),
                                     clasificador=f.get("clasificador", ""), estado_catalogo=estado,
                                     codigos_catalogo=codigos, nota=nota)
        sol.items.append(item)
        registrar(item, f"Cargado. Catálogo WEB: {ESTADOS_CATALOGO[estado][0]}"
                        + (f" ({codigos})" if codigos else "") + ".", quien)
    return sol


@admin_bp.route("/solicitudes-faltantes")
@requiere_admin
def solicitudes_faltantes():
    solicitudes = SolicitudFaltantes.query.order_by(SolicitudFaltantes.enviada_en.desc(),
                                                    SolicitudFaltantes.id).all()
    return render_template("admin/solicitudes_faltantes.html", solicitudes=solicitudes, estados=ESTADOS_CATALOGO,
                           orden=ORDEN_CATALOGO, seguimiento=SEGUIMIENTO, orden_seg=ORDEN_SEGUIMIENTO)


@admin_bp.route("/solicitudes-faltantes/subir", methods=["POST"])
@requiere_admin
def solicitudes_faltantes_subir():
    archivo = request.files.get("planilla")
    servicio = (request.form.get("servicio") or "").strip()
    if not servicio or not archivo or not archivo.filename:
        flash("Completá el servicio y elegí la planilla.", "error")
        return redirect(url_for("admin.solicitudes_faltantes"))
    try:
        filas = filas_planilla(archivo.read())
    except (ValueError, KeyError) as e:
        flash(f"No se pudo leer la planilla: {e}", "error")
        return redirect(url_for("admin.solicitudes_faltantes"))
    if not filas:
        flash("La planilla no tiene renglones.", "error")
        return redirect(url_for("admin.solicitudes_faltantes"))
    try:
        enviada = date.fromisoformat(request.form.get("enviada_en") or "")
    except ValueError:
        enviada = date.today()
    veredictos, catalogo = chequeo_automatico([f["nombre"] for f in filas])
    sol = crear_solicitud(servicio, (request.form.get("expediente") or "").strip(), enviada, archivo.filename,
                          filas, veredictos, catalogo)
    db.session.commit()
    flash(f"Cargada: {len(filas)} renglones, comparados contra {catalogo or 'ningún catálogo (no hay copia)'}. "
          "Confirmá cada resultado.", "success")
    return redirect(url_for("admin.solicitud_faltantes", sol_id=sol.id))


def _filtrar(sol):
    est, seg, q = request.args.get("estado", ""), request.args.get("seguimiento", ""), (request.args.get("q") or "").strip()
    items = sol.items
    if est in ESTADOS_CATALOGO:
        items = [i for i in items if i.estado_catalogo == est]
    if seg in SEGUIMIENTO:
        items = [i for i in items if i.seguimiento == seg]
    if q:
        ql = q.lower()
        items = [i for i in items if ql in i.nombre.lower() or ql in i.codigos_catalogo or ql in i.codigo_asignado]
    return items, est, seg, q


@admin_bp.route("/solicitudes-faltantes/<int:sol_id>")
@requiere_admin
def solicitud_faltantes(sol_id):
    sol = db.session.get(SolicitudFaltantes, sol_id) or abort(404)
    if request.args.get("xlsx"):
        return _exportar(sol)
    items, est, seg, q = _filtrar(sol)
    return render_template("admin/solicitud_faltantes.html", sol=sol, items=items, estado=est, seg=seg, q=q,
                           para_enviar=para_enviar,
                           estados=ESTADOS_CATALOGO, orden=ORDEN_CATALOGO, seguimiento=SEGUIMIENTO,
                           orden_seg=ORDEN_SEGUIMIENTO)


@admin_bp.route("/solicitudes-faltantes/item/<int:item_id>", methods=["POST"])
@requiere_admin
def solicitud_faltantes_item(item_id):
    item = db.session.get(ItemSolicitudFaltante, item_id) or abort(404)
    cambios = []
    nuevo = {
        "estado_catalogo": request.form.get("estado_catalogo", item.estado_catalogo),
        "codigos_catalogo": " ".join((request.form.get("codigos_catalogo") or "").split())[:200],
        "seguimiento": request.form.get("seguimiento", item.seguimiento),
        "codigo_asignado": (request.form.get("codigo_asignado") or "").strip()[:40],
        "nota": (request.form.get("nota") or "").strip(),
    }
    if nuevo["estado_catalogo"] not in ESTADOS_CATALOGO or nuevo["seguimiento"] not in SEGUIMIENTO:
        abort(400)
    nombres = {"estado_catalogo": "Catálogo WEB", "codigos_catalogo": "Códigos", "seguimiento": "Seguimiento",
               "codigo_asignado": "Código asignado", "nota": "Nota"}
    for campo, valor in nuevo.items():
        antes = getattr(item, campo)
        if valor != antes:
            if campo == "estado_catalogo":
                texto = f"{ESTADOS_CATALOGO[antes][0]} → {ESTADOS_CATALOGO[valor][0]}"
            elif campo == "seguimiento":
                texto = f"{SEGUIMIENTO[antes][0]} → {SEGUIMIENTO[valor][0]}"
            elif campo == "nota":
                texto = "cambiada"
            else:
                texto = f"«{antes or '—'}» → «{valor or '—'}»"
            cambios.append(f"{nombres[campo]}: {texto}")
            setattr(item, campo, valor)
    if cambios:
        registrar(item, "; ".join(cambios) + ".")
        db.session.commit()
        flash(f"Renglón {item.renglon} guardado.", "success")
    volver = request.form.get("volver") or ""
    destino = volver if volver.startswith("/admin/solicitudes-faltantes/") else url_for(
        "admin.solicitud_faltantes", sol_id=item.solicitud_id)
    return redirect(f"{destino}#r{item.id}")


@admin_bp.route("/solicitudes-faltantes/<int:sol_id>/rechequear", methods=["POST"])
@requiere_admin
def solicitud_faltantes_rechequear(sol_id):
    """Vuelve a mirar contra la última copia del Catálogo WEB los renglones que
    todavía figuran «No está» y avisa si ahora aparece algo parecido. No pisa
    lo confirmado: solo deja la sugerencia en el historial y los pasa a
    «revisar»."""
    sol = db.session.get(SolicitudFaltantes, sol_id) or abort(404)
    pendientes = [i for i in sol.items if i.estado_catalogo == "no_esta" and i.seguimiento != "dado_de_alta"]
    veredictos, catalogo = chequeo_automatico([i.nombre for i in pendientes])
    if not catalogo:
        flash("No hay ninguna copia del Catálogo WEB guardada.", "error")
        return redirect(url_for("admin.solicitud_faltantes", sol_id=sol.id))
    cambiados = 0
    for i in pendientes:
        estado, codigos, nota = veredictos.get(i.nombre, ("no_esta", "", ""))
        if estado == "revisar" and codigos:
            if i.estado_catalogo == "generico" and i.codigos_catalogo:
                codigos = f"{i.codigos_catalogo} · nuevo: {codigos}"  # no se pierde el genérico
            i.estado_catalogo, i.codigos_catalogo = "revisar", codigos
            registrar(i, f"Rechequeo con {catalogo}: apareció algo parecido ({codigos}). {nota}")
            cambiados += 1
    sol.catalogo, sol.chequeada_en = catalogo, _ahora()
    db.session.commit()
    flash(f"Rechequeados {len(pendientes)} renglones «No está» contra {catalogo}: {cambiados} pasaron a «revisar».",
          "success")
    return redirect(url_for("admin.solicitud_faltantes", sol_id=sol.id))


def _exportar(sol):
    from app.models.revision_nomenclador import hora_ar

    encabezados = ["Renglón", "Especie", "Familia", "Elemento", "Ítem específico", "art_desc", "Clasificador",
                   "Catálogo WEB", "Códigos del catálogo", "Nota", "Seguimiento", "Código asignado",
                   "Último cambio", "Historial"]
    filas, colores = [], []
    for i in sol.items:
        filas.append([i.renglon, i.especie, i.familia, i.elemento, i.nombre, i.art_desc, i.clasificador,
                      ESTADOS_CATALOGO[i.estado_catalogo][0], i.codigos_catalogo, i.nota,
                      SEGUIMIENTO[i.seguimiento][0], i.codigo_asignado, hora_ar(i.actualizado_en),
                      "\n".join(f"{hora_ar(e.en)} · {e.quien}: {e.detalle}" for e in i.eventos)])
        colores.append({"verde": "verde", "azul": "azul", "amarillo": "amarillo",
                        "naranja": "rojo"}[ESTADOS_CATALOGO[i.estado_catalogo][1]])
    anchos = [8, 8, 8, 9, 50, 12, 12, 26, 26, 60, 24, 16, 18, 70]
    nombre = re.sub(r"[^A-Za-z0-9]+", "_", sol.servicio).strip("_")
    return Response(xlsx.libro([("Trazabilidad", encabezados, filas, anchos, colores)]),
                    mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": f'attachment; filename="trazabilidad_{nombre}_{sol.id}.xlsx"'})


# Excel para el servicio: claro, sin historial. Una hoja de resumen y una por
# solicitud, agrupado por resultado (lo que se puede usar ya, primero).
QUE_HACER = {
    "ya_esta": "Usar este código. No hace falta pedir el alta.",
    "generico": "Usar este código genérico y poner el detalle en la especificación del pedido.",
    "revisar": "Hay algo parecido pero no igual: confirmar con el servicio si sirve.",
    "no_esta": "Pedir el alta (todavía no figura en el Catálogo WEB).",
}
_COLOR_XLSX = {"ya_esta": "verde", "generico": "azul", "revisar": "amarillo", "no_esta": "rojo"}


def _nombres_catalogo():
    from app.services import catalogo_diario, control_altas

    vigente = catalogo_diario.ultima_copia(current_app.instance_path)
    return control_altas.leer_completo(vigente) if vigente else {}


def _como_figura(codigos, catalogo):
    salida = []
    for c in re.findall(r"\d+\.\d+\.\d+\.\d+", codigos):
        if c in catalogo:
            el, it = " ".join(catalogo[c][3].split()), " ".join(catalogo[c][6].split())
            mismo = el.lower() in it.lower() or it.lower() in el.lower()
            salida.append(f"{c}: {it}" if mismo else f"{c}: {el} — {it}")
    return "\n".join(salida)


def libro_usuario(solicitudes):
    from app.models.revision_nomenclador import hora_ar

    catalogo = _nombres_catalogo()
    hojas, resumen = [], []
    for s in solicitudes:
        items = sorted(s.items, key=lambda i: (ORDEN_CATALOGO.index(i.estado_catalogo), i.renglon))
        filas, colores = [], []
        for i in items:
            nota = "" if i.nota.startswith("No se encontró") else i.nota
            filas.append([i.renglon, i.nombre, ESTADOS_CATALOGO[i.estado_catalogo][0], i.codigos_catalogo,
                          _como_figura(i.codigos_catalogo, catalogo), QUE_HACER[i.estado_catalogo],
                          SEGUIMIENTO[i.seguimiento][0], i.codigo_asignado, nota])
            colores.append(_COLOR_XLSX[i.estado_catalogo])
        c = s.cuenta("estado_catalogo")
        resumen.append([s.servicio, s.expediente, len(s.items)] + [c[k] for k in ORDEN_CATALOGO])
        hojas.append((s.servicio, ["N° en la planilla", "Artículo pedido", "Resultado", "Código a usar",
                                   "Cómo figura en el Catálogo WEB", "Qué hacer", "Seguimiento",
                                   "Código asignado", "Aclaración"],
                      filas, [10, 48, 12, 18, 50, 42, 18, 16, 60], colores))
    vacia = [""] * 7
    total = ["TOTAL", "", sum(r[2] for r in resumen)] + [sum(r[3 + j] for r in resumen) for j in range(4)]
    chequeo = max((s.chequeada_en for s in solicitudes if s.chequeada_en), default=None)
    pie = [total, vacia, [f"Catálogo WEB consultado: {hora_ar(chequeo) or '—'}."] + [""] * 6, vacia,
           ["QUÉ SIGNIFICA CADA RESULTADO"] + [""] * 6]
    pie += [[ESTADOS_CATALOGO[k][0], QUE_HACER[k]] + [""] * 5 for k in ORDEN_CATALOGO]
    colores = [None] * (len(resumen) + 5) + [_COLOR_XLSX[k] for k in ORDEN_CATALOGO]
    hojas.insert(0, ("Resumen", ["Servicio", "Expediente", "Artículos pedidos"]
                     + [ESTADOS_CATALOGO[k][0] for k in ORDEN_CATALOGO],
                     resumen + pie, [26, 60, 18, 12, 12, 12, 12], colores))
    return xlsx.libro(hojas)


def _respuesta_xlsx(datos, nombre):
    return Response(datos, mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": f'attachment; filename="{nombre}"'})


@admin_bp.route("/solicitudes-faltantes/excel")
@requiere_admin
def solicitudes_faltantes_excel():
    solicitudes = SolicitudFaltantes.query.order_by(SolicitudFaltantes.enviada_en, SolicitudFaltantes.id).all()
    return _respuesta_xlsx(libro_usuario(solicitudes), f"Resultado_Solicitudes_Faltantes_{date.today():%d-%m-%Y}.xlsx")


@admin_bp.route("/solicitudes-faltantes/<int:sol_id>/excel")
@requiere_admin
def solicitud_faltantes_excel(sol_id):
    sol = db.session.get(SolicitudFaltantes, sol_id) or abort(404)
    nombre = re.sub(r"[^A-Za-z0-9]+", "_", sol.servicio).strip("_")
    return _respuesta_xlsx(libro_usuario([sol]), f"Resultado_{nombre}_{date.today():%d-%m-%Y}.xlsx")


# Planilla para mandar al Nomenclador: el mismo formato que la planilla
# modelo, solo con lo que de verdad falta pedir (sin repetidos).
ENCABEZADO_MODELO = ["Tabla.bienServicio.especie", "Tabla.bienServicio.familia", "Tabla.bienServicio.elemento",
                     "Item especifico", "art_desc", "Clasificador de Gastos"]
NO_ENVIAR = {"usar_existente", "rechazado", "dado_de_alta"}


def para_enviar(sol):
    vistos, salida = set(), []
    for i in sol.items:
        clave = re.sub(r"[^a-z0-9]+", " ", i.nombre.lower()).strip()
        if i.estado_catalogo == "no_esta" and i.seguimiento not in NO_ENVIAR and clave not in vistos:
            vistos.add(clave)
            salida.append(i)
    return salida


@admin_bp.route("/solicitudes-faltantes/<int:sol_id>/planilla-envio")
@requiere_admin
def solicitud_faltantes_envio(sol_id):
    sol = db.session.get(SolicitudFaltantes, sol_id) or abort(404)
    filas = [[i.especie, i.familia, i.elemento, i.nombre, i.art_desc, i.clasificador] for i in para_enviar(sol)]
    nombre = re.sub(r"[^A-Za-z0-9]+", "_", sol.servicio).strip("_")
    return _respuesta_xlsx(xlsx.libro([("Hoja1", ENCABEZADO_MODELO, filas, [14, 14, 14, 70, 14, 18])]),
                           f"Solicitud_Articulos_Faltantes_{nombre}_{date.today():%d-%m-%Y}.xlsx")


# Aviso diario: cuando el Catálogo WEB suma ítems, se buscan entre ellos los
# renglones que todavía esperan el alta. No marca nada como dado de alta: lo
# pasa a «Revisar» con el código encontrado y lo deja en el historial.
ESPERAN = {"pendiente", "consultado", "cargado", "pedido"}


def buscar_altas(codigos_nuevos, catalogo_completo, quien="Catálogo diario"):
    from app.services import control_altas

    nuevos = {c: catalogo_completo[c] for c in codigos_nuevos if c in catalogo_completo}
    # Se vigilan los que no están y también los que se pidieron con un genérico (ej. Anatomía
    # Patológica: se pidió el ítem específico dentro de un elemento que ya existía).
    items = ItemSolicitudFaltante.query.filter(
        ItemSolicitudFaltante.seguimiento.in_(ESPERAN),
        db.or_(ItemSolicitudFaltante.estado_catalogo == "no_esta",
               db.and_(ItemSolicitudFaltante.estado_catalogo == "generico",
                       ItemSolicitudFaltante.seguimiento == "pedido"))).all()
    if not nuevos or not items:
        return []
    buscador = control_altas.Buscador(nuevos)
    hallados = []
    for i in items:
        candidatos = [h for h in buscador.buscar(i.nombre) or []
                      if h["pct"] >= 100 * control_altas.UMBRAL and h["misma_medida"]]
        if candidatos:
            codigos = ", ".join(h["codigo"] for h in candidatos[:3])
            textos = "; ".join(f'{h["codigo"]} {" ".join(nuevos[h["codigo"]][6].split())}' for h in candidatos[:3])
            if i.estado_catalogo == "generico" and i.codigos_catalogo:
                codigos = f"{i.codigos_catalogo} · nuevo: {codigos}"  # no se pierde el genérico
            i.estado_catalogo, i.codigos_catalogo = "revisar", codigos
            registrar(i, f"Apareció en el Catálogo WEB un ítem nuevo parecido: {textos}. Confirmar si es el alta pedida.",
                      quien)
            hallados.append((i.solicitud.servicio, i.renglon, i.nombre, textos))
    db.session.commit()
    return hallados
