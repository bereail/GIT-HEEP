"""Ningún error se muestra crudo: siempre qué pasó y qué hacer (heurística 9 de Nielsen)."""
import os

ESTATICOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "static", "errores")


def test_metodo_no_permitido_explica_que_hacer(client):
    r = client.post("/recursos")
    assert r.status_code == 405
    texto = r.get_data(as_text=True)
    assert "Esta página no se abre así" in texto and "Ir al inicio" in texto


def test_pagina_inexistente_con_salidas(client):
    r = client.get("/no-existe-esta-pagina")
    assert r.status_code == 404
    assert "No encontramos esa página" in r.get_data(as_text=True)


def test_error_en_pedido_de_datos_vuelve_en_json(client):
    r = client.post("/buscar.json")
    assert r.status_code == 405
    assert r.is_json and "error" in r.get_json()


def test_paginas_de_servidor_caido_existen_y_no_dependen_de_la_app():
    for nombre in ("no-disponible.html", "archivo-grande.html", "demasiados-intentos.html"):
        html = open(os.path.join(ESTATICOS, nombre), encoding="utf-8").read()
        assert "Ir al inicio" in html
        assert "<script" not in html and "http" not in html.split("<body>")[1]  # todo local, sin dependencias
    assert 'http-equiv="refresh"' in open(os.path.join(ESTATICOS, "no-disponible.html"), encoding="utf-8").read()
