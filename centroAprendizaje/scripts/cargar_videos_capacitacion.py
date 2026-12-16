"""Carga (o actualiza) en Recursos → Videos de capacitación los videos que
viven en el repo (app/static/video/capacitacion/), con su título, descripción
y «Lo importante de este video». Idempotente: busca por nombre de archivo.
Lo que se sube a mano desde /admin/videos no se toca.

Uso: python scripts/cargar_videos_capacitacion.py
"""
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import Tema, VideoCapacitacion  # noqa: E402

ORIGEN = "Reunión SCyGB + Sectorial de Informática del Ministerio de Salud, 01/12/2026."

# (archivo, título, descripción, lo importante) — en el orden en que se ven.
VIDEOS = [
    ("nomenclador-1-buscar-en-el-catalogo-web.mp4",
     "Alta de bienes 1/5: buscar en el Catálogo WEB",
     "Antes de pedir el alta de un artículo, buscarlo en el Catálogo WEB. " + ORIGEN,
     [
         "El Catálogo WEB está en el portal de compras de la Provincia y muestra lo mismo que el nomenclador de SIPAF.",
         "Se busca por nombre del bien, por objeto del gasto, por rubro (especie) o por subrubro (familia).",
         "Orden: rubro → subrubro → elemento (el bien, ej. «ibuprofeno») → ítem específico (la característica, ej. «400 mg»).",
         "El código que se da de alta es el del ítem específico: si el elemento ya existe, se pide solo el ítem específico nuevo.",
         "Los ítems «para ayuda social» son de Desarrollo Social: el hospital nunca los pide.",
     ]),
    ("nomenclador-2-farmacia-o-formulario.mp4",
     "Alta de bienes 2/5: ¿por Farmacia o por formulario?",
     "Qué artículos siguen el circuito de Farmacia y cuáles se piden con el formulario CAByS. " + ORIGEN,
     [
         "Medicamentos y productos de Farmacia: el Servicio de Farmacia del hospital los pide a la Dirección de Farmacia, como hasta ahora.",
         "La Dirección de Farmacia los crea en SUFYD y la Sectorial los manda a la SCyGB para el alta en SIPAF.",
         "Todo lo demás (una computadora, una mesa, un televisor, un servicio): buscarlo primero y, si no está, pedirlo con el formulario CAByS de TIMBÓ.",
     ]),
    ("nomenclador-3-formulario-cabys-paso-a-paso.mp4",
     "Alta de bienes 3/5: el formulario CAByS paso a paso",
     "Cómo se completa en TIMBÓ el documento «Timbó Compras: Alta de bienes y servicios CAByS». " + ORIGEN,
     [
         "TIMBÓ → Documentos oficiales → Gestión → nuevo documento. Productor: «Yo mismo». Tipo: «Timbó Compras: Alta de bienes y servicios CAByS».",
         "En el mensaje, algo que identifique el trámite (ej. «Adquisición de computadoras para el hospital…»). Guardar → ⋮ → Documento oficial.",
         "El correo es lo más importante: ahí llega el código de alta. Si está mal escrito, no llega nunca.",
         "Bienes y servicios → Nueva línea: rubro, subrubro, elemento e ítem específico (solo las características, SIN la unidad de medida).",
         "Objeto del gasto en 4 campos: inciso (2 consumo, 3 servicios, 4 bienes de uso), partida principal, parcial y subparcial.",
         "Unidad de medida: cómo se comercializa (unidad, botella…). Marca y adjuntos (ficha técnica, imagen) son opcionales.",
         "«Lugares de entrega» solo si el lugar no está cargado. Firma conjunta con un superior → Acciones → «Enviar a firma» («para su firma y control»).",
     ]),
    ("nomenclador-4-que-pasa-despues.mp4",
     "Alta de bienes 4/5: qué pasa después de enviarlo",
     "Del formulario firmado al mail con el código de alta. " + ORIGEN,
     [
         "Cuando firma la última persona, el formulario le llega a la SCyGB por Comunicaciones oficiales.",
         "La SCyGB lo revisa, da de alta el bien en SIPAF y responde por mail al correo del formulario con el código (o avisa qué falta).",
         "«Aprobado» en la bandeja de TIMBÓ solo quiere decir que el documento se firmó: el alta es el mail con el código.",
         "Si el formulario está completo, tarda de uno a tres días. Los incompletos son los que quedan parados.",
     ]),
    ("nomenclador-5-consejos-antes-de-pedir.mp4",
     "Alta de bienes 5/5: consejos antes de pedir",
     "Lo que conviene revisar para no pedir de más ni pedir mal. " + ORIGEN,
     [
         "Buscar con sinónimos («mueble» / «mobiliario»): no duplicar bienes que ya existen.",
         "Si hay un genérico, usarlo y agregar el detalle en las especificaciones.",
         "El ítem específico va en MAYÚSCULAS, sin tildes ni ñ (SIPAF no los distingue).",
         "No esperar a la urgencia: si ya se sabe que se va a licitar (ej. en febrero), revisar antes que los artículos estén cargados.",
     ]),
]


def main():
    app = create_app()
    with app.app_context():
        tema = Tema.query.filter_by(slug="timbo-compras").first()
        carpeta = os.path.join(app.static_folder, "video", "capacitacion")
        base = datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)
        cargados = 0
        for orden, (archivo, titulo, descripcion, importante) in enumerate(VIDEOS):
            if not os.path.isfile(os.path.join(carpeta, archivo)):
                print(f"Falta el archivo: {archivo}")
                continue
            v = VideoCapacitacion.query.filter_by(nombre_archivo=archivo).first() or VideoCapacitacion(nombre_archivo=archivo)
            v.titulo, v.descripcion, v.resumen = titulo, descripcion, "\n".join(importante)
            v.tema_id = tema.id if tema else None
            # La página los muestra del más nuevo al más viejo: el 1/5 tiene que quedar primero.
            v.subido_en = base.replace(minute=len(VIDEOS) - orden)
            db.session.add(v)
            cargados += 1
        db.session.commit()
        print(f"Videos de capacitación: {cargados} cargados o actualizados.")


if __name__ == "__main__":
    main()
