import io
import os

import docx

from app.services import formularios_lc as fl

EJEMPLOS = os.path.join(os.path.dirname(__file__), "datos")


def _ejemplo(nombre):
    with open(os.path.join(EJEMPLOS, nombre), "rb") as f:
        return f.read()


def _subir(client, ruta, nombre):
    return client.post(ruta, data={"reporte_pedido": (io.BytesIO(_ejemplo(nombre)), nombre)},
                       content_type="multipart/form-data")


def _texto(respuesta):
    d = docx.Document(io.BytesIO(respuesta.data))
    return "\n".join(c.text for t in d.tables for r in t.rows for c in r.cells)


def test_formularios_genericos_con_pedido_de_otro_servicio(client):
    r = _subir(client, "/formularios", "pedido_1999_bioingenieria.html")
    assert r.status_code == 200
    assert "Pedido N.º 1999 listo" in r.get_data(as_text=True)

    for doc in ("lc01", "lc03", "lc02", "lc12"):
        r = client.get(f"/formularios/{doc}.docx")
        assert r.status_code == 200
        assert r.mimetype.endswith("wordprocessingml.document")

    lc01 = _texto(client.get("/formularios/lc01.docx"))
    lc03 = _texto(client.get("/formularios/lc03.docx"))
    r_lc02 = client.get("/formularios/lc02.docx")
    lc02 = _texto(r_lc02)
    for texto in (lc01, lc03, lc02):
        assert "Oxigenoterapia" not in texto
        assert "MINDRAY" in texto.upper()
    assert "ANMAT" not in lc03  # lo fijo de /neumo no se cuela
    assert "Área Solicitante: Bioingeniería\n" in lc03  # el sector tal cual, sin el sector destino

    d_lc02 = docx.Document(io.BytesIO(r_lc02.data))
    assert d_lc02.paragraphs[1].text == "Área Solicitante: Bioingeniería"
    # nada del pedido real que se usó como base de la plantilla vacía
    assert "Biología Molecular" not in lc02
    assert "781.199" not in lc02


def test_neumo_sigue_con_sus_datos_fijos(client):
    _subir(client, "/neumo", "pedido_2149_oxigenoterapia.html")
    lc03 = _texto(client.get("/neumo/lc03.docx"))
    assert "ANMAT" in lc03
    assert "Oxigenoterapia domiciliaria" in _texto(client.get("/neumo/lc01.docx"))


def test_neumo_lc12_trae_los_proveedores_de_oxigenoterapia(client):
    """La nómina de oferentes de /neumo ya viene con Air Liquide y Praxair
    cargados (los únicos dos proveedores de este circuito); la de
    /formularios sigue en blanco."""
    neumo_lc12 = _texto(client.get("/neumo/lc12.docx"))
    assert "AIR LIQUIDE" in neumo_lc12
    assert "PRAXAIR" in neumo_lc12

    generico_lc12 = _texto(client.get("/formularios/lc12.docx"))
    assert "AIR LIQUIDE" not in generico_lc12
    assert "PRAXAIR" not in generico_lc12


def test_formularios_sin_pedido_vuelve_a_subir(client):
    r = client.get("/formularios/lc01.docx")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/formularios")


def test_formularios_rechaza_archivo_que_no_es_html(client):
    r = client.post("/formularios", data={"reporte_pedido": (io.BytesIO(b"%PDF-1.4 esto no es un reporte"), "pedido.pdf")},
                    content_type="multipart/form-data")
    assert r.status_code == 200
    assert "tiene que ser el Reporte de Pedido en formato .html" in r.get_data(as_text=True)


def test_formularios_refresca_en_blanco_pero_neumo_no(client):
    """Pedido explícito de la usuaria: al volver a /formularios (ej. F5), la
    pantalla tiene que arrancar en blanco, no seguir mostrando el pedido de
    la visita anterior. /neumo no se tocó: mantiene el comportamiento viejo."""
    _subir(client, "/formularios", "pedido_1999_bioingenieria.html")
    r = client.get("/formularios")
    assert "Pedido N.º 1999 listo" not in r.get_data(as_text=True)
    # pero la sesión sigue viva: las descargas siguen andando sin volver a subir
    assert client.get("/formularios/lc01.docx").status_code == 200

    _subir(client, "/neumo", "pedido_2149_oxigenoterapia.html")
    r = client.get("/neumo")
    assert "listo" in r.get_data(as_text=True)


def test_pedido_grande_no_infla_la_cookie_de_sesion(client, monkeypatch):
    """Regresión: un pedido con muchos renglones guardado entero en la cookie
    de sesión hacía que nginx cortara la respuesta con 502 (header de
    respuesta demasiado grande). Ahora solo un token va en la cookie."""
    datos = fl.parsear_reporte_pedido(_ejemplo("pedido_1999_bioingenieria.html"))
    base = datos["renglones"][0]
    datos_grandes = {**datos, "renglones": [{**base, "numero": i} for i in range(1, 301)]}
    monkeypatch.setattr(fl, "parsear_reporte_pedido", lambda contenido: datos_grandes)

    r = client.post("/formularios", data={"reporte_pedido": (io.BytesIO(b"x"), "pedido.html")},
                     content_type="multipart/form-data")
    assert r.status_code == 200
    assert len(r.headers.get("Set-Cookie", "")) < 2000

    lc01 = client.get("/formularios/lc01.docx")
    assert lc01.status_code == 200
    doc = docx.Document(io.BytesIO(lc01.data))
    assert len(doc.tables[0].rows) >= 300  # los 300 renglones, clonados server-side


def test_lc03_con_mas_de_diez_renglones():
    datos = fl.parsear_reporte_pedido(_ejemplo("pedido_1999_bioingenieria.html"))
    base = datos["renglones"][0]
    datos["renglones"] = [{**base, "numero": i} for i in range(1, 13)]
    t = fl.generar_lc03(datos, "Área", "15/12/2026").tables[0]
    numeros = [t.rows[i].cells[0].text for i in range(4, 16)]
    assert numeros == [str(i) for i in range(1, 13)]
