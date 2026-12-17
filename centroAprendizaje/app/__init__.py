import os
import re
import subprocess

from flask import Flask, jsonify, render_template, request
from flask_wtf import CSRFProtect

from app.extensions import db, migrate

csrf = CSRFProtect()


def _fecha_ultimo_commit(formato, *rutas):
    """Fecha del último commit (de todo el repo, o solo de `rutas`) según
    `formato`. Se toma de git (nunca queda desactualizada a mano); si no hay
    git disponible (por ejemplo en un entorno de test), queda vacía."""
    try:
        salida = subprocess.run(
            ["git", "log", "-1", "--format=%cd", f"--date=format:{formato}", "--", *rutas],
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            capture_output=True, text=True, timeout=5, check=True,
        )
        return salida.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def _version_sistema():
    """Fecha del último commit desplegado («YYYY/MM/DD HH:MM»), para el topbar."""
    return _fecha_ultimo_commit("%Y/%m/%d %H:%M")


# El contenido de cada tema sale de su JSON: la fecha de su último commit es
# «Contenido actualizado al …» en la portada del tema (aparte de la versión
# del sistema, que cambia con cualquier deploy).
CONTENIDO_POR_TEMA = {
    "mihospital": "scripts/content_mihospital.json",
    "timbo-compras": "scripts/content_timbo_compras.json",
    "timbo-expedientes": "scripts/content_timbo_expedientes.json",
}


# Temas con glosario propio (página propia y términos que se explican dentro
# del texto). Los de TIMBÓ usan el Diccionario de Recursos.
TEMAS_CON_GLOSARIO_PROPIO = {"mihospital"}


def nombres_del_termino(termino):
    """Cómo puede aparecer un término en el texto: sin comillas ni aclaración
    entre paréntesis, y cada variante de «A / B» por separado."""
    limpio = re.sub(r"\s*\([^)]*\)", "", termino.replace('"', "")).strip()
    return [n.strip() for n in limpio.split(" / ") if len(n.strip()) >= 3]


def _fechas_contenido():
    fechas = {slug: _fecha_ultimo_commit("%d/%m/%Y", ruta) for slug, ruta in CONTENIDO_POR_TEMA.items()}
    return {slug: f for slug, f in fechas.items() if f}


# Lo que se ve de entrada en una lección: lo necesario para hacerla. El resto
# (consejos, definiciones, más avisos, videos, PDF, enlaces) queda plegado en
# «Más información»: está para quien quiera ampliar, sin agobiar a la vista.
BLOQUES_A_LA_VISTA = {"text", "heading", "prereq", "step", "diagram"}


