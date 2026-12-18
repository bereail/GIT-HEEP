"""Genera el Excel resumen del taller de TIMBÓ Compras del 16/12/2026 a partir del
contenido ya volcado en timboDocumentacion/circuito_compras/TALLER_TIMBO_COMPRAS_16-12-2026.md.
"""
import os

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FILAS = [
    ("Encuadre general", "Taller (no capacitación): puesta en valor de la experiencia de hospitales que ya usan "
     "TIMBÓ Compras. La provincia compra de la misma manera hace ~40 años; el cambio no es escanear el papel, es "
     "cambiar la forma de trabajar. El sistema es perfectible y mejora si se usa y retroalimenta. La compra urgente "
     "o una licitación muy grande para la que todavía no se está preparado se puede seguir resolviendo en papel "
     "mientras tanto, pero hay que arrancar con lo demás."),
    ("Las 3 preguntas clave", "Qué se compra (el objeto: determina qué órganos rectores intervienen antes). Cuánto "
     "cuesta (el monto: define si se está dentro o fuera del tope vigente según la Circular 1 anual, y los "
     "porcentajes 10%/20% de gestión directa). Es urgente (habilita, si corresponde, la Ley de Emergencia: acorta "
     "plazos y requisitos). Con esas 3 respuestas se define el camino: licitación privada (vía principal, art. 116 "
     "Ley 12.510) u 8 salidas alternativas (tope, urgencia, exclusividad, fracaso de proceso anterior, reparación "
     "con fabricante, compra entre organismos oficiales, etc.)."),
    ("Del papel al expediente electrónico", "El hospital que ya implementó armó el circuito puertas adentro antes "
     "de tocar el sistema: identificó dónde nace el pedido (ej. farmacia), por qué oficinas pasa (mesa de entrada, "
     "licitaciones) y quién interviene en cada paso. Usan un sistema interno para iniciar el pedido como PDF con el "
     "análisis de las 3 preguntas ya resuelto, que viaja por mail con la autorización de cada supervisor hasta "
     "compras. Ahí entra TIMBÓ: se carátula el expediente electrónico según la herramienta elegida. El papel "
     "desaparece, pero el diálogo entre oficinas no: es lo único que lo reemplaza."),
    ("El pliego", "Pasó de papel a 8 formularios dentro del módulo TIMBÓ Compras (conviven 2 pestañas: expediente "
     "electrónico -da sustento jurídico- y TIMBÓ Compras -gestiona la compra-). El modelo de pliego se arma primero "
     "sin firmar (prepliego) para que el Consejo de Administración lo revise antes de aprobarlo. Los formularios "
     "traen recomendaciones del órgano rector, incluida una guía para elegir el criterio de preadjudicación y "
     "conformar la comisión de preadjudicación. Aprobado por acto administrativo (documento oficial, firma "
     "conjunta), TIMBÓ desbloquea y publica el pliego automáticamente en el ecosistema."),
    ("Publicación: ojo importante", "La publicación en TIMBÓ NO reemplaza las publicaciones legales tradicionales "
     "(boletín oficial, diarios, portal de la provincia): hay que seguir haciéndolas y subir el PDF como respaldo al "
     "expediente electrónico. Los dos sistemas no están comunicados entre sí. Lo mismo con la invitación a "
     "proveedores: TIMBÓ tiene su cronograma automático (respeta las cantidades mínimas de invitación de la ley) "
     "pero se completa con un mail cuyo PDF también se incorpora al expediente."),
    ("Circulares aclaratorias vs. modificatorias", "Aclaratoria: amplía o aclara algo sin cambiarlo (ej. aclarar que "
     "un juego de sábanas es sin elástico). Modificatoria: cambia algo sustancial (cantidades, fecha de apertura, "
     "condiciones de pago) y exige un nuevo acto administrativo con firma conjunta; si es sustancial hay que dar más "
     "días de los que marca la normativa para que el proveedor ajuste su oferta, y puede hacer falta postergar la "
     "fecha de apertura."),
    ("Tribunal de Cuentas (antes de la apertura)", "Hay que correr vista desde el expediente electrónico (plazo de "
     "5 días + 1 de gracia), con la documentación en la biblioteca de normativa (SIM). El Tribunal puede pedir "
     "antecedentes si la info es insuficiente; ese pedido se centraliza por un referente de mesa de entrada, que "
     "recién empieza a correr el plazo (30-50 días aprox. según el monto) cuando anexa el pedido al expediente. "
     "Mientras se espera la apertura: 2 grillas de seguimiento (proveedores interesados/ofertas presentadas, y "
     "consultas). La gestión activa de bandejas y etiquetas da control total de dónde está cada expediente en todo "
     "momento."),
    ("Apertura y comparativa automática", "La apertura es automática en la fecha fijada y genera sola la "
     "comparativa de ofertas (exportable a Excel/CCB) con todas las ofertas y documentación ya en el expediente "
     "electrónico. Antes la comparativa se armaba a mano con errores de tipeo; ahora el precio que compara TIMBÓ es "
     "el que cargó el proveedor. Un dato puntual (número de PMS) todavía se tipea a mano -está en evaluación "
     "mejorarlo."),
    ("Transparencia de las ofertas", "Hasta el momento exacto de la apertura las ofertas quedan completamente "
     "cerradas: nadie (ni otros proveedores ni el hospital) puede verlas antes. Conviene transmitirle esto a los "
     "proveedores para dar confianza, y recomendarles no esperar al último minuto para cargar (riesgo de corte de "
     "conexión o cierre de sesión). Existen canales externos de consulta frecuente sobre el proceso."),
    ("Los 3 análisis tras la apertura", "Se reparten según 3 roles definidos de antemano por cada oficina: gestor, "
     "autorizador, supervisor. Técnico: lo hace el responsable del área (ej. farmacéutico), ítem por ítem. "
     "Económico: compara precios; el 20% es referencia orientativa de si un precio es conveniente, no regla "
     "estricta -el criterio final lo define la comisión. Administrativo: garantías, inscripciones, AFIP/ARCA, ficha "
     "limpia, etc."),
    ("Firma digital del oferente", "Identifica siempre a una persona física real (vía ID Ciudadana; no hay "
     "identidad digital de personas jurídicas en la provincia), queda al pie de la oferta, es validable, y se puede "
     "pedir documentación adicional (poder, representación) si hace falta."),
    ("Subsanación de documentación", "Si falta algo subsanable, el sistema abre un plazo de 72 horas; si no se "
     "cumple, la oferta cae sola automáticamente. La garantía indebidamente constituida NO admite subsanación."),
    ("Preadjudicación y adjudicación", "Resueltos los 3 análisis y cargadas las cantidades por renglón, TIMBÓ arma "
     "la preadjudicación automáticamente. Esa recomendación vuelve al Consejo de Administración para el acto "
     "administrativo que aprueba y adjudica (documento oficial, firma conjunta), que cierra el proceso de compras "
     "en TIMBÓ."),
    ("Órdenes de provisión (OPIC)", "Se siguen armando por fuera de TIMBÓ (sistema interno de cada hospital o a "
     "mano) y se cargan como documento oficial IMPORTADO (se pega el PDF tal cual, firma conjunta) vinculado al "
     "expediente electrónico. El proceso de TIMBÓ Compras en sí ya terminó en ese punto."),
    ("Orden correcto de los pasos finales", "Aclarado puntualmente porque generó dudas: primero el decisorio que "
     "adjudica, DESPUÉS correr vista al Tribunal de Cuentas sobre ese decisorio, y RECIÉN DESPUÉS incorporar las "
     "órdenes de provisión al expediente. El Tribunal ve todo lo actuado igual, pero ese es el orden cronológico "
     "correcto."),
    ("Escala de notificación al Tribunal de Cuentas", "Hasta aprox. $29,5 millones (monto que se actualiza) se "
     "notifica en 15 días a la instancia correspondiente. Por encima de ese monto se escala a delegaciones e "
     "instancias superiores del tribunal, hasta notificar a la Sala 2 completa en los montos más altos."),
    ("Cierre institucional", "Un referente de la Secretaría de Administración agradeció al hospital que llevó "
     "adelante la implementación por ser el primer hospital de alta complejidad en implementar TIMBÓ Compras al "
     "100%, y mencionó otros 2 hospitales de segundo nivel que también lo lograron sin necesitar mucho "
     "acompañamiento. La digitalización vía TIMBÓ es un objetivo central del gobierno; se suma gente nueva al "
     "equipo de acompañamiento a los hospitales; el objetivo del año es seguir sumando hospitales. Cierre con "
     "saludos de fin de año."),
    ("Pendiente / a seguir", "Nombres exactos de las opciones de pantalla para cada una de las 8 salidas "
     "alternativas del art. 116 (no se detallaron clic a clic). Mejora en evaluación: que TIMBÓ calcule o valide el "
     "número de PMS sin tipeo manual. Qué hospitales faltan terminar de implementar este año (se nombraron un par "
     "al pasar, sin precisión suficiente para registrar)."),
]


def main():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Taller TIMBO Compras 16-12"
    ws.append(["Tema", "Detalle"])
    for fila in FILAS:
        ws.append(list(fila))

    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="D9E1F2")
        c.alignment = Alignment(wrap_text=True, vertical="top")

    for row in ws.iter_rows(min_row=2):
        row[0].font = Font(bold=True)
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")

    ws.column_dimensions["A"].width = 32
    ws.column_dimensions["B"].width = 130
    ws.freeze_panes = "A2"

    out = os.path.join(RAIZ, "timboDocumentacion", "circuito_compras", "Taller_TIMBO_Compras_16-12-2026.xlsx")
    wb.save(out)
    print("guardado:", out)


if __name__ == "__main__":
    main()
