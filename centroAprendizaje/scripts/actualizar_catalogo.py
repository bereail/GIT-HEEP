"""Comparación diaria con el Catálogo WEB (ver app/services/catalogo_diario.py).

En el servidor la corre cron CADA HORA con `--diario`, como
timbo-capacitaciones (scripts/servidor/instalar_catalogo_diario.sh): solo
trabaja a las 6 de la mañana de Argentina y una vez por día, sin importar en
qué zona horaria esté el servidor. A mano (corre siempre):
    .venv/bin/python scripts/actualizar_catalogo.py
Termina con código 1 si hubo error o alerta (queda registrado en /admin).

Si la corrida diaria termina en error o alerta, manda un mail (`avisar_falla`).
Además, los lunes manda un resumen semanal (`avisar_resumen_semanal`) con lo
acumulado en los últimos 7 días, para el control manual que complementa al
automático diario.
"""
import os
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.services import catalogo_diario  # noqa: E402

HORA_AR = 6
ZONA_AR = timezone(timedelta(hours=-3))   # Argentina: UTC−3 todo el año


def avisar_altas(registro):
    """Busca entre los ítems nuevos del catálogo los renglones de las solicitudes
    de faltantes que esperan el alta, y manda un mail si aparece alguno."""
    import json

    from app.admin.solicitudes_faltantes import buscar_altas
    from app.services import control_altas, notificaciones

    nuevos = [c for c, _ in json.loads(registro.detalle or "{}").get("nuevos", [])]
    catalogo = control_altas.leer_completo(os.path.join(catalogo_diario.carpeta_catalogo(app.instance_path),
                                                        registro.archivo))
    hallados = buscar_altas(nuevos, catalogo)
    print(f"Solicitudes de faltantes: {len(hallados)} renglones con un ítem nuevo parecido.")
    if hallados:
        cuerpo = "Aparecieron en el Catálogo WEB ítems parecidos a artículos que se pidieron dar de alta:\n\n"
        cuerpo += "\n".join(f"- {s} · renglón {n}: {nombre}\n  → {t}" for s, n, nombre, t in hallados)
        cuerpo += "\n\nQuedaron en «Revisar» en /admin/solicitudes-faltantes para confirmarlos."
        notificaciones._enviar(notificaciones.DESTINATARIO, f"[Centro de Aprendizaje] {len(hallados)} posibles altas "
                               "del Nomenclador", cuerpo, "aviso de altas del Nomenclador")


def avisar_falla(registro):
    """Manda un mail cuando la actualización del catálogo termina en error
    (no se pudo bajar o vino incompleto) o en alerta (bajaron las respuestas
    guardadas: posible pérdida de datos)."""
    from app.services import notificaciones

    if registro.estado == "alerta":
        asunto = "[Centro de Aprendizaje] Catálogo WEB: posible pérdida de datos"
    else:
        asunto = "[Centro de Aprendizaje] Catálogo WEB: no se pudo actualizar"
    cuerpo = f"La actualización del Catálogo WEB terminó en estado «{registro.estado}»:\n\n{registro.mensaje}\n\n" \
             "Revisar en /admin/servicios."
    notificaciones._enviar(notificaciones.DESTINATARIO, asunto, cuerpo, f"aviso de fallo del catálogo ({registro.estado})")


def avisar_resumen_semanal():
    """Mail de los lunes con lo acumulado en los últimos 7 días (ítems
    nuevos/quitados/cambiados/NO UTILIZAR y artículos del hospital a revisar
    de nuevo), para el control manual semanal además del automático diario."""
    import json

    from app.models.revision_servicio import ActualizacionCatalogo
    from app.services import notificaciones

    limite = datetime.now(timezone.utc) - timedelta(days=7)
    corridas = [c for c in ActualizacionCatalogo.query.filter(ActualizacionCatalogo.estado != "error")
                .order_by(ActualizacionCatalogo.en.desc()).limit(60).all()
                if c.en.replace(tzinfo=timezone.utc) >= limite]
    if not corridas:
        return
    corridas.reverse()   # de más vieja a más nueva
    afectados = {}
    for c in corridas:
        for a in json.loads(c.detalle or "{}").get("afectados", []):
            afectados[(a["codigo"], a["articulo"])] = a["aviso"]
    cuerpo = (
        f"Resumen semanal del Catálogo WEB: {len(corridas)} actualizaciones desde el {corridas[0].en:%d/%m}.\n\n"
        f"- Ítems nuevos: {sum(c.nuevos for c in corridas)}\n"
        f"- Ítems quitados: {sum(c.quitados for c in corridas)}\n"
        f"- Ítems con el texto cambiado: {sum(c.cambiados for c in corridas)}\n"
        f"- Ítems que pasaron a «NO UTILIZAR»: {sum(c.no_utilizar for c in corridas)}\n"
        f"- Artículos del hospital a revisar de nuevo: {len(afectados)}\n"
    )
    if afectados:
        cuerpo += "\n" + "\n".join(f"- {cod or '(sin código)'}: {art}" for cod, art in sorted(afectados)[:50])
    cuerpo += "\n\nEste es el control manual semanal: conviene mirar /admin/servicios y confirmar que todo esté bien."
    notificaciones._enviar(notificaciones.DESTINATARIO, "[Centro de Aprendizaje] Resumen semanal del Catálogo WEB",
                           cuerpo, "resumen semanal del catálogo")


app = create_app()
with app.app_context():
    es_diario = "--diario" in sys.argv
    if es_diario:
        from app.models.revision_servicio import ActualizacionCatalogo

        ahora_ar = datetime.now(ZONA_AR)
        if ahora_ar.hour != HORA_AR:
            sys.exit(0)
        ultima = ActualizacionCatalogo.query.filter(ActualizacionCatalogo.estado != "error") \
            .order_by(ActualizacionCatalogo.en.desc()).first()
        if ultima and ultima.en.replace(tzinfo=timezone.utc).astimezone(ZONA_AR).date() == ahora_ar.date():
            sys.exit(0)   # hoy ya se actualizó
    ruta = app.config["SQLALCHEMY_DATABASE_URI"].replace("sqlite:///", "", 1)
    # «--ya-marcado»: lo lanzó el panel, que ya dejó la marca de «en curso».
    if "--ya-marcado" not in sys.argv and catalogo_diario.en_curso(app.instance_path):
        print("Ya hay una actualización en curso: no se corre otra.")
        sys.exit(0)
    marca = catalogo_diario.marca_en_curso(app.instance_path)
    try:
        r = catalogo_diario.actualizar(app.instance_path, ruta)
    finally:
        try:
            os.remove(marca)
        except OSError:
            pass
    print(f"{r.en:%Y-%m-%d %H:%M} {r.estado}: {r.mensaje} | ítems {r.items}, nuevos {r.nuevos}, quitados {r.quitados}, "
          f"cambiados {r.cambiados}, NO UTILIZAR {r.no_utilizar}, artículos afectados {r.afectados}, respuestas {r.respuestas}")
    if r.estado == "ok":
        if r.nuevos:
            avisar_altas(r)
        if es_diario and datetime.now(ZONA_AR).weekday() == 0:   # lunes: control manual semanal
            avisar_resumen_semanal()
    else:
        avisar_falla(r)
    sys.exit(0 if r.estado == "ok" else 1)
