from app import nombres_del_termino
from app.extensions import db
from app.models import EntradaGlosario, Tema


def _como_mihospital(app):
    with app.app_context():
        tema = Tema.query.first()
        tema.slug = "mihospital"
        db.session.add(EntradaGlosario(tema_id=tema.id, termino="Efector", definicion="El establecimiento de salud.", modulo="General"))
        db.session.add(EntradaGlosario(tema_id=tema.id, termino="Sin fuente", definicion="No va.", verificado=False))
        db.session.commit()


def test_nombres_del_termino():
    assert nombres_del_termino("H.C.") == ["H.C."]
    assert nombres_del_termino('"ANULADA" (estado)') == ["ANULADA"]
    assert nombres_del_termino("PreQx / Prequirúrgico") == ["PreQx", "Prequirúrgico"]
    assert nombres_del_termino("Score (Quirófano)") == ["Score"]


def test_mihospital_tiene_glosario_propio(app, client):
    _como_mihospital(app)
    r = client.get("/temas/mihospital/glosario")
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    assert "Efector" in html and "Sin fuente" not in html and "TIMBÓ" not in html


def test_mihospital_lleva_los_terminos_para_explicar_en_el_texto(app, client):
    _como_mihospital(app)
    html = client.get("/temas/mihospital/problemas").get_data(as_text=True)
    assert 'id="glosario-tema-datos"' in html and "glosario-tema.js" in html
    assert "/temas/mihospital/glosario" in html  # link del menú lateral


def test_los_otros_temas_siguen_yendo_al_diccionario(client):
    r = client.get("/temas/demo/glosario?q=OC")
    assert r.status_code == 302 and "/recursos/glosario" in r.headers["Location"] and "q=OC" in r.headers["Location"]
    assert "glosario-tema-datos" not in client.get("/temas/demo/problemas").get_data(as_text=True)


def test_paso_informativo_de_la_ruta_guiada_se_despliega(app, client):
    from app.models import PasoIntroductorio
    with app.app_context():
        tema = Tema.query.filter_by(slug="demo").first()
        db.session.add(PasoIntroductorio(tema_id=tema.id, orden=0, titulo="Conocer el sistema", descripcion="Para qué sirve."))
        db.session.commit()
    html = client.get("/temas/demo/quickstart").get_data(as_text=True)
    assert 'class="lesson-row lesson-row--info"' in html and "Para qué sirve." in html