def dividir_bloques_leccion(bloques):
    """(a la vista, plegados), cada parte en su orden original. Un solo aviso
    a la vista (el primero); un título queda a la vista solo si le sigue algo
    visible antes del próximo título (si no, va con lo plegado)."""
    bloques = list(bloques or [])
    a_la_vista, aviso = [], False
    for i, b in enumerate(bloques):
        tipo = b.get("type")
        if tipo == "warning" and not aviso:
            aviso = True
            a_la_vista.append(i)
        elif tipo in BLOQUES_A_LA_VISTA:
            a_la_vista.append(i)
    elegidos = set()
    for k, i in enumerate(a_la_vista):
        if bloques[i].get("type") == "heading":
            sig = a_la_vista[k + 1] if k + 1 < len(a_la_vista) else None
            if sig is None or bloques[sig].get("type") == "heading":
                continue
        elegidos.add(i)
    return ([b for i, b in enumerate(bloques) if i in elegidos],
            [b for i, b in enumerate(bloques) if i not in elegidos])


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(
        app.instance_path, "centro_aprendizaje.sqlite3"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JSON_AS_ASCII"] = False

    app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024  # 8 MB

    # Se calcula una sola vez al iniciar (no en cada pedido): correr git de
    # más no tiene sentido si el commit desplegado no cambia hasta el próximo reinicio.
    version_sistema = _version_sistema()
    app.config["FECHAS_CONTENIDO"] = _fechas_contenido()

    @app.context_processor
    def _inyectar_version():
        return {"version_sistema": version_sistema}

    # Los .js y .css de /static llevan «?v=<fecha de modificación>»: cuando se
    # deploya un cambio, el navegador baja el nuevo en vez de usar el viejo
    # guardado (si no, la pantalla puede quedar mezclada).
    @app.url_defaults
    def _version_estaticos(endpoint, values):
        if (endpoint == "static" and "v" not in values
                and (str(values.get("filename", "")).endswith((".js", ".css"))
                     or str(values.get("filename", "")).startswith(("video/", "img/")))):
            ruta = os.path.join(app.static_folder, values["filename"])
            # Solo archivos: una carpeta (ej. «img/mihospital», que después se
            # completa con el nombre de la imagen) no lleva «?v=».
            if os.path.isfile(ruta):
                values["v"] = int(os.stat(ruta).st_mtime)

    # Secretos (SECRET_KEY, ADMIN_PASSWORD) desde variables de entorno, cookies
    # seguras, encabezados HTTP y proxy. Nunca hay contraseña por defecto.
    from app import seguridad

    seguridad.aplicar(app)

    # Para tests: pisa config (p. ej. SQLALCHEMY_DATABASE_URI) ANTES de
    # inicializar las extensiones, para que no quede ligado a la base real.
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    from app import models  # noqa: F401 — registra los modelos en SQLAlchemy

    from app.ui.routes import ui_bp

    app.register_blueprint(ui_bp)

    from app.admin.routes import admin_bp

    app.register_blueprint(admin_bp)

    from app.revision.routes import revision_bp

    app.register_blueprint(revision_bp)

    from app.servicio.routes import servicio_bp

    app.register_blueprint(servicio_bp)

    from app.procesos.routes import procesos_bp

    app.register_blueprint(procesos_bp)

    from app.models.revision_nomenclador import codigo_hospital, hora_ar

    app.add_template_filter(hora_ar, "hora_ar")
    app.add_template_filter(codigo_hospital, "codigo_hospital")

    def numero_ar(valor):
        """17934 → «17.934»; 0.3 → «0,3» (formato argentino)."""
        if isinstance(valor, float) and not valor.is_integer():
            return f"{valor:,.1f}".replace(",", "\x00").replace(".", ",").replace("\x00", ".")
        return f"{int(valor or 0):,}".replace(",", ".")
    app.add_template_filter(numero_ar, "numero_ar")

    @app.template_global()
    def tutoriales_para_js(categoria):
        """Lista mínima [{slug}, ...] que progreso.js necesita para calcular
        el % de avance de una categoría leyendo localStorage."""
        return [{"slug": t.slug} for t in categoria.tutoriales]

    @app.template_global()
    def glosario_tema_para_js(tema):
        """Términos verificados del glosario propio del tema, para explicarlos
        dentro del texto. Vacío si el tema no tiene glosario propio."""
        if not tema or tema.slug not in TEMAS_CON_GLOSARIO_PROPIO:
            return []
        return [
            {"termino": e.termino, "nombres": nombres_del_termino(e.termino),
             "definicion": e.definicion, "modulo": e.modulo or ""}
            for e in tema.entradas_glosario if e.verificado
        ]

    @app.template_global()
    def dividir_bloques(bloques):
        return dividir_bloques_leccion(bloques)

    @app.template_global()
    def categorias_para_js(tema):
        """Igual que `tutoriales_para_js`, pero para todas las categorías de
        un tema (usado para la barra de progreso total)."""
        return [
            {"slug": c.slug, "tutoriales": tutoriales_para_js(c)}
            for c in tema.categorias
        ]

    @app.errorhandler(404)
    def no_encontrado(_error):
        return render_template("404.html"), 404

    @app.errorhandler(429)
    def demasiados_pedidos(_error):
        return render_template("error.html", titulo="Demasiados intentos",
                               mensaje="Hiciste muchos pedidos seguidos. Esperá unos minutos y probá de nuevo."), 429

    # Ningún error se muestra «crudo» (heurística 9 de Nielsen: decir qué pasó y qué hacer).
    # Los pedidos de datos (.json, chatbot) reciben el mismo mensaje en JSON, para que la
    # pantalla lo muestre en su lugar en vez de romperse.
    def _mostrar_error(codigo, titulo, mensaje):
        if request.path.endswith(".json") or "/chatbot" in request.path or request.accept_mimetypes.best == "application/json":
            return jsonify({"error": mensaje}), codigo
        return render_template("error.html", titulo=titulo, mensaje=mensaje, codigo=codigo), codigo

    from flask_wtf.csrf import CSRFError

    @app.errorhandler(CSRFError)
    def formulario_vencido(_error):
        return _mostrar_error(400, "El formulario se venció",
                      "La página estuvo abierta mucho tiempo y, por seguridad, el formulario ya no es válido. "
                      "Volvé atrás, recargá la página y envialo de nuevo (copiá antes lo que escribiste).")

    @app.errorhandler(400)
    def pedido_invalido(_error):
        return _mostrar_error(400, "No pudimos procesar el pedido",
                      "Faltó algún dato o llegó incompleto. Volvé atrás y probá de nuevo.")

    @app.errorhandler(403)
    def sin_permiso(_error):
        return _mostrar_error(403, "No tenés acceso a esta página",
                      "Esta parte es solo para quien administra el sitio. Si necesitás entrar, pedí el acceso.")

    @app.errorhandler(405)
    def metodo_no_permitido(_error):
        return _mostrar_error(405, "Esta página no se abre así",
                      "Llegaste a una dirección que solo funciona desde un botón o formulario. Volvé al inicio y entrá desde el menú.")

    @app.errorhandler(413)
    def archivo_grande(_error):
        return _mostrar_error(413, "El archivo es demasiado grande",
                      "Se pueden subir archivos de hasta 8 MB. Achicalo (por ejemplo, guardándolo en PDF o con menos calidad) y probá de nuevo.")

    @app.errorhandler(429)
    def demasiados_pedidos(_error):
        return _mostrar_error(429, "Demasiados intentos",
                      "Hiciste muchos pedidos seguidos. Esperá unos minutos y probá de nuevo.")

    @app.errorhandler(500)
    def error_interno(_error):
        # Sin detalles técnicos: el detalle queda en el log del servidor.
        return _mostrar_error(500, "Algo salió mal",
                      "Hubo un error al procesar el pedido. No es algo que hiciste vos. Probá de nuevo en un rato; "
                      "si sigue pasando, avisanos desde «Tengo una duda».")

    @app.errorhandler(503)
    def no_disponible(_error):
        return _mostrar_error(503, "El sitio no está disponible en este momento",
                      "Puede estar actualizándose. Esperá un minuto y recargá la página.")

    return app
