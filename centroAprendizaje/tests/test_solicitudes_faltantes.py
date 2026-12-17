import io
from datetime import date

from app.admin.solicitudes_faltantes import crear_solicitud, filas_planilla
from app.extensions import db
from app.models import ItemSolicitudFaltante, SolicitudFaltantes
from app.services import xlsx

ENCABEZADO = ["Tabla.bienServicio.especie", "Tabla.bienServicio.familia", "Tabla.bienServicio.elemento",
              "Item especifico", "art_desc", "Clasificador de Gastos"]


def _planilla(filas):
    return xlsx.libro([("Hoja1", ENCABEZADO, filas, [10] * 6)])


def test_leer_planilla_modelo():
    filas = filas_planilla(_planilla([["37", "2", "1", "TSH  (ECLIA)", "", "2.5.1.0"], ["", "", "", "", "", ""]]))
    assert filas == [{"especie": "37", "familia": "2", "elemento": "1", "nombre": "TSH (ECLIA)",
                      "art_desc": "", "clasificador": "2.5.1.0"}]


def _crear(app):
    with app.app_context():
        filas = [{"especie": "37", "familia": "2", "elemento": "1", "nombre": "TSH (ECLIA)", "clasificador": "2.5.1.0"},
                 {"especie": "37", "familia": "2", "elemento": "1", "nombre": "PSA (ECLIA)", "clasificador": "2.5.1.0"}]
        sol = crear_solicitud("Laboratorio", "FORM-1", date(2026, 12, 3), "x.xlsx", filas,
                              {"TSH (ECLIA)": ("ya_esta", "37.2.435.1", "TSH.")})
        db.session.commit()
        return sol.id


def test_carga_y_cuenta(app):
    sol_id = _crear(app)
    with app.app_context():
        sol = db.session.get(SolicitudFaltantes, sol_id)
        assert sol.cuenta("estado_catalogo") == {"ya_esta": 1, "generico": 0, "revisar": 0, "no_esta": 1}
        assert all(len(i.eventos) == 1 for i in sol.items)


def test_editar_renglon_deja_historial(app, admin_client):
    sol_id = _crear(app)
    with app.app_context():
        item_id = ItemSolicitudFaltante.query.filter_by(nombre="PSA (ECLIA)").one().id
    r = admin_client.post(f"/admin/solicitudes-faltantes/item/{item_id}", data={
        "estado_catalogo": "no_esta", "codigos_catalogo": "", "seguimiento": "pedido",
        "codigo_asignado": "", "nota": ""})
    assert r.status_code == 302
    with app.app_context():
        item = db.session.get(ItemSolicitudFaltante, item_id)
        assert item.seguimiento == "pedido"
        assert len(item.eventos) == 2 and "Alta pedida" in item.eventos[0].detalle
    assert admin_client.get(f"/admin/solicitudes-faltantes/{sol_id}").status_code == 200
    assert admin_client.get("/admin/solicitudes-faltantes").status_code == 200
    r = admin_client.get(f"/admin/solicitudes-faltantes/{sol_id}?xlsx=1")
    assert r.status_code == 200 and xlsx.leer(r.data)[0][1][4] == "TSH (ECLIA)"


def test_requiere_admin(client):
    assert client.get("/admin/solicitudes-faltantes").status_code == 302


def test_checklist_por_servicio(app, admin_client):
    _crear(app)
    with app.app_context():
        item = ItemSolicitudFaltante.query.filter_by(nombre="PSA (ECLIA)").one()
        item.seguimiento = "dado_de_alta"
        db.session.commit()
    html = admin_client.get("/admin/solicitudes-faltantes").get_data(as_text=True)
    assert "Checklist por servicio" in html
    # TSH ya estaba "ya_esta" con seguimiento default "pendiente": falta 1 de 2 → Pendiente.
    assert "⏳ Pendiente" in html and "1/2 dado de alta" in html
    with app.app_context():
        otro = ItemSolicitudFaltante.query.filter_by(nombre="TSH (ECLIA)").one()
        otro.seguimiento = "dado_de_alta"
        db.session.commit()
    html = admin_client.get("/admin/solicitudes-faltantes").get_data(as_text=True)
    assert "✅ Completo" in html and "2/2 dado de alta" in html


