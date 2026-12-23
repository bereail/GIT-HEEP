"""Buscador con IA del Catálogo WEB: con un cliente simulado (no llama a la API)."""
import json
import os
import time
from types import SimpleNamespace

import pytest

from app.services import buscador_ia as bia
from app.services import catalogo_diario as cd

ENC = '"' + '"|"'.join(cd.COLUMNAS) + '"\n'
ITEMS = {"19.1.5.1": ("PENDRIVE", "PENDRIVE 16 GB"), "19.1.5.2": ("MOUSE", "MOUSE OPTICO USB"),
         "19.1.5.3": ("DISCO RIGIDO EXTERNO", "DISCO RIGIDO EXTERNO 1 TB USB"),
         "19.1.5.4": ("TECLADO", "TECLADO USB NO UTILIZAR")}


def guardar_catalogo(instancia):
    carpeta = cd.carpeta_catalogo(instancia)
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, "catalogo_20261223_0805.csv")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("﻿" + ENC + "".join(f'"19 - INFORMATICA"|"19.1 - EQUIPOS"|19.1.5|"{b}"|"4.3.6"|{c}|"{i}"|\n'
                                    for c, (b, i) in ITEMS.items()))
    t = time.time()
    os.utime(ruta, (t, t))
    return ruta


class Falso:
    """Cliente que responde lo que se le cargue, en orden, y guarda los pedidos."""

    def __init__(self, *respuestas, stop="end_turn"):
        self.respuestas, self.pedidos, self.stop = list(respuestas), [], stop
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self._create))

    def _create(self, **kw):
        self.pedidos.append(kw)
        datos = self.respuestas.pop(0)
        return SimpleNamespace(stop_reason=self.stop, content=[SimpleNamespace(type="text", text=json.dumps(datos))])


@pytest.fixture()
def instancia(tmp_path):
    guardar_catalogo(str(tmp_path))
    bia._cache.update(ruta=None)
    return str(tmp_path)


def test_sin_texto_no_busca(instancia):
    r = bia.buscar("   ", instancia, usar_ia=True, cliente=Falso())
    assert r["resultados"] == [] and r["locales"] == [] and not r["ia"]


def test_sin_catalogo(tmp_path):
    bia._cache.update(ruta=None)
    assert bia.buscar("pendrive", str(tmp_path), usar_ia=False)["sin_catalogo"]


def test_sin_ia_solo_busca_por_palabras(instancia):
    r = bia.buscar("pen drive 16gb", instancia, usar_ia=False)
    assert not r["ia"] and r["locales"][0]["codigo"] == "19.1.5.1"


def test_los_no_utilizar_no_aparecen(instancia):
    assert not any(f["codigo"] == "19.1.5.4" for f in bia.buscar("teclado usb", instancia, usar_ia=False)["locales"])


def test_con_ia_usa_los_terminos_y_ordena(instancia):
    falso = Falso({"terminos": ["pendrive", "memoria usb", "PENDRIVE", "disco externo"]},
                  {"resultados": [{"codigo": "19.1.5.1", "pct": 95, "motivo": "Es un pendrive"},
                                  {"codigo": "99.9.9.9", "pct": 90, "motivo": "inventado"},
                                  {"codigo": "19.1.5.3", "pct": 140, "motivo": "  guarda  archivos "}]})
    r = bia.buscar("algo para guardar archivos que se enchufa por USB", instancia, usar_ia=True, cliente=falso)
    assert r["ia"] and not r["error"]
    assert r["terminos"] == ["PENDRIVE", "MEMORIA USB", "DISCO EXTERNO"]            # sin repetidos, en mayúsculas
    assert [f["codigo"] for f in r["resultados"]] == ["19.1.5.1", "19.1.5.3"]   # nada inventado
    assert r["resultados"][1]["pct"] == 100 and r["resultados"][1]["motivo"] == "guarda archivos"
    # El segundo pedido le manda a la IA los candidatos que encontró el buscador local.
    segundo = falso.pedidos[1]["messages"][0]["content"]
    assert "19.1.5.1 | PENDRIVE" in segundo and "19.1.5.4" not in segundo
    pedido = falso.pedidos[0]
    assert pedido["model"] == bia.MODELO and pedido["fallbacks"] == "default"
    assert pedido["output_config"]["format"]["type"] == "json_schema"


def test_negativa_de_la_ia_se_explica(instancia):
    r = bia.buscar("pendrive", instancia, usar_ia=True, cliente=Falso({"terminos": []}, stop="refusal"))
    assert r["ia"] and r["error"] and r["resultados"] == [] and r["locales"]


def test_error_de_conexion_se_explica(instancia):
    import anthropic

    class SinRed(Falso):
        def _create(self, **kw):
            raise anthropic.APIConnectionError(request=SimpleNamespace(method="POST", url="x"))
    r = bia.buscar("pendrive", instancia, usar_ia=True, cliente=SinRed())
    assert "conexión" in r["error"] and r["locales"]


def test_disponible_depende_de_la_clave(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert not bia.disponible()
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-prueba")
    assert bia.disponible()


def test_pantalla_sin_clave(admin_client, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    html = admin_client.get("/admin/nomenclador/buscador-ia").get_data(as_text=True)
    assert "Falta la clave de API" in html
    catalogo = {c: ["19 - INFORMATICA", "19.1 - EQUIPOS", "19.1.5", b, "4.3.6", c, i, ""] for c, (b, i) in ITEMS.items()}
    monkeypatch.setattr(bia, "_catalogo", lambda inst: (catalogo, bia.ca.Buscador(catalogo)))
    html = admin_client.post("/admin/nomenclador/buscador-ia", data={"pedido": "mouse usb"}).get_data(as_text=True)
    assert "19.1.5.2" in html and "Lo que encontró la IA" not in html


def test_pantalla_pide_admin(client):
    assert client.get("/admin/nomenclador/buscador-ia").status_code in (302, 401, 403)
