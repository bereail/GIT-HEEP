# Taller del 16/12/2026: experiencia de implementación de TIMBÓ Compras

Taller virtual (~2h, grabado por Meet) de la Secretaría de Administración / coordinación de implementación de
TIMBÓ con compras de varios hospitales. Encuadrado explícitamente como «taller», no como capacitación: puesta en
valor de la experiencia de los hospitales que ya lo usan, no una clase teórica. Grabación en Videos/Captures de la
usuaria (4 archivos por cortes de la grabación); transcripta el 18/12/2026 con faster-whisper «small» int8 (la
transcripción completa tiene nombres: queda fuera del repo, en `timboDocumentacion/transcripciones/`). Video
unificado y recortado (sin los ~11 min de espera inicial ni el silencio tras el cierre) para archivo de la usuaria,
fuera del repo. Lo que sigue es el contenido técnico explicado, con los nombres de quienes hablan reemplazados por
su rol.

## Lo confirmado

**Encuadre.** La provincia (y cada hospital) compra de la misma manera hace ~40 años. El cambio que exige TIMBÓ
Compras no es «escanear» el proceso en papel: es cambiar la forma de trabajar. El sistema es perfectible, pero solo
mejora si se usa y se retroalimenta. La compra urgente o una licitación muy grande para la que todavía no se está
preparado se puede seguir resolviendo en papel mientras tanto, pero hay que arrancar con lo demás.

**Las 3 preguntas para elegir la herramienta de compra**, explicadas por el referente de implementación de un
hospital de alta complejidad (el primero en implementarlo al 100%):
1. **Qué se compra** (el objeto) — determina qué órganos rectores tienen que intervenir antes (no es lo mismo un
   medicamento que una prótesis o un insumo de laboratorio).
2. **Cuánto cuesta** (el monto) — define si se está dentro o fuera del tope vigente (la Circular 1 anual fija el
   tope de la licitación privada y los porcentajes del 10%/20% para gestión directa).
3. **Es urgente** — habilita, si corresponde, la Ley de Emergencia (acorta plazos y requisitos).

Con esas tres respuestas se define el camino: **licitación privada** (vía principal, art. 116 de la Ley 12.510) u
**ocho salidas alternativas** en función del tope, la urgencia, exclusividad, fracaso de un proceso anterior,
reparación con el fabricante, compra entre organismos oficiales, etc. Pueden sumarse más preguntas según el caso,
pero estas tres alcanzan para empezar a encuadrar la gestión.

**Del papel al expediente electrónico.** El hospital que ya lo implementó armó el circuito a mano, puertas adentro,
antes de tocar el sistema: identificó dónde nace el pedido (ej. farmacia), por qué oficinas pasa (mesa de entrada,
licitaciones) y quién interviene en cada paso. Usan un sistema interno (mencionado como «Diagnos» en la grabación)
para iniciar el pedido como PDF (desde el «centro de pedido») ya con el análisis de las 3 preguntas resuelto y el
costo estimado incorporado; ese PDF pasa por las oficinas con la autorización o revisión de cada supervisor hasta
llegar a licitaciones (min 28:00–29:10). Por qué medio viaja no se entiende con claridad en el audio: en el
intercambio posterior se oye «en vez de imprimir… el PDF se manda», con menciones a TIMBÓ, mail y firmador web
(30:38–31:10), y que mesa de entrada carátula «con un correo» (30:22). Revisado de nuevo el 24/12/2026 sobre el
video del Drive de la usuaria. La orden de provisión también la arman en Diagnos y la suben como documento
importado (1:18:00). Ahí entra TIMBÓ: se carátula el expediente electrónico
según la herramienta elegida. Quién carátula varía por hospital (en este caso, el circuito arrancó con la propia
oficina de compras liderando el trámite para no frenar el arranque, y después fue cediendo la tarea a mesa de
entrada). Punto clave: el papel desaparece, pero el diálogo entre las oficinas no — es lo único que reemplaza al
papel que antes circulaba físicamente.

**El pliego.** Dejó de ser papel para ser 8 formularios dentro del módulo TIMBÓ Compras (conviven dos pestañas:
expediente electrónico, que da sustento jurídico, y TIMBÓ Compras, que gestiona la compra en sí). El modelo de
pliego se arma primero sin firmar (es un prepliego) para que el Consejo de Administración lo revise antes de
aprobarlo; los formularios tienen recomendaciones del órgano rector (incluida una guía normativa para elegir el
**criterio de preadjudicación** y conformar la **comisión de preadjudicación**). Una vez aprobado por acto
administrativo (documento oficial con firma conjunta), TIMBÓ desbloquea y publica el pliego automáticamente en el
ecosistema — ahí los proveedores pueden consultarlo y cotizar.

**Ojo: la publicación en TIMBÓ no reemplaza las publicaciones legales tradicionales.** Hay que seguir publicando en
boletín oficial, diarios y el portal de la provincia como siempre; el PDF de esa publicación se incorpora al
expediente electrónico como respaldo. Los dos sistemas no están comunicados entre sí todavía. Lo mismo con la
invitación a proveedores: TIMBÓ tiene su propio cronograma automático (y respeta las cantidades mínimas de
invitación que fija la ley), pero se complementa con un mail cuyo PDF también se incorpora al expediente.