def test_subir_planilla(app, admin_client):
    datos = _planilla([["37", "2", "1", "TSH (ECLIA)", "", "2.5.1.0"]])
    r = admin_client.post("/admin/solicitudes-faltantes/subir", data={
        "servicio": "Micro", "expediente": "", "enviada_en": "2026-12-03",
        "planilla": (io.BytesIO(datos), "p.xlsx")}, content_type="multipart/form-data")
    assert r.status_code == 302
    with app.app_context():
        assert SolicitudFaltantes.query.filter_by(servicio="Micro").one().items[0].nombre == "TSH (ECLIA)"


def test_excel_para_el_servicio(app, admin_client):
    sol_id = _crear(app)
    for url in ("/admin/solicitudes-faltantes/excel", f"/admin/solicitudes-faltantes/{sol_id}/excel"):
        r = admin_client.get(url)
        assert r.status_code == 200
        hojas = xlsx.leer(r.data)
        assert hojas[0][1][:3] == ["Laboratorio", "FORM-1", "2"]
        assert [f[2] for f in hojas[1][1:]] == ["Ya está", "No está"]  # agrupado: primero lo que se usa ya


def test_planilla_para_enviar_solo_lo_que_falta(app, admin_client):
    sol_id = _crear(app)
    r = admin_client.get(f"/admin/solicitudes-faltantes/{sol_id}/planilla-envio")
    filas = xlsx.leer(r.data)[0]
    assert filas[0][3] == "Item especifico" and [f[3] for f in filas[1:]] == ["PSA (ECLIA)"]


def test_buscar_altas_entre_items_nuevos(app):
    from app.admin.solicitudes_faltantes import buscar_altas
    _crear(app)
    fila = ("37 - X", "37.2 - X", "37.2.900", "PSA", "2.5.1.0 Prod.", "37.2.900.1", "PSA ECLIA", "")
    with app.app_context():
        hallados = buscar_altas(["37.2.900.1"], {"37.2.900.1": fila})
        assert [h[2] for h in hallados] == ["PSA (ECLIA)"]
        item = ItemSolicitudFaltante.query.filter_by(nombre="PSA (ECLIA)").one()
        assert item.estado_catalogo == "revisar" and item.codigos_catalogo == "37.2.900.1"
        assert any("Apareció" in e.detalle for e in item.eventos)  # con la misma hora, el orden no es fijo


def test_buscar_altas_vigila_los_pedidos_con_generico(app):
    """Un renglón que se pidió con un genérico (alta del ítem específico dentro de un elemento
    existente) también avisa cuando aparece, y no pierde el código genérico."""
    from app.admin.solicitudes_faltantes import buscar_altas
    _crear(app)
    fila = ("37 - X", "37.2 - X", "37.2.900", "PSA", "2.5.1.0 Prod.", "37.2.900.1", "PSA ECLIA", "")
    with app.app_context():
        item = ItemSolicitudFaltante.query.filter_by(nombre="PSA (ECLIA)").one()
        item.estado_catalogo, item.codigos_catalogo, item.seguimiento = "generico", "37.2.1.1", "pedido"
        db.session.commit()
        assert [h[2] for h in buscar_altas(["37.2.900.1"], {"37.2.900.1": fila})] == ["PSA (ECLIA)"]
        item = ItemSolicitudFaltante.query.filter_by(nombre="PSA (ECLIA)").one()
        assert item.estado_catalogo == "revisar" and item.codigos_catalogo == "37.2.1.1 · nuevo: 37.2.900.1"
        # Un genérico que todavía no se pidió no se vigila.
        item.estado_catalogo, item.codigos_catalogo, item.seguimiento = "generico", "37.2.1.1", "pendiente"
        db.session.commit()
        assert buscar_altas(["37.2.900.1"], {"37.2.900.1": fila}) == []
