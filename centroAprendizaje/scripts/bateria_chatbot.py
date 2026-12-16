"""Batería de preguntas reales para afinar el chatbot.

Le hace cada pregunta al chatbot de la base local (la de `instance/`, así
que antes hay que correr los importadores) y compara la respuesta con lo
esperado. No es un test automático: el resultado depende del contenido.

    python scripts/bateria_chatbot.py          # solo las que fallan
    python scripts/bateria_chatbot.py -v       # todas
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.seguridad import limitador  # noqa: E402
from app.services.buscador import normalizar  # noqa: E402

MH, EX, CO = "mihospital", "timbo-expedientes", "timbo-compras"

# (tema, pregunta, parte del título esperado). "OTRO:<tema>" = tiene que
# derivar a ese tema; "CHARLA" = saludo; None = no debería responder directo.
PREGUNTAS = [
    # miHospital
    (MH, "cómo busco un paciente", "buscar un paciente"),
    (MH, "no puedo entrar", "ingresar"),
    (MH, "cargar una cirugía", "nueva cirugia"),
    (MH, "ver la ocupación de camas", "ocupacion"),
    (MH, "turnos de consultorio", "turnos|agenda"),
    (MH, "qué es el CIE-10", "cie"),
    (MH, "altas del día", "altas"),
    (MH, "lista de espera quirófano", "lista de espera"),
    (MH, "cómo hago un pase en timbo", "OTRO:" + EX),
    (MH, "internar un paciente", "ocupacion|internacion"),
    (MH, "agenda de un médico", "profesionales"),
    (MH, "hola", "CHARLA"),
    # TIMBÓ (Expedientes)
    (EX, "cómo hago un pase", "pase"),
    (EX, "cómo abro un expediente", "abrir un expediente"),
    (EX, "cómo pido una carátula", "caratula"),
    (EX, "subir un archivo", "subir un archivo"),
    (EX, "cómo firmo un documento", "firmar"),
    (EX, "olvidé mi contraseña", "contrasena"),
    (EX, "cómo busco un expediente", "buscar un expediente"),
    (EX, "qué es un documento oficial", "documento oficial"),
    (EX, "corregir un documento que subí mal", "subsanar"),
    (EX, "me equivoqué de documento", "subsanar|equivocado"),
    (EX, "poner un expediente en guarda temporal", "guarda"),
    (EX, "cómo archivo un expediente", "archiv"),
    (EX, "necesito ver un expediente de otra oficina", "vista"),
    (EX, "cómo le doy vista al tribunal de cuentas", "vista"),
    (EX, "cómo pido una licencia", "licencia"),
    (EX, "firmador digital", "firmador"),
    (EX, "crear mi ID ciudadana", "id ciudadana"),
    (EX, "qué es timbo", "que es timbo"),
    (EX, "atención virtual", "atencion virtual"),
    (EX, "un ciudadano mandó un trámite por atención virtual", "revisar solicitudes"),
    (EX, "rechazar un documento del ciudadano", "solicitudes"),
    (EX, "generar expediente desde atención virtual", "finalizar, generar"),
    (EX, "enviar aviso al ciudadano", "trabajar el expediente"),
    (EX, "cómo hago una resolución", "resolucion"),
    (EX, "protocolizar", "protocoliz"),
    (EX, "mandar una comunicación oficial", "comunicacion"),
    (EX, "notificar a un ciudadano", "comunicable"),
    (EX, "hacer una nota", "nota"),
    (EX, "firma conjunta", "documento oficial"),
    (EX, "tomar un expediente", "tomar"),
    (EX, "vincular un documento oficial", "ya firmado"),
    (EX, "fusionar expedientes", "fusionar"),
    (EX, "rendir un subsidio", "subsidio"),
    (EX, "no me deja firmar", "firm"),
    (EX, "qué es el SIN", "sin"),
    (EX, "documento embebido", "embebido"),
    (EX, "subir un pdf como documento oficial", "importado"),
    (EX, "cargar una cirugía", "OTRO:" + MH),
    # Pasaron de miHospital a TIMBÓ (Expedientes) el 16/12/2026.
    (EX, "cómo pido el permiso de administrador local", "administrador"),
    (EX, "youtube está bloqueado", "youtube"),
    (EX, "gracias", "CHARLA"),
    # TIMBÓ Compras
    (CO, "cómo hago una compra", "compra"),
    (CO, "quiero comprar guantes", "guantes"),
    (CO, "cómo oferto", "presentar la oferta"),
    (CO, "cómo presento una oferta", "oferta"),
    (CO, "impugnar", "impugna"),
    (CO, "subsanar una oferta", "subsanar"),
    (CO, "hacer una consulta sobre el pliego", "consulta"),
    (CO, "cómo me inscribo como proveedor", "proveedor"),
    (CO, "qué es el RUPC", "rupc"),
    (CO, "compra directa", "compra directa"),
    (CO, "cómo hago el CD-01", "generar el formulario"),
    (CO, "formulario cd01", "cd-01"),
    (CO, "decisorio preventivo", "aprueba el pliego"),
    (CO, "correr vista al tribunal de cuentas", "tribunal"),
    (CO, "publicar en el portal", "publicar"),
    (CO, "qué procedimiento corresponde según el monto", "monto"),
    (CO, "montos 2026", "monto"),
    (CO, "urgencia", "urgencia"),
    (CO, "el proceso quedó desierto", "desierto"),
    (CO, "armar el pliego", "pliego"),
    (CO, "evaluar ofertas", "evaluar"),
    (CO, "preadjudicar", "preadjudicar"),
    (CO, "adjudicar", "adjudicar y cerrar"),
    (CO, "después de adjudicar", "despues de adjudicar"),
    (CO, "el artículo no está en el catálogo", "articulo"),
    (CO, "pedir el alta de un artículo", "articulo"),
    (CO, "cargar el acto en el SIN para el tribunal", "tribunal"),
    # Agregadas el 16/11/2026 (normativa nueva y Clase 01)
    (CO, "que pasa si fracasa un proceso de compra", "urgencia o porque"),
    (CO, "cuando interviene la subsecretaria de contrataciones", "urgencia o porque"),
    (CO, "que es el compre santafesino", "compre santafesino"),
    (CO, "puedo garantizar con pagare", "despues de adjudicar|pagare"),
    (CO, "quien asigna los roles", "hacer una compra"),
    (CO, "como doy de alta usuarios en el SIN", "tribunal"),
    (CO, "que es la jurisdiccion comitente", "comitente"),
    (CO, "donde bajo el catalogo completo", "articulo"),
    (CO, "como se publica en el boletin oficial", "publicar"),
    (CO, "quien firma el decisorio", "acto que aprueba"),
    (CO, "puedo pedir constancia de subsistencia", "compra directa"),
    (CO, "no puedo cargar artículos", "articulo"),
    (CO, "notificar a un proveedor", "proveedor"),
    (CO, "no me deja firmar", "firmar"),
    (CO, "cómo subo un archivo", "OTRO:" + EX),
    (CO, "qué es el supervisor", "supervisor"),
    (CO, "pago de una compra directa", "compra directa|armar el expediente"),
    (CO, "buscar un paciente", "OTRO:" + MH),
    (CO, "le pido el certificado de deudores alimentarios al proveedor", "deudores alimentarios"),
    (CO, "no aparece comenzar una carga en el sin", "comenzar una carga"),
    (CO, "quien aprueba una compra de 40 millones", "monto"),
    (CO, "que es una orden de compra abierta", "orden de compra abierta"),
    (CO, "que es un convenio marco", "convenio marco"),
    (CO, "que es la foja cero", "foja cero"),
    (CO, "certificado de recepcion definitiva", "adjudicar"),
    (CO, "que pasa si el proveedor santafesino cotiza un poco mas caro", "santafesino"),
    (CO, "locacion de un inmueble", "inmueble"),
    (CO, "compra a emprendedores de la economia social", "economía social"),
    (EX, "un firmante rechazo la resolucion", "rechazó la resolución"),
    (EX, "como se lee el numero de una resolucion", "número de una resolución"),
    (EX, "desde cuando corre el plazo de una comunicacion oficial", "plazo"),
    (EX, "puedo hacer un traslado en papel", "solo en timbó"),
    (EX, "como registro un convenio firmado", "convenio"),
    (EX, "que pongo en la providencia", "pase"),
    (EX, "como doy de alta un usuario en timbo", "permisos"),
    (EX, "como suelto un expediente para que lo tome un compañero", "tomar un expediente"),
    (CO, "chau", "CHARLA"),
    # Agregadas el 28/11/2026: la misma tarea dicha con otras palabras
    (EX, "¿Cómo hago para adjuntar un archivo?", "subir un archivo"),
    (EX, "¿Dónde cargo un PDF?", "subir un archivo"),
    (EX, "¿Cómo agrego documentación?", "subir un archivo"),
    (EX, "quiero sumar una factura al expediente", "subir un archivo"),
    (EX, "como le paso el expediente a compras", "pase"),
    (EX, "no encuentro un expediente", "buscar un expediente"),
    (EX, "donde veo los expedientes que tengo", "tomar un expediente"),
    (EX, "necesito que otro firme", "nota o documento oficial"),
    (CO, "donde subo el pliego", "gestor"),
    (CO, "como adjunto el informe tecnico", "evaluar las ofertas"),
    (CO, "necesito comprar algo urgente", "urgencia"),
    # Agregadas el 29/11/2026: lecciones pasadas a pasos con capturas
    (EX, "como protocolizo una resolucion", "protocolizar"),
    (EX, "como pego el link del SIN", "protocolizar"),
    (EX, "como armo la cadena de firmas", "cadena de firmas"),
    (EX, "como vinculo un documento oficial al expediente", "ya firmado"),
    (EX, "el ciudadano mando un documento ilegible", "revisar solicitudes"),
    (EX, "como le mando el certificado al ciudadano", "trabajar el expediente"),
    (EX, "derivar una atencion virtual a otra oficina", "derivar"),
    (EX, "donde consulto un expediente en papel", "buscar un expediente"),
    (EX, "como saco un expediente de guarda temporal", "guarda"),
    (EX, "responder una vista con un informe", "vistas"),
    (CO, "como me sumo a una licitacion", "sumarte a un proceso"),
    (CO, "como anulo mi oferta", "presentar la oferta"),
    (EX, "llego un pronto despacho por atencion virtual", "mesa de entradas"),
    (EX, "que hago con un sobre cerrado", "mesa de entradas"),
    (EX, "puedo corregir un documento firmado", "documento oficial"),
    (CO, "como consigo usuario para publicar en el portal", "usuario"),
    (CO, "la gestion sigue en tramite en el portal", "en trámite"),
    (CO, "que es el objeto del gasto", "objeto del gasto"),
    (CO, "el formulario cabys dice aprobado pero no tengo el codigo", "aprobado"),
]


def _titulo(datos):
    if datos.get("charla"):
        return "CHARLA"
    if datos.get("otro_tema"):
        return "OTRO:" + datos["otro_tema"]["tema"]
    if datos.get("encontrado"):
        m = re.search(r"<b>(.*?)</b>", datos.get("html", ""))
        return m.group(1) if m else datos.get("html", "")[:60]
    if datos.get("quiso_decir"):
        return "¿Te referís a...? " + " | ".join(datos["quiso_decir"])
    return "(sin respuesta)"


def main():
    detalle = "-v" in sys.argv
    app = create_app()
    # La batería corre en el servidor en cada deploy: que no cuente como uso real.
    app.config["REGISTRAR_ESTADISTICAS"] = False
    cliente = app.test_client()
    with app.app_context():
        from app.models import Tema
        nombres = {t.slug: t.nombre for t in Tema.query.all()}
    fallas = 0
    for tema, pregunta, esperado in PREGUNTAS:
        limitador.reiniciar()  # son muchas preguntas seguidas: que no frene el límite anti-spam
        datos = cliente.post(f"/temas/{tema}/chatbot", json={"mensaje": pregunta}).get_json()
        titulo = _titulo(datos)
        if esperado and esperado.startswith("OTRO:"):
            ok = titulo == "OTRO:" + nombres[esperado[5:]]
        elif esperado == "CHARLA":
            ok = titulo == "CHARLA"
        elif esperado is None:
            ok = not datos.get("encontrado")
        else:
            # "a|b": vale cualquiera de las dos.
            ok = datos.get("encontrado") and any(normalizar(e) in normalizar(titulo) for e in esperado.split("|"))
        fallas += not ok
        if detalle or not ok:
            print(f"{'OK ' if ok else 'MAL'} [{tema}] {pregunta!r} → {titulo}")
    print(f"\n{len(PREGUNTAS) - fallas}/{len(PREGUNTAS)} bien")


if __name__ == "__main__":
    main()
