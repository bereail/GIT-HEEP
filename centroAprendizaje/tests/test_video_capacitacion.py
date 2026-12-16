import io
import os
import shutil

import pytest

from app.models import VideoCapacitacion


@pytest.fixture
def carpeta_videos(app):
    # Es la carpeta real del sitio (ahí viven los videos del repo): al terminar
    # se borra solo lo que subió la prueba, nunca la carpeta entera.
    carpeta = os.path.join(app.static_folder, "video", "capacitacion")
    antes = set(os.listdir(carpeta)) if os.path.isdir(carpeta) else None
    yield carpeta
    if antes is None:
        shutil.rmtree(carpeta, ignore_errors=True)
    else:
        for nombre in set(os.listdir(carpeta)) - antes:
            os.remove(os.path.join(carpeta, nombre))


def _mp4_falso():
    return io.BytesIO(b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 20)


def test_sin_sesion_no_puede_subir_ni_ver_el_panel(client):
    assert client.get("/admin/videos").status_code in (302, 401)
    assert client.post("/admin/videos", data={"titulo": "x"}).status_code in (302, 401)


def test_subir_video_lo_deja_disponible_en_recursos(admin_client, app, carpeta_videos):
    resp = admin_client.post(
        "/admin/videos",
        data={"titulo": "Cómo cargar un pliego", "descripcion": "Paso a paso", "archivo": (_mp4_falso(), "video.mp4")},
        content_type="multipart/form-data", follow_redirects=True,
    )
    assert resp.status_code == 200
    with app.app_context():
        videos = VideoCapacitacion.query.all()
        assert len(videos) == 1
        assert videos[0].titulo == "Cómo cargar un pliego"
        assert os.path.isfile(os.path.join(carpeta_videos, videos[0].nombre_archivo))

    publico = admin_client.get("/recursos/videos")
    assert publico.status_code == 200
    assert b"Co\xc3\xb3mo cargar un pliego" in publico.data or "Cómo cargar un pliego".encode() in publico.data


def test_resumen_queda_guardado_como_lista_de_items(admin_client, app, carpeta_videos):
    admin_client.post(
        "/admin/videos",
        data={
            "titulo": "Nomenclador de artículos",
            "resumen": "¿Qué es el Catálogo WEB?\n\n¿Cómo pido un alta?  \n¿Qué hago si no encuentro el artículo?",
            "archivo": (_mp4_falso(), "nomenclador.mp4"),
        },
        content_type="multipart/form-data", follow_redirects=True,
    )
    with app.app_context():
        video = VideoCapacitacion.query.one()
        assert video.resumen_items == [
            "¿Qué es el Catálogo WEB?",
            "¿Cómo pido un alta?",
            "¿Qué hago si no encuentro el artículo?",
        ]

    publico = admin_client.get("/recursos/videos")
    assert "¿Cómo pido un alta?".encode() in publico.data


def test_solo_se_aceptan_extensiones_de_video(admin_client, carpeta_videos):
    antes = set(os.listdir(carpeta_videos)) if os.path.isdir(carpeta_videos) else set()
    admin_client.post(
        "/admin/videos",
        data={"titulo": "Prueba", "archivo": (io.BytesIO(b"no es un video"), "informe.pdf")},
        content_type="multipart/form-data",
    )
    despues = set(os.listdir(carpeta_videos)) if os.path.isdir(carpeta_videos) else set()
    assert despues == antes  # no se guardó nada nuevo


def test_eliminar_video_borra_archivo_y_registro(admin_client, app, carpeta_videos):
    admin_client.post(
        "/admin/videos", data={"titulo": "A borrar", "archivo": (_mp4_falso(), "borrar.mp4")},
        content_type="multipart/form-data",
    )
    with app.app_context():
        video = VideoCapacitacion.query.one()
        video_id = video.id
        nombre_archivo = video.nombre_archivo
    admin_client.post(f"/admin/videos/{video_id}/eliminar")
    with app.app_context():
        assert VideoCapacitacion.query.count() == 0
    assert not os.path.isfile(os.path.join(carpeta_videos, nombre_archivo))
