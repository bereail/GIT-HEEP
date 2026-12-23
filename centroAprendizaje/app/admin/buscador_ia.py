"""Panel: buscador con IA del Catálogo WEB (ver `services/buscador_ia.py`).

Se registra sobre `admin_bp` (ver el final de `admin/routes.py`).
"""
from flask import current_app, render_template, request

from app.admin.auth import requiere_admin
from app.admin.routes import admin_bp
from app.seguridad import limitar
from app.services import buscador_ia


@admin_bp.route("/nomenclador/buscador-ia", methods=["GET", "POST"])
@requiere_admin
@limitar("buscador_ia", 30, 10 * 60)
def buscador_ia_vista():
    """GET: el formulario. POST: busca (cada búsqueda con IA son dos pedidos
    pagos a la API, por eso el límite de 30 cada 10 minutos)."""
    resultado = None
    if request.method == "POST":
        resultado = buscador_ia.buscar(request.form.get("pedido", ""), current_app.instance_path)
    return render_template("admin/buscador_ia.html", r=resultado, disponible=buscador_ia.disponible(),
                           max_texto=buscador_ia.MAX_TEXTO)
