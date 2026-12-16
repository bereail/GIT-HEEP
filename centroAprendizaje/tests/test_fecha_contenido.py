from app.models import Tema


def test_portada_del_tema_muestra_fecha_de_contenido(app, client):
    with app.app_context():
        slug = Tema.query.first().slug
    app.config["FECHAS_CONTENIDO"] = {slug: "16/12/2026"}
    html = client.get(f"/temas/{slug}/").get_data(as_text=True)
    assert "tema-actualizado" in html and "actualizado al <b>16/12/2026</b>" in html


def test_sin_fecha_no_muestra_la_seccion(app, client):
    with app.app_context():
        slug = Tema.query.first().slug
    app.config["FECHAS_CONTENIDO"] = {}
    assert "tema-actualizado" not in client.get(f"/temas/{slug}/").get_data(as_text=True)
