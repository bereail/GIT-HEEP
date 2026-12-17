"""Qué se ve de entrada en una lección y qué queda plegado en «Más información»."""
from app import dividir_bloques_leccion


def tipos(bloques):
    return [b["type"] for b in bloques]


def test_a_la_vista_lo_necesario_y_un_solo_aviso():
    bloques = [
        {"type": "text"}, {"type": "tip"}, {"type": "warning", "text": "1"}, {"type": "prereq"},
        {"type": "step"}, {"type": "concepts"}, {"type": "warning", "text": "2"}, {"type": "step"},
        {"type": "diagram"}, {"type": "video"}, {"type": "pdf"}, {"type": "link"}, {"type": "practice"},
    ]
    vista, plegado = dividir_bloques_leccion(bloques)
    assert tipos(vista) == ["text", "warning", "prereq", "step", "step", "diagram"]
    assert vista[1]["text"] == "1"
    assert tipos(plegado) == ["tip", "concepts", "warning", "video", "pdf", "link", "practice"]


def test_titulo_sin_contenido_visible_va_plegado():
    bloques = [{"type": "heading", "text": "A"}, {"type": "step"},
               {"type": "heading", "text": "B"}, {"type": "tip"}, {"type": "video"}]
    vista, plegado = dividir_bloques_leccion(bloques)
    assert tipos(vista) == ["heading", "step"]
    assert tipos(plegado) == ["heading", "tip", "video"]


def test_leccion_vacia():
    assert dividir_bloques_leccion(None) == ([], [])
