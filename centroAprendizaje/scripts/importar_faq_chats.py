"""Carga las situaciones de "Tengo un problema" extraídas de chats reales
de soporte (grupos de WhatsApp de Sectorial/Contrataciones), repartidas
entre los temas mihospital, timbo-expedientes y timbo-compras. Las de
timbo-compras se agregan también acá aunque varias ya existan (con otra
redacción) en timbo-expedientes: son públicos distintos (gestión interna
vs. proveedor) y no se borra nada del tema existente.

Los chats originales tenían números de teléfono y nombres de personas
reales — ninguno de esos datos entra acá, solo la duda y la solución ya
redactadas en lenguaje neutro.

Es idempotente a nivel de cada situación: si ya existe una con el mismo
(tema, slug), se reemplaza; el resto del contenido del tema no se toca.

Uso: python scripts/importar_faq_chats.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.extensions import db
from app.models import Categoria, Situacion, Tema, Tutorial

SITUACIONES_MIHOSPITAL = [
    {
        "slug": "consultar-promotor-innovacion",
        "situacion": "¿Quién es el Promotor de Innovación de mi hospital?",
        "descripcion": "Necesitás saber quién es el referente de innovación pública de tu efector.",
        "solucion": "Hay un listado oficial por efector acá: https://www.santafe.gob.ar/ms/innovacion-publica/promotores-innovacion/",
        "categoria_libre": "Accesos y permisos",
        "verificado": True,
    },
]

SITUACIONES_TIMBO_EXPEDIENTES = [
    {
        "slug": "pedir-permisos-admin-local",
        "situacion": "¿Cómo pido los permisos de Administrador Local de TIMBÓ?",
        "descripcion": "Necesitás permisos de Administrador Local y no sabés cómo tramitarlos.",
        "causa": "Los permisos de Administrador Local no se piden directamente: hay un circuito de capacitación previo obligatorio.",
        "solucion": 'Primero hay que terminar y aprobar el curso "TIMBÓ paso a paso". Recién después te habilitan (matriculan) en el curso de "Administrador Local". Al aprobarlo, se pide el permiso por iTop indicando Apellido y nombres, CUIL y los permisos solicitados. Cuando te lo otorgan, te llega un mail.',
        "notas_adicionales": "Los tiempos de matriculación dependen de la oficina de Capacitación, no del área de soporte técnico — si tarda unos días, no es un error, es la demora habitual del circuito administrativo.",
        "categoria_libre": "Accesos y permisos",
        "verificado": True,
    },
    {
        "slug": "vencio-periodo-inscripcion-adm-local",
        "situacion": 'Terminé el curso "Paso a paso" pero no me deja matricularme en el curso de Administrador Local',
        "descripcion": 'El curso "Paso a paso" figura aprobado, pero la inscripción al curso de Administrador Local no está disponible.',
        "causa": "El período de inscripción al curso de Administrador Local se abre por tandas en el aula virtual — puede estar cerrado en ese momento.",
        "solucion": "No hay nada para hacer del lado del usuario: hay que esperar a que se habilite una nueva matriculación. Vas a recibir un mail avisándote cuando te matriculen.",
        "categoria_libre": "Accesos y permisos",
        "verificado": True,
    },
    {
        "slug": "youtube-bloqueado-capacitaciones",
        "situacion": "Los videos de capacitación están en YouTube, pero en mi hospital el acceso a YouTube está bloqueado",
        "descripcion": "La red del hospital bloquea YouTube por política de seguridad, y ahí están alojados los videos de las capacitaciones de TIMBÓ.",
        "causa": "Las capacitaciones se publican en una lista de reproducción de YouTube, algo independiente de las políticas de bloqueo de cada red hospitalaria.",
        "solucion": (
            "Hay dos alternativas, según lo que te convenga:\n\n"
            "Opción rápida: pedile a tu área de sistemas que te habilite temporalmente el \"perfil 3\" en el proxy (SCAI) — da acceso mientras dura la capacitación.\n\n"
            "Opción más prolija: bajar los videos de la lista de reproducción oficial y subirlos a un recurso compartido de la red del hospital, para que cualquiera los vea sin necesitar acceso directo a YouTube."
        ),
        "notas_adicionales": "El perfil 3 hay que pedirlo por cada usuario y es temporal; descargar y compartir en red local es más trabajo una sola vez, pero después queda disponible para todos sin gestionar accesos individuales.",
        "categoria_libre": "Capacitación y videos",
        "verificado": True,
    },
    {
        "slug": "numeracion-fecha-documento-oficial",
        "situacion": "Firmé un documento oficial (decisorio) y no tiene número ni fecha — ¿hay que agregarlo?",
        "descripcion": "Después de firmar un decisorio, el documento no muestra numeración ni fecha.",
        "causa": "Se puede pensar que falta completar esos datos a mano, pero no es así.",
        "solucion": "No hace falta agregar nada aparte: la numeración y la fecha se completan automáticamente junto con el resto del documento cuando éste queda armado.",
        "categoria_libre": "Documentos oficiales y decisorios",
        "verificado": True,
        "tutorial": ("documentos-oficiales", "crear-documento-oficial"),
    },
    {
        "slug": "decisorio-preventivo-vs-definitivo",
        "situacion": "¿Qué decisorio corresponde: preventivo o definitivo, y qué hay que vincular en Timbó Compras?",
        "descripcion": "No queda claro cuándo usar el decisorio preventivo y cuándo el definitivo, ni qué hay que vincular en Timbó Compras.",
        "causa": "En el hospital se arma un decisorio «preventivo» (el que va antes al Tribunal de Cuentas, con la afectación) y después el definitivo.",
        "solucion": (
            "Al expediente y a Timbó Compras se sube el decisorio definitivo. "
            "En Timbó Compras hay que vincular el Documento Oficial que aprueba el pliego: eso es lo que permite pasar a la siguiente etapa."
        ),
        "notas_adicionales": "Confirmado por el equipo de implementación de TIMBÓ en el grupo de soporte del hospital (10/11/2026).",
        "categoria_libre": "Documentos oficiales y decisorios",
        "verificado": True,
        "tutorial": ("expedientes", "vincular-documento-oficial"),
    },
    {
        "slug": "archivar-o-desestimar-documento-oficial",
        "situacion": "¿Cómo se archiva o desestima un documento oficial?",
        "descripcion": "Se busca la forma de archivar o desestimar un documento oficial ya cargado.",
        "solucion": "Una vez que el documento oficial queda firmado por todos los firmantes, se considera creado y cerrado tal cual quedó — no corresponde usar la opción de archivar o desestimar después de ese punto.",
        "categoria_libre": "Documentos oficiales y decisorios",
        "verificado": True,
    },
    {
        "slug": "link-publicacion-portal-compras",
        "situacion": "¿Dónde consigo el link para publicar la gestión en el portal de compras?",
        "descripcion": "No se sabe qué link hay que buscar para publicar una gestión de contratación en el portal.",
        "solucion": (
            "No hay que copiar ningún link a mano. La publicación en el portal la cargan ustedes, siguiendo la Circular N° 04/2026 "
            "de la Subsecretaría de Contrataciones y Gestión de Bienes: en el portal web, pestaña \"Expedientes\", se carga el número "
            "de expediente de Timbó y se marca \"Marcar para que se genere enlace con TIMBO\" y \"expediente principal\"; así se genera el botón OFERTAR."
        ),
        "notas_adicionales": "Circular N° 04/2026 (procedimiento para publicar gestiones de contrataciones): https://compras.santafe.gob.ar/wp-content/uploads/sites/87/2026/05/CIRCULAR-004-26.pdf. Que la carga en el portal la hace el organismo lo confirmó el equipo de implementación de TIMBÓ en el grupo de soporte (12/11/2026).",
        "categoria_libre": "Publicación en el portal de compras",
        "verificado": True,
    },
    {
        "slug": "no-aparece-pestana-comenzar-carga-sin",
        "situacion": 'Quiero cargar un acto en el SIN para el Tribunal de Cuentas, pero no aparece la pestaña "comenzar una carga"',
        "descripcion": "Al entrar al sistema SIN para iniciar la carga que corre vista al Tribunal de Cuentas, no se encuentra la opción esperada.",
        "causa": "Las series que podés cargar dependen de los permisos de tu usuario (año de gestión y ministerio). Si no tenés permiso de carga, no ves la opción.",
        "solucion": 'Entrá a app.santafe.gob.ar/normativa → "Ingresar" → "Cargar": ahí está "Comenzar una carga", donde elegís la serie. Si no te aparece o no ves la serie de tu ministerio, escribí a los administradores de la Biblioteca Digital de Normativa: bibliotecanormativa@santafe.gob.ar.',
        "notas_adicionales": 'Video oficial "¿Cómo cargar una norma en la Biblioteca Digital de Normativa?" de la Secretaría de Gestión Pública: https://youtu.be/SDAEZ_4rjZo. El enlace que queda en la biblioteca es el que después se usa para cargar la resolución en TIMBÓ.',
        "categoria_libre": "Sistema SIN y Tribunal de Cuentas",
        "verificado": True,
    },
    {
        "slug": "no-abre-link-sin",
        "situacion": "No nos abre el link del sistema SIN",
        "descripcion": "Al hacer clic en el link de acceso al SIN, la página no carga.",
        "causa": "El acceso al SIN es exclusivo de los usuarios habilitados específicamente, y además requiere entrar desde una computadora conectada a la red institucional — no funciona desde cualquier dispositivo o red.",
        "solucion": "Confirmá que tu usuario esté habilitado para el SIN y que estés conectado desde una computadora de la red del hospital (no desde una red externa o un celular).",
        "notas_adicionales": "Confirmado por el equipo de implementación de TIMBÓ en el grupo de soporte del hospital (11/11/2026).",
        "categoria_libre": "Sistema SIN y Tribunal de Cuentas",
        "verificado": True,
        "tutorial": ("actos-administrativos", "protocolizar-y-publicar"),
    },
    {
        "slug": "alta-usuarios-sin",
        "situacion": "¿Cómo damos de alta a más usuarios para cargar en el SIN, en vez de depender siempre de los mismos?",
        "descripcion": "Pocas personas están habilitadas para cargar en el SIN y hace falta sumar más usuarios.",
        "solucion": (
            "Hay que completar una planilla con los datos de los usuarios responsables de la carga de actos administrativos "
            "(indicando si alguno no tiene correo oficial, para que se lo creen) y enviarla por correo al equipo de implementación "
            "de TIMBÓ de la Subsecretaría de Contrataciones y Gestión de Bienes. Con esa información generan un ticket en iTop "
            "a la Secretaría de Tecnologías para la Gestión (STG), que crea los usuarios en el SIN."
        ),
        "notas_adicionales": "El trámite suele demorar unos días. Mientras tanto, carguen con los usuarios ya habilitados para no perder el plazo de la vista al Tribunal de Cuentas. Confirmado por el equipo de implementación de TIMBÓ en el grupo de soporte (11/11/2026).",
        "categoria_libre": "Sistema SIN y Tribunal de Cuentas",
        "verificado": True,
        "tutorial": ("actos-administrativos", "protocolizar-y-publicar"),
    },
    {
        "slug": "timbo-compras-caido-por-sipaf",
        "situacion": "No puedo cargar artículos en Timbó Compras",
        "descripcion": "El módulo de Compras no deja cargar artículos nuevos.",
        "causa": "Puede deberse a una caída del sistema SIPAF, un sistema provincial del que depende indirectamente el módulo de Compras — no es necesariamente un problema de tu usuario ni de tu configuración.",
        "solucion": "Antes de pedir soporte, confirmá con tu referente si hay un aviso de caída de SIPAF. En ese caso no hay nada para resolver del lado del usuario: hay que esperar a que se restablezca el servicio.",
        "categoria_libre": "Disponibilidad del sistema",
        "verificado": False,
    },
    {
        "slug": "pase-anular-expediente-compra-directa",
        "situacion": "¿A qué oficina se hace el pase para anular un expediente de compra directa?",
        "descripcion": "Se armó un expediente de compra directa que hay que anular, y no se sabe a qué oficina hacerle el pase.",
        "solucion": (
            "Según indicó la Secretaría de Gestión Pública (Unidad de Gestión TIMBÓ), el pase se hace a la oficina "
            '"Mesa de Movimientos". No es ninguna de las Mesas de Entradas regionales (Nodo Rafaela/Santa Fe/Rosario) '
            "ni la Mesa de Entradas propia del hospital: en el organigrama de TIMBÓ, \"Mesa de Movimientos\" cuelga del "
            "Ministerio de Salud, bajo Subsecretaría Legal y Técnica → Dirección Provincial Legal y Técnico → "
            "Dirección General Despacho."
        ),
        "notas_adicionales": "Confirmado por el equipo de implementación de TIMBÓ en el grupo de soporte del hospital (27/11/2026).",
        "categoria_libre": "Pases y circuitos",
        "verificado": True,
        "tutorial": ("expedientes", "enviar-pase"),
    },
    {
        "slug": "diferencia-correr-vista-y-enviar-expediente",
        "situacion": '¿Cuál es la diferencia entre "correr vista" y "enviar el expediente"?',
        "descripcion": "Al terminar de cargar un expediente no queda claro si corresponde correr vista, enviarlo, o las dos cosas.",
        "solucion": (
            "Son dos acciones distintas. Correr vista (Gestión de visualización) le da a otra oficina o usuario permiso "
            "para VER el expediente sin que cambie de manos — por ejemplo, para que el Tribunal de Cuentas tome "
            "conocimiento de un decisorio, mientras el expediente sigue su trámite normal. Enviar el expediente (pase) "
            "en cambio lo PASA a otra oficina para que siga el circuito — por ejemplo a Farmacia para que agregue "
            "documentación, entre oficinas del mismo hospital para seguir el pago, o al ministerio para una autorización."
        ),
        "categoria_libre": "Pases y circuitos",
        "verificado": True,
        "tutorial": ("expedientes", "vistas-de-expediente"),
    },
    {
        "slug": "marca-de-agua-al-previsualizar",
        "situacion": "Al previsualizar un documento de otro expediente aparece mi nombre encima — ¿por qué?",
        "descripcion": "Se previsualiza un documento ajeno solo para consultarlo, y la hoja sale con el nombre de quien lo mira.",
        "causa": "Es el comportamiento normal del sistema: cada vez que se previsualiza un documento, TIMBÓ le superpone una marca de agua con los datos de quien lo está mirando en ese momento.",
        "solucion": "No es un error ni significa que el documento se modificó: es una marca de agua de trazabilidad que se agrega solo a la vista previa, nunca al documento original.",
        "notas_adicionales": "Confirmado por el equipo de implementación de TIMBÓ en el grupo de soporte del hospital (26/11/2026).",
        "categoria_libre": "Documentos y consultas",
        "verificado": True,
        "tutorial": ("expedientes", "buscar-expediente"),
    },
]

SITUACIONES_TIMBO_COMPRAS = [
    {
        "slug": "decisorio-preventivo-vs-definitivo",
        "situacion": "¿Qué decisorio corresponde: preventivo o definitivo, y qué hay que vincular en Timbó Compras?",
        "descripcion": "No queda claro cuándo usar el decisorio preventivo y cuándo el definitivo, ni qué hay que vincular en Timbó Compras.",
        "causa": "En el hospital se arma un decisorio «preventivo» (el que va antes al Tribunal de Cuentas, con la afectación) y después el definitivo.",
        "solucion": (
            "Al expediente y a Timbó Compras se sube el decisorio definitivo. "
            "En Timbó Compras se vincula el Documento Oficial que aprueba el pliego: eso permite pasar a la etapa siguiente."
        ),
        "notas_adicionales": "Confirmado por el equipo de implementación de TIMBÓ en el grupo de soporte del hospital (10/11/2026).",
        "categoria_libre": "Decisorios y Tribunal de Cuentas",
        "verificado": True,
        "tutorial": ("gestion-interna", "circuito-decisorio"),
    },
    {
        "slug": "quien-corre-vista-tcp",
        "situacion": "¿La vista al Tribunal de Cuentas la corremos desde Compras o la hace Mesa de Entradas?",
        "descripcion": "No está claro qué área tiene que correr la vista del expediente.",
        "solucion": "La visualización del expediente la administran las áreas con funciones de Despacho o responsables de los actos administrativos registrables (Circular UG TIMBÓ 9/2026, art. 4). La carga del acto en el SIN está encomendada a las Direcciones Generales de Despacho (Circular UG TIMBÓ 11/2026, art. 2). Dentro del hospital lo decide el propio hospital: puede correrla Compras o Mesa de Entradas.",
        "notas_adicionales": "La vista al Tribunal de Cuentas del decisorio se hace por TIMBÓ, por correo electrónico y además se carga el acto en el SIN. Esto y lo de Compras o Mesa de Entradas: Confirmado por el equipo de implementación de TIMBÓ en el grupo de soporte del hospital (11/11/2026).",
        "categoria_libre": "Decisorios y Tribunal de Cuentas",
        "verificado": True,
        "tutorial": ("gestion-interna", "vista-tribunal-de-cuentas"),
    },
    {
        "slug": "no-aparece-pestana-comenzar-carga-sin",
        "situacion": 'Quiero cargar un acto en el SIN para el Tribunal de Cuentas, pero no aparece la pestaña "comenzar una carga"',
        "descripcion": "Al entrar al sistema SIN para iniciar la carga que corre vista al Tribunal de Cuentas, no se encuentra la opción esperada.",
        "causa": "Las series que podés cargar dependen de los permisos de tu usuario (año de gestión y ministerio). Si no tenés permiso de carga, no ves la opción.",
        "solucion": 'Entrá a app.santafe.gob.ar/normativa → "Ingresar" → "Cargar": ahí está "Comenzar una carga", donde elegís la serie. Si no te aparece o no ves la serie de tu ministerio, escribí a los administradores de la Biblioteca Digital de Normativa: bibliotecanormativa@santafe.gob.ar.',
        "notas_adicionales": 'Video oficial "¿Cómo cargar una norma en la Biblioteca Digital de Normativa?" de la Secretaría de Gestión Pública: https://youtu.be/SDAEZ_4rjZo. El enlace que queda en la biblioteca es el que después se usa para cargar la resolución en TIMBÓ.',
        "categoria_libre": "Sistema SIN",
        "verificado": True,
        "tutorial": ("gestion-interna", "vista-tribunal-de-cuentas"),
    },
    {
        "slug": "no-abre-link-sin",
        "situacion": "No nos abre el link del sistema SIN",
        "descripcion": "Al hacer clic en el link de acceso al SIN, la página no carga.",
        "causa": "El SIN solo funciona para usuarios habilitados y desde una computadora conectada a la red institucional.",
        "solucion": "Confirmá que tu usuario esté habilitado y que estés en una computadora de la red del hospital (no desde el celular ni desde otra red).",
        "notas_adicionales": "Confirmado por el equipo de implementación de TIMBÓ en el grupo de soporte del hospital (11/11/2026).",
        "categoria_libre": "Sistema SIN",
        "verificado": True,
        "tutorial": ("gestion-interna", "vista-tribunal-de-cuentas"),
    },
    {
        "slug": "alta-usuarios-sin",
        "situacion": "¿Cómo damos de alta a más usuarios para cargar en el SIN?",
        "descripcion": "Pocas personas están habilitadas para cargar en el SIN y hace falta sumar más usuarios.",
        "solucion": (
            "Completá la planilla de datos con las personas que van a cargar actos administrativos (indicá si alguien no tiene correo oficial) "
            "y enviala por correo al equipo de implementación de TIMBÓ de la Subsecretaría de Contrataciones y Gestión de Bienes. Ellos piden el alta por iTop a la STG."
        ),
        "notas_adicionales": "Suele tardar unos días. Mientras tanto, carguen con los usuarios ya habilitados para no perder el plazo de la vista al Tribunal de Cuentas. Confirmado por el equipo de implementación de TIMBÓ en el grupo de soporte del hospital (11/11/2026).",
        "categoria_libre": "Sistema SIN",
        "verificado": True,
        "tutorial": ("gestion-interna", "vista-tribunal-de-cuentas"),
    },
    {
        "slug": "link-publicacion-portal-compras",
        "situacion": "¿Dónde consigo el link para publicar la gestión en el portal de compras?",
        "descripcion": "Ya cargaste la nómina de oferentes y la fecha de publicación, y no sabés qué link poner en el portal.",
        "solucion": (
            "No hay que copiar ningún link a mano. En el portal web, pestaña \"Expedientes\", cargá el número de expediente de Timbó "
            "y marcá \"Marcar para que se genere enlace con TIMBO\" y \"expediente principal\": así se genera el botón OFERTAR. "
            "En \"Lugar de presentación de las ofertas\" va la leyenda con https://gestionvirtual.santafe.gob.ar."
        ),
        "notas_adicionales": (
            "Además se pide el aviso oficial por mail a avisosoficiales@santafe.gob.ar con 3 días de anticipación. "
            "Circular N° 04/2026: https://compras.santafe.gob.ar/wp-content/uploads/sites/87/2026/05/CIRCULAR-004-26.pdf"
        ),
        "categoria_libre": "Publicación en el portal",
        "verificado": True,
        "tutorial": ("gestion-interna", "publicar-en-portal"),
    },
    {
        "slug": "timbo-compras-caido-por-sipaf",
        "situacion": "No puedo cargar artículos en Timbó Compras",
        "descripcion": "El módulo de Compras no deja cargar artículos nuevos.",
        "causa": "Suele ser una caída de SIPAF, el sistema provincial del que depende el nomenclador de artículos. No es un problema de tu usuario.",
        "solucion": "Preguntá a tu referente si hay aviso de caída de SIPAF. Si la hay, solo queda esperar a que vuelva el servicio.",
        "categoria_libre": "Artículos y disponibilidad",
        "verificado": False,
    },
    {
        "slug": "articulo-no-esta-en-nomenclador",
        "situacion": "El artículo que necesito no aparece en el nomenclador",
        "descripcion": "Buscás un artículo para el pedido y no lo encontrás.",
        "solucion": (
            "Primero buscalo en el catálogo web con palabras clave y sinónimos. Si no está: los medicamentos y productos médicos "
            "se cargan en la planilla modelo (Nomenclador de artículos) y se coordina con Informática para que la gestione; "
            "el resto, con el Documento Oficial "
            "\"Timbó Compras: Alta de bienes y servicios CAByS\" (Res. SCyGB 292/2026)."
        ),
        "notas_adicionales": 'Guía oficial: "¿No encontrás un artículo en TIMBÓ? Resolvelo en 4 pasos" (Ministerio de Salud), en la lección "Pedir el alta de un artículo".',
        "categoria_libre": "Artículos y disponibilidad",
        "verificado": True,
        "tutorial": ("gestion-interna", "pedir-alta-articulo"),
    },
    {
        "slug": "documentos-salen-en-html",
        "situacion": "Los documentos de Timbó Compras salen en HTML y hay que pasarlos a PDF",
        "descripcion": "Para subirlos a otro lado hay que convertirlos, con varios pasos extra.",
        "solucion": "Por ahora no hay otra opción: hay que convertirlos. Se pidió a Sistemas que el módulo los genere directamente en PDF.",
        "notas_adicionales": "Pedido abierto, sin respuesta todavía.",
        "categoria_libre": "Artículos y disponibilidad",
        "verificado": False,
    },
    {
        "slug": "pase-anular-expediente-compra-directa",
        "situacion": "¿A qué oficina se hace el pase para anular un expediente de compra directa?",
        "descripcion": "Se armó un expediente de compra directa que hay que anular, y no se sabe a qué oficina hacerle el pase.",
        "solucion": (
            "Según indicó la Secretaría de Gestión Pública (Unidad de Gestión TIMBÓ), el pase se hace a la oficina "
            '"Mesa de Movimientos". No es ninguna de las Mesas de Entradas regionales (Nodo Rafaela/Santa Fe/Rosario) '
            "ni la Mesa de Entradas propia del hospital: en el organigrama de TIMBÓ, \"Mesa de Movimientos\" cuelga del "
            "Ministerio de Salud, bajo Subsecretaría Legal y Técnica → Dirección Provincial Legal y Técnico → "
            "Dirección General Despacho."
        ),
        "notas_adicionales": "Confirmado por el equipo de implementación de TIMBÓ en el grupo de soporte del hospital (27/11/2026).",
        "categoria_libre": "Pases y circuitos",
        "verificado": True,
        "tutorial": ("compras-directas", "armar-expediente-y-pase"),
    },
    {
        "slug": "codigo-jurisdiccion-contratante-aprobar-pliego",
        "situacion": "Dos procesos de la misma oficina muestran una jurisdicción contratante con nombre distinto — ¿cambió algo?",
        "descripcion": "Al revisar un proceso vuelve a aparecer el nombre de la oficina de otra forma, aunque el número de oficina es el mismo de siempre.",
        "causa": 'Tras una actualización de TIMBÓ se necesitó agregar un código adicional en las oficinas que son "jurisdicción contratante", para que el Supervisor pudiera seguir aprobando el pliego. Un proceso iniciado antes de ese cambio puede figurar con el nombre viejo.',
        "solucion": "No es un error: la oficina es la misma, solo cambió cómo queda identificada después de agregarle ese código. Si un proceso se traba al aprobar todos los formularios del pliego por este motivo, hay que avisar al equipo de implementación de TIMBÓ.",
        "notas_adicionales": "Confirmado por el equipo de implementación de TIMBÓ en el grupo de soporte del hospital (16/11/2026).",
        "categoria_libre": "Pliego y aprobación",
        "verificado": True,
        "tutorial": ("gestion-interna", "supervisor-aprobar-y-publicar"),
    },
    {
        "slug": "rol-necesario-alta-articulo",
        "situacion": "¿Qué rol de Timbó Compras hace falta para pedir el alta de un artículo en el nomenclador?",
        "descripcion": "No está claro si hace falta ser Gestor, Supervisor o Evaluador para solicitar que se agregue un artículo nuevo.",
        "solucion": (
            'Ningún rol de Timbó Compras en particular: el alta se pide con un Documento Oficial ("Timbó Compras: '
            'Alta de bienes y servicios CAByS"), no por un rol del módulo de compras. Lo que sí hace falta es tener '
            "usuario y acceso habilitado en TIMBÓ en general, porque gestionar un Documento Oficial es otro módulo de la plataforma."
        ),
        "notas_adicionales": 'Coincide con la guía oficial "¿No encontrás un artículo en TIMBÓ? Resolvelo en 4 pasos": el paso 4 indica ingresar a TIMBÓ → Documentos Oficiales → Gestión, sin mencionar ningún rol de compras.',
        "categoria_libre": "Artículos y disponibilidad",
        "verificado": True,
        "tutorial": ("gestion-interna", "pedir-alta-articulo"),
    },
    {
        "slug": "publicar-licitacion-portal-a-mano",
        "situacion": "TIMBÓ ya publicó la licitación: ¿igual la tenemos que cargar en el portal?",
        "descripcion": "El instructivo dice que se publica sola, pero la Circular 04/2026 dice que la carga el organismo.",
        "solucion": "Sí: la cargan ustedes en el portal, como venían haciendo, siguiendo la Circular SCyGB 04/2026.",
        "notas_adicionales": "El instructivo escrito es una desgrabación de las capacitaciones y algunas cosas se fueron actualizando: conviene seguirlo con el video al lado, que es más específico. Confirmado por el equipo de implementación de TIMBÓ en el grupo de soporte del hospital (12/11/2026).",
        "categoria_libre": "Publicación en el portal",
        "verificado": True,
        "tutorial": ("gestion-interna", "publicar-en-portal"),
    },
    {
        "slug": "donde-agrego-constancias-tcp-prensa",
        "situacion": "¿Dónde agrego la notificación al Tribunal de Cuentas, las notas de prensa y las constancias de publicación?",
        "descripcion": "En el proceso de contratación ni en el documento oficial deja agregar nada.",
        "solucion": (
            "En el expediente electrónico de la gestión (el que pidieron para la compra, donde están los pedidos y al que se va "
            "incorporando solo todo lo que genera el proceso de contratación). Su número figura en el proceso de contratación: "
            "copialo y buscalo en ☰ → Expedientes → Gestión."
        ),
        "notas_adicionales": "Confirmado por el equipo de implementación de TIMBÓ en el grupo de soporte del hospital (27/11/2026).",
        "categoria_libre": "Expediente de la compra",
        "verificado": True,
        "tutorial": ("gestion-interna", "hacer-una-compra"),
    },
    {
        "slug": "acta-de-apertura-escaneada",
        "situacion": "El acta de apertura (o cualquier documento que armamos), ¿la podemos escanear?",
        "descripcion": "Dudas sobre si se puede subir un acta firmada en papel y escaneada.",
        "solucion": "No: todo documento que generen durante la compra tiene que ser nativo digital (por ejemplo, un Word pasado a PDF). Está prohibido subir documentos escaneados.",
        "notas_adicionales": "Confirmado por el equipo de implementación de TIMBÓ en el grupo de soporte del hospital (27/11/2026).",
        "categoria_libre": "Expediente de la compra",
        "verificado": True,
        "tutorial": ("gestion-interna", "evaluador-evaluar-ofertas"),
    },
    {
        "slug": "apertura-no-aparece-nada",
        "situacion": "Es la hora de la apertura y no nos aparece nada",
        "descripcion": "Llegó la hora de apertura y no ven las ofertas.",
        "solucion": "Las ofertas les aparecen a los evaluadores designados para ese proceso, en su bandeja «Asignados».",
        "notas_adicionales": "Confirmado por el equipo de implementación de TIMBÓ en el grupo de soporte del hospital (27/11/2026).",
        "categoria_libre": "Evaluación",
        "verificado": True,
        "tutorial": ("gestion-interna", "evaluador-evaluar-ofertas"),
    },
    {
        "slug": "oferta-presentada-despues-de-la-apertura",
        "situacion": "¿Qué pasa si una oferta figura presentada después de la hora de apertura?",
        "descripcion": "Consulta del hospital: si habría que desestimarla.",
        "solucion": "Sin respuesta confirmada todavía.",
        "categoria_libre": "Evaluación",
        "verificado": False,
    },
    {
        "slug": "pagare-fisico-en-la-evaluacion",
        "situacion": "¿Dónde dejo constancia, al evaluar, de que se presentó un pagaré físico con el sellado?",
        "descripcion": "Consulta del hospital durante la evaluación de una oferta.",
        "solucion": "Sin respuesta confirmada todavía.",
        "categoria_libre": "Evaluación",
        "verificado": False,
    },
    {
        "slug": "formularios-del-pliego-no-se-guardan",
        "situacion": "Completamos los formularios del pliego y no se guardan (requisitos económicos y financieros)",
        "descripcion": "Pasó tres veces seguidas al armar otra licitación.",
        "solucion": "Sin causa confirmada. Como prueba: recargar con Ctrl + F5, cerrar y volver a iniciar sesión, o entrar en una ventana de incógnito; si sigue, mandar una captura de la pantalla entera a la mesa de ayuda.",
        "categoria_libre": "Pliego y aprobación",
        "verificado": False,
    },
]


def _tutorial_id(tema, clave):
    if not clave:
        return None
    categoria_slug, tutorial_slug = clave
    categoria = Categoria.query.filter_by(tema_id=tema.id, slug=categoria_slug).first()
    if not categoria:
        return None
    tutorial = Tutorial.query.filter_by(categoria_id=categoria.id, slug=tutorial_slug).first()
    return tutorial.id if tutorial else None


def _cargar_situaciones(tema_slug, situaciones_datos):
    tema = Tema.query.filter_by(slug=tema_slug).first()
    if not tema:
        print(f"⚠️  Tema '{tema_slug}' no existe todavía — importalo antes de correr este script.")
        return 0

    siguiente_orden = max([s.orden for s in tema.situaciones], default=-1) + 1
    cargadas = 0
    for datos in situaciones_datos:
        if datos.get("verificado") is False:
            continue  # sin confirmar con una fuente oficial: no se publica
        existente = Situacion.query.filter_by(tema_id=tema.id, slug=datos["slug"]).first()
        if existente:
            db.session.delete(existente)
            db.session.flush()

        situacion = Situacion(
            tema_id=tema.id,
            slug=datos["slug"],
            situacion=datos["situacion"],
            descripcion=datos.get("descripcion"),
            causa=datos.get("causa"),
            solucion=datos.get("solucion"),
            notas_adicionales=datos.get("notas_adicionales"),
            categoria_libre=datos.get("categoria_libre"),
            tutorial_id=_tutorial_id(tema, datos.get("tutorial")),
            verificado=datos.get("verificado", True),
            orden=siguiente_orden,
        )
        db.session.add(situacion)
        siguiente_orden += 1
        cargadas += 1

    db.session.commit()
    return cargadas


# Eran de TIMBÓ pero estaban cargadas en miHospital (16/12/2026): pasaron a
# TIMBÓ (Expedientes) y se borran de miHospital, donde no se ve nada de TIMBÓ.
MOVIDAS_DE_MIHOSPITAL = ["pedir-permisos-admin-local", "vencio-periodo-inscripcion-adm-local",
                         "youtube-bloqueado-capacitaciones"]


def _borrar_movidas():
    tema = Tema.query.filter_by(slug="mihospital").first()
    if tema:
        Situacion.query.filter(Situacion.tema_id == tema.id,
                               Situacion.slug.in_(MOVIDAS_DE_MIHOSPITAL)).delete(synchronize_session=False)
        db.session.commit()


def importar():
    _borrar_movidas()
    n1 = _cargar_situaciones("mihospital", SITUACIONES_MIHOSPITAL)
    n2 = _cargar_situaciones("timbo-expedientes", SITUACIONES_TIMBO_EXPEDIENTES)
    n3 = _cargar_situaciones("timbo-compras", SITUACIONES_TIMBO_COMPRAS)
    print(f"Cargadas {n1} situaciones en miHospital, {n2} en TIMBÓ (Expedientes) y {n3} en TIMBÓ Compras.")


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        importar()
