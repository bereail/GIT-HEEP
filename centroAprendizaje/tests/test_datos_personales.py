import importlib.util
from pathlib import Path

_ruta = Path(__file__).resolve().parents[1] / "scripts" / "revisar_datos_personales.py"
_spec = importlib.util.spec_from_file_location("revisar_datos_personales", _ruta)
revisar = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(revisar)


def test_el_contenido_no_muestra_datos_de_personas():
    assert revisar.buscar() == []


def test_detecta_dni_e_historia_clinica():
    for texto in ("DNI 12.345.678", "H.C.: 123456", "CUIL 27-12345678-3", "Historia clínica nº 123456"):
        assert revisar.DATO.search(texto), texto
    for texto in ("Hasta $58.500.000", "Res. 114/2020", "Dec. 652/2020"):
        assert not revisar.DATO.search(texto), texto
