"""Planilla para repasar EN VIVO con un servicio (misma estructura que la de Intendencia, ver
CLAUDE.md «Metodología: planillas de alta por servicio»), a partir de un módulo de datos
`scripts/datos_altas_<servicio>.py` con USAR, ALTAS (explícitas), FAMILIAS (opcional: el resto se
agrupa por palabras), DUDAS y GRUPOS_AFUERA.

  1. QUEDARON AFUERA        — «no es de nuestro servicio» sin dueño, agrupados; avisa si OTRO servicio
                               lo tiene en su lista para pedir.
  2. DUDAS A DECIDIR        — una pregunta clara por fila.
  3. SOLICITADOS PARA ALTA  — lo que no existe en el Catálogo WEB, agrupado por el elemento sugerido.
  4. YA ESTÁN EN TIMBÓ      — lo que se puede comprar con un código existente + Especificación.

Uso: python scripts/armar_planilla_reunion_servicio.py <deposito|bioingenieria> <catalogo.csv> <salida.xlsx>
"""
import csv
import importlib
import json
import os
import re
import sys
import unicodedata

import openpyxl

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.datos_altas_intendencia import hoja  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(RAIZ, "timboDocumentacion", "nomenclador", "revision_nomenclador_por_servicio")
OTROS_JSON = {
    "Intendencia": ("intendencia", "control_altas_intendencia_15-12-2026.json"),
    "Depósito": ("deposito", "control_altas_deposito_17-12-2026.json"),
    "Bioingeniería": ("bioingenieria", "control_altas_bioingenieria_17-12-2026.json"),
}


def normal(t):
    t = "".join(c for c in unicodedata.normalize("NFD", str(t).upper()) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^A-Z0-9]+", " ", t).strip()