**Circulares aclaratorias vs. modificatorias.** Aclaratoria: amplía o aclara algo sin cambiarlo (ej. aclarar que un
juego de sábanas es sin elástico). Modificatoria: cambia algo sustancial (cantidades, fecha de apertura,
condiciones de pago) y exige un nuevo acto administrativo con firma conjunta; si la modificación es sustancial hay
que darle al proveedor más días de los que marca la normativa para ajustar su oferta, y puede hacer falta postergar
la fecha de apertura.

**Antes de la apertura, correr vista al Tribunal de Cuentas** desde el expediente electrónico (plazo de 5 días +
1 de gracia), con la documentación cargada en la biblioteca de normativa (SIM). El Tribunal puede pedir
antecedentes si considera insuficiente la información — ese pedido se centraliza por un referente de mesa de
entrada del hospital/ministerio, que empieza a correr el plazo (30-50 días aprox., según el monto) recién cuando
anexa el pedido al expediente. Mientras se espera la apertura, dos grillas permiten seguimiento: proveedores
interesados/ofertas presentadas y consultas de proveedores. Punto remarcado: la gestión activa de bandejas y
etiquetas es lo que da control total de dónde está cada expediente en todo momento (antes, en papel, ese control se
perdía fácil).

**Apertura y comparativa automática.** La apertura es automática en la fecha fijada; genera sola la comparativa de
ofertas (exportable a Excel/CCB) con todas las ofertas y su documentación ya en el expediente electrónico. Antes
las comparativas se armaban a mano, con errores de tipeo; ahora el precio que compara TIMBÓ es el que cargó el
proveedor (sin ese error), aunque algún dato puntual (ej. el número de PMS) todavía se tipea a mano — está en
evaluación mejorar eso.

**Transparencia de las ofertas.** Hasta el momento exacto de la apertura las ofertas quedan completamente cerradas:
nadie —ni otros proveedores ni el hospital— puede verlas antes. Mensaje remarcado para transmitirle tranquilidad a
los proveedores: no conviene esperar al último minuto para cargar (riesgo de corte de conexión o cierre de sesión),
y existen canales externos (de otros organismos) que evacúan consultas frecuentes sobre el proceso.

**Los 3 análisis tras la apertura**, repartidos según 3 roles (gestor, autorizador, supervisor) que cada oficina
define de antemano:
- **Técnico**: lo hace el responsable del área (ej. el farmacéutico), ítem por ítem.
- **Económico**: compara precios; el 20% se usa como referencia orientativa de si un precio es conveniente, no como
  regla estricta — el criterio final queda a cargo de la comisión.
- **Administrativo**: garantías, inscripciones, AFIP/ARCA, ficha limpia, etc.

La **firma digital del oferente** identifica siempre a una persona física real (vía ID Ciudadana, no hay identidad
digital de personas jurídicas en la provincia) — queda al pie de la oferta, es validable, y se puede pedir
documentación adicional (poder, representación) si hace falta. Si falta documentación subsanable, el sistema abre
un plazo (72 horas); si no se cumple, la oferta cae sola automáticamente. La garantía indebidamente constituida no
admite subsanación.

**Preadjudicación y adjudicación.** Resueltos los 3 análisis y cargadas las cantidades por renglón, TIMBÓ arma la
preadjudicación automáticamente. Esa recomendación vuelve al Consejo de Administración (u órgano equivalente) para
el acto administrativo que aprueba la licitación y adjudica (de nuevo, documento oficial con firma conjunta), que
cierra el proceso de compras en TIMBÓ.

**Órdenes de provisión (OPIC).** Se siguen armando por fuera de TIMBÓ (cada hospital con su propio sistema interno
o a mano) y se cargan como **documento oficial importado** (se pega el PDF tal cual, con firma conjunta) vinculado
al expediente electrónico — el proceso de TIMBÓ Compras en sí ya terminó en ese punto.

**Orden correcto de los pasos finales** (aclarado puntualmente porque generó dudas): primero el decisorio que
adjudica, **después** correr vista al Tribunal de Cuentas sobre ese decisorio, y **recién después** incorporar las
órdenes de provisión al expediente. El Tribunal ve todo lo actuado igual, pero ese es el orden cronológico correcto.

**Escala de notificación al Tribunal de Cuentas según el monto**: hasta aproximadamente $29,5 millones (monto que
se actualiza) se notifica en 15 días a la instancia correspondiente; por encima de ese monto se escala a
delegaciones e instancias superiores del tribunal, hasta notificar a la Sala 2 completa en los montos más altos.

## Cierre institucional

Un referente de la Secretaría de Administración agradeció puntualmente al hospital que llevó adelante la
implementación por ser el primer hospital de alta complejidad en implementar TIMBÓ Compras al 100%, y mencionó
otros dos hospitales de segundo nivel que también lo lograron sin necesitar demasiado acompañamiento. Remarcó que
la digitalización vía TIMBÓ es un objetivo central del gobierno, que se suma gente nueva al equipo de
acompañamiento a los hospitales, y que el objetivo del año es seguir sumando a los hospitales que todavía no lo
implementaron. Cierre con saludos de fin de año.

## Lo que quedó sin resolver / a seguir

- Nombres exactos de las opciones de pantalla para cada una de las 8 salidas alternativas del art. 116: no se
  detallaron en el taller (se explicó el criterio normativo, no clic a clic).
- Mejora pendiente (mencionada como «en evaluación»): que TIMBÓ también calcule o valide el número de PMS sin
  tipeo manual.
- Qué hospitales faltan terminar de implementar este año y con qué prioridad (se mencionaron un par de nombres al
  pasar, sin precisión suficiente para registrar acá).
