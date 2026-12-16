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


def test_novedades_de_timbo_no_aparece_en_mihospital(app, client):
    from app.extensions import db
    with app.app_context():
        Tema.query.first().slug = "mihospital"
        db.session.commit()
    html = client.get("/temas/mihospital/").get_data(as_text=True)
    assert "TIMBÓ" not in html and "rec-menu" not in html


def test_novedades_de_timbo_sigue_en_los_otros_temas(client):
    assert "Novedades de TIMBÓ" in client.get("/temas/demo/").get_data(as_text=True)