def principal(modulo, catalogo, salida):
    m = importlib.import_module(f"scripts.datos_altas_{modulo}")
    cat = {r[5]: r for r in list(csv.reader(open(catalogo, encoding="utf-8-sig"), delimiter="|"))[1:] if r[5]}
    elementos = {r[2] for r in cat.values()}
    d = json.load(open(os.path.join(BASE, m.CARPETA, m.JSON), encoding="utf-8"))
    filas = d["PARA PEDIR EL ALTA"][1:]
    por_n = {i: f for i, f in enumerate(filas, 1)}
    nombre = lambda n: por_n[n][4]  # noqa: E731

    # ---- clasificación: USAR / ALTAS explícitas / familias (el resto)
    usar = dict(m.USAR)
    altas = []  # (elemento, ítem, n, nota)
    cubiertas = list(usar)
    for ele, item, ns, nota in getattr(m, "ALTAS", []):
        for n in ns:
            altas.append((ele, item, n, nota))
        cubiertas += ns
    familias = getattr(m, "FAMILIAS", [])
    for n in range(1, len(filas) + 1):
        if n in cubiertas:
            continue
        nom = normal(nombre(n))
        ele = next((e for e, rx in familias if re.search(rx, nom)), getattr(m, "OTROS", None))
        assert ele, f"fila {n} sin clasificar: {nombre(n)}"
        if ele == "SERVICIO":
            usar[n] = (m.MANT, nombre(n), "Servicio genérico de electromedicina: el equipo y el trabajo van en la Especificación.")
        else:
            altas.append((ele, nombre(n).strip().upper(), n, ""))
        cubiertas.append(n)
    assert sorted(cubiertas) == list(range(1, len(filas) + 1)), set(range(1, len(filas) + 1)) ^ set(cubiertas)

    # ---- validación contra el catálogo del día
    for n, (cod, _, _) in usar.items():
        assert cod in cat, (n, cod)
        assert "NO UTILIZAR" not in f"{cat[cod][3]} {cat[cod][6]}".upper(), (n, cod)
    for ele, _, n, _ in altas:
        cod = ele.split()[0]
        if not ele.startswith(("NUEVO", "OTROS")) and not re.match(r"^\d+\.\d+$", cod):
            assert cod in elementos, (n, ele)

    # ---- 1. quedaron afuera (con cruce: ¿otro servicio lo tiene en su lista?)
    otros = {}
    for serv, (carp, arch) in OTROS_JSON.items():
        if serv == m.SERVICIO:
            continue
        ruta = os.path.join(BASE, carp, arch)
        if os.path.exists(ruta):
            o = json.load(open(ruta, encoding="utf-8"))
            for f in o["PARA PEDIR EL ALTA"][1:]:
                otros.setdefault(normal(f[4]), set()).add(f"{serv} (lo pidió para alta)")
            for f in o.get("REVISAR (POSIBLES ERRORES)", [])[1:]:
                if f[0].startswith("«No es de"):
                    otros.setdefault(normal(f[1]), set()).add(f"{serv} (también dijo que no es suyo)")
    fuera = [f[1] for f in d["REVISAR (POSIBLES ERRORES)"][1:] if f[0].startswith("«No es de")]
    grupos = {g: [] for g, _ in m.GRUPOS_AFUERA}
    grupos["Sueltos (sin un grupo claro)"] = []
    for art in fuera:
        g = next((g for g, rx in m.GRUPOS_AFUERA if re.search(rx, normal(art))), "Sueltos (sin un grupo claro)")
        grupos[g].append(art)
    filas_afuera, col_afuera, cruzados = [], [], 0
    for g, arts in grupos.items():
        for j, art in enumerate(sorted(arts)):
            ver = " · ".join(sorted(otros.get(normal(art), [])))
            cruzados += bool(ver)
            filas_afuera.append([g if j == 0 else "", art, ver, "", ""])
            col_afuera.append("amarillo" if ver else "rojo")
    assert len(filas_afuera) == len(fuera)

    # ---- 2. dudas
    filas_dudas = [[i, t, q, ""] for i, (t, q) in enumerate(m.DUDAS, 1)]

    # ---- 3. solicitados para alta (agrupados por elemento)
    altas.sort(key=lambda a: (a[0].startswith("NUEVO: OTROS"), a[0], a[1]))
    filas_alta, col_alta, previo = [], [], None
    for ele, item, n, nota in altas:
        f = por_n[n]
        filas_alta.append([ele if ele != previo else "", item, f[12], f[15], nota, ""])
        col_alta.append("amarillo" if (nota or f[15]) else "azul")
        previo = ele
    n_elementos = len({a[0] for a in altas})

    # ---- 4. ya están en TIMBÓ (agrupados por código)
    por_cod = {}
    for n, (cod, esp, nota) in usar.items():
        por_cod.setdefault(cod, []).append((n, esp, nota))
    filas_ya, col_ya = [], []
    for cod, items in sorted(por_cod.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        r = cat[cod]
        for j, (n, esp, nota) in enumerate(sorted(items)):
            filas_ya.append([f"{cod} — {r[3]} / {r[6]}" if j == 0 else "", nombre(n), esp, nota])
            col_ya.append("amarillo" if nota else "verde")

    wb = openpyxl.Workbook()
    resumen = [
        ["Para qué es esta planilla", f"Repasar junto con {m.SERVICIO}, en la reunión, todo lo que todavía necesita "
                                      "una decisión. Se completa ahí mismo."],
        ["Catálogo WEB usado", f"{os.path.basename(catalogo)} ({len(cat)} ítems)."],
        ["1. QUEDARON AFUERA", f"{len(filas_afuera)} artículos que {m.SERVICIO} dijo que no son suyos y que ningún otro "
                               f"servicio tiene en su bodega. {cruzados} aparecen en la lista de otro servicio (en "
                               "amarillo): ahí ya se sabe con quién hablar."],
        ["2. DUDAS A DECIDIR", f"{len(filas_dudas)} preguntas para decidir en la reunión."],
        ["3. SOLICITADOS PARA ALTA", f"{len(altas)} artículos sin código en el Catálogo WEB, agrupados en {n_elementos} "
                                     "elementos sugeridos. En amarillo, los que tienen una nota o un posible repetido."],
        ["4. YA ESTÁN EN TIMBÓ", f"{len(filas_ya)} artículos que se compran con un código existente: el detalle va en "
                                 "la Especificación. En amarillo, los que tienen algo para confirmar."],
        ["Total", f"{len(filas)} artículos «para pedir el alta» = {len(altas)} a pedir + {len(filas_ya)} con código existente."],
    ]
    hoja(wb, "RESUMEN", ["Dato", "Valor"], resumen, [26, 120], ["gris", "gris", "rojo", "amarillo", "azul", "verde", "gris"], primera=True)
    hoja(wb, "1. QUEDARON AFUERA", ["Grupo", "Artículo", "Otro servicio que lo tiene en su lista",
                                    f"¿Es de {m.SERVICIO}?", "Si no, ¿de qué servicio es?"],
         filas_afuera, [30, 70, 40, 16, 28], col_afuera)
    hoja(wb, "2. DUDAS A DECIDIR", ["N°", "Tema", "Cuál es la duda", "Decisión"], filas_dudas, [6, 30, 95, 30],
         ["amarillo"] * len(filas_dudas))
    hoja(wb, "3. SOLICITADOS PARA ALTA", ["Elemento sugerido", "Ítem a pedir / artículo del hospital",
                                          "Código del hospital", "Posible repetido con", "Nota", "¿Se pide?"],
         filas_alta, [40, 70, 12, 36, 50, 12], col_alta)
    hoja(wb, "4. YA ESTÁN EN TIMBÓ", ["Código e ítem del Catálogo WEB", f"Artículo de {m.SERVICIO}",
                                      "Especificación sugerida", "Para confirmar"],
         filas_ya, [55, 60, 55, 50], col_ya)
    wb.save(salida)
    print(f"{m.SERVICIO}: afuera {len(filas_afuera)} ({cruzados} en la lista de otro servicio) | dudas {len(filas_dudas)} | "
          f"a pedir {len(altas)} en {n_elementos} elementos | ya están {len(filas_ya)}")
    return altas, usar


if __name__ == "__main__":
    principal(sys.argv[1], sys.argv[2], sys.argv[3])
