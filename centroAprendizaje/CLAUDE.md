# Centro de Aprendizaje — memoria del proyecto

**Última actualización: 2027/01/02**

Contexto para retomar el trabajo desde cualquier PC. El detalle técnico está
en `README.md`; acá va lo que no se deduce del código.

## ▶ PUNTO DE RETOMA (16/12/2026) — leer primero

**02/01 — PENDIENTES:**
- **Bioingeniería: esperando la aprobación** de la Solicitud de Artículos Faltantes (35 renglones), que la usuaria
  mandó por mail el 28/12. Registrada en `/admin/solicitudes-faltantes` (servidor y local) como «Mail 28/12/2026»,
  los 35 en «Alta pedida» (el control diario avisa cuando aparezcan); los 2 CAByS del 24/12 pasaron a «Rechazado».
  Script `scripts/registrar_mail_bioingenieria.py` (en el servidor se corrió desde /tmp, sin commit allá; copia
  previa `copias/antes_mail_bioingenieria_20270102-1049.sqlite3`; local `instance/antes-mail-bioingenieria-20270102.sqlite3`).
- **Hemoterapia: FALTA ENVIAR** `D:\Bere\Downloads\Modelo_Solic_Artículos_Faltantes_Nomenclador.xlsx`
  (planilla modelo con los **51** artículos aprobados, uno por renglón, pedido de la usuaria; la versión filtrada de
  20 renglones `Solicitud_Articulos_Faltantes_Hemoterapia_02-01-2027.xlsx` quedó descartada). Sale de los 51 aprobados de `Hemoterapia_reunion_30-12-2026.xlsx` (hoja «2. HAY
  QUE AGREGAR»), revisados uno por uno contra el Catálogo WEB del 02/01 (18.614 ítems): todos son rubros 37/38;
  **26 ya estaban tal cual** (Anti-A/B/AB/D/K/C/c/E/e, paneles, portaobjetos, tubos EDTA, aguja fístula 16G…: el
  control del 29/12 no los había encontrado por palabras) y no se piden; 3 parecidos para confirmar (conector
  estéril 37.9.12.1, kit de aféresis con vidrio 37.2.752.1, Anti-CDE 10 ml vs 5 ml). Detalle en
  `Hemoterapia_control_02-01-2027.xlsx` (Downloads). Script: `scripts/armar_solicitud_hemoterapia.py`.
  Cuando se mande, registrarla en `/admin/solicitudes-faltantes` como se hizo con Bioingeniería.
- **Depósito: planilla de reunión lista** en el Escritorio, `Deposito_reunion_02-01-2027.xlsx` (mismo formato que
  la de Hemoterapia del 30/12: 805 «quedó afuera» + 183 «hay que agregar»), armada con
  `scripts/armar_planilla_deposito_reunion.py` desde `control-altas-deposito (1).xlsx` (catálogo del 02/01). Falta la reunión.

**24/12: Bioingeniería — 2 CAByS cargados en TIMBÓ por Claude (pedido explícito), como BORRADOR, sin enviar**:
**SDO-202600503788** (renglones 1-18) y **SDO-202600503790** (19-36), mensaje «Alta de bienes para el Hospital —
servicio Bioingeniería (1 de 2 / 2 de 2)». 36 renglones = las 35 familias de
`Bioingenieria_familias_limpio_22-12-2026.xlsx` + DOSIMETRIA (cód. 7201, de Consejo/Dirección/DX). Grilla con rubro,
elemento, objeto del gasto y «— Cód. externo: …» (códigos del hospital de cada familia, sacados de
`antes-de-completar-columna-c-20261222.xlsx` + `control_altas_bioingenieria_17-12-2026.json`):
`bioingenieria/Bioingenieria_para_cargar_CAByS_24-12-2026.xlsx` (azul = se pide aunque hay algo parecido; amarillo =
genérico sin código: Repuesto electrónica, Repuesto endoscopio, Colimador). Decisiones de la usuaria en
`Bioingenieria_dudosos_24-12-2026.xlsx` (trócar, HOOK, cable humidificado, oftalmoscopio, BTR: se piden igual).
Rechequeado contra el Catálogo WEB del 24/12 (18.581 ítems): ninguno existía. Verificado reabriendo cada documento: 18
renglones en cada uno, idénticos a la grilla. **Enviados a firma por la usuaria el 24/12** y registrados en
/admin/solicitudes-faltantes (servidor y local) como «Alta pedida» con `scripts/registrar_cabys_bioingenieria.py`
(código del hospital en la nota; copia previa `copias/antes_cabys_bioingenieria_20261224-0833.sqlite3`); el control
diario avisa cuando aparezcan en el catálogo. Técnica de carga: los campos del
modal tienen `name` fijo (rubro, subrubrofamilia, elemento, descripcion, inciso, partida_principal, partida_parcial,
partida_subparcial, unidad_medida, marca); se llenan por JS con el setter nativo + eventos input/change/blur, de a
pocos renglones por llamada (18 juntos superan los 45 s).

**28/12 — los 2 CAByS de Bioingeniería (SDO-202600503788 y SDO-202600503790) fueron RECHAZADOS**: los
consideraron equipamiento/proyectos médicos, no Alta de bienes CAByS. Van por otro circuito: Solicitud de
Artículos Faltantes del Nomenclador (planilla modelo). Armada `Solicitud_Articulos_Faltantes_
Bioingenieria_28-12-2026.xlsx` (Desktop de la usuaria) con **35 renglones = las 35 familias de
`Bioingenieria_familias_limpio_22-12-2026.xlsx`** (se sacó solo DOSIMETRIA, cód. 7201: no es una familia de
Bioingeniería, es de Consejo/Dirección/DX. Reparación BTR —rubro 502, servicio— SÍ se mantiene: es una de
las 35 familias de Bioingeniería aunque su rubro no sea de bienes). Registrada en
`/admin/solicitudes-faltantes` (**solo local, no servidor**, id 7) con `armar_solicitud_bioingenieria.py`
(quedó en el scratchpad de la sesión, no en el repo); copias previas
`instance/antes-cargar-solicitud-bioingenieria-20261228-095012.sqlite3` y
`instance/antes-corregir-solicitud-bioingenieria-20261228-100714.sqlite3`. **Rechequeada contra el Catálogo
WEB real bajado el 28/12 (18.581 ítems, mismo sitio oficial `santafe.gob.ar/gestionesdecompras` que ya usa
`actualizar_catalogo.py`)**, no contra el del 24/12 (esa copia puntual no había quedado guardada en esta PC).
Resultado: 10 renglones «revisar» (algo parecido), 25 «no está»; **mandada por mail el 28/12** (ver
PENDIENTES del 02/01 arriba).

**24/12 — traspaso del pedido a Compras (artifact «Del Pedido al Pago»):** las 17 capturas del CD-01
redibujadas como maquetas HTML (nítidas, recuadro rojo en lo que se toca, link al minuto del video). Respuesta
oficial: Guía de Proceso pasos 1–4 → el área solicitante pide carátula, carga nota/CD-01/ficha/presupuestos y hace
el **Pase** (ese pase es el traspaso); pero «lo decide cada jurisdicción» (video QH7zvgZ7sbQ 26:25). Taller 16/12
(video del Drive de la usuaria, retranscripto): un hospital arma el pedido en Diagnos → PDF con autorizaciones →
Compras carátula; el medio del PDF no se entiende en el audio (30:38). ¿Mail en vez de nota de pedido? se preguntó
en la capacitación oficial y no se respondió (41:36). **Cómo lo hace el HEEP: no está en ninguna fuente**
(preguntar a Compras). Recorte para escuchar: `D:\Bere\Downloads\Taller_16-12_pedido_28m00-31m45.mp4`.

**28/12 — preguntas armadas para llevarle a Compras** (nada de esto está en ninguna fuente del repo, se buscó en la
transcripción del taller, el chat de WhatsApp «Compras H E Eva Perón» y la Guía de Proceso oficial):
1. Antes de que el expediente entre a TIMBÓ, ¿el pedido se arma en algún sistema propio del HEEP (tipo «Diagnos») o
   se hace en papel/Word?
2. ¿Por qué medio llega ese pedido a Compras en el HEEP: mail, nota de pedido impresa, o se sube directo a TIMBÓ?
3. Si es por mail: ¿a qué casilla, con qué asunto o formato para que lo tomen?
4. El PDF del pedido del área solicitante, ¿necesita alguna firma/autorización previa (jefe de servicio) antes de
   mandarlo, o eso se resuelve después, ya en el expediente?
5. El «Pase» del paso 4 de la Guía de Proceso, ¿lo hace el área solicitante misma o lo tiene que hacer otra persona?
6. ¿Quién carátula el expediente en el HEEP: la propia oficina de Compras, o Mesa de Entradas?
7. **«Bóveda»** (término del Diccionario, estado `pendiente` en `glosario.json`): lo preguntó alguien en el chatbot
   de TIMBÓ Compras el 18/11 y no hay ninguna fuente oficial que lo mencione. ¿A qué se refiere en el circuito de
   compras del HEEP?

**HECHO — `VIDEO-CD01`** (23/12): el artifact "Del Pedido al Pago"
(`https://claude.ai/code/artifact/c6321838-5921-43e1-8a60-fa33bdb50661`) quedó con la Rama A reescrita en 9
pasos según el video oficial del CD-01 (`https://youtu.be/b76RDFmcV3c`) y **todo desplegable con capturas**:
17 cuadros del video CD-01 (sacados desde Chrome, silenciado; se taparon dos números tipo CUIL en «Enviar a
Firmar»), las capturas ya verificadas de las lecciones (`app/static/img/timbo-compras|timbo-expedientes`)
para el Camino B, «Nace el pedido» y las referencias, y 5 cuadros del video de pago (`BzxCGnsajmw`). Ese
video muestra el procedimiento oficial de la Biblioteca de Procedimientos Administrativos («Gestión
Directa - Por Monto Menor al Tope»): con eso se completaron el paso CD-02→CD-05 (también se pueden cargar en
PDF con las plantillas; CD-05 = «Doc. Importado» o «Acta Libre») y la Gestión de pago (pasos 14 a 20:
comprobantes → refrenda → autoriza → SIPAF → pago → control → vista al TCP y Guarda Temporal). Sin imagen
quedaron Vista al Tribunal de Cuentas y OPIC (no hay captura oficial). yt-dlp ya no baja estos videos
(«This video is not available»): usar el método de `scripts/capturas/`; para que no suene, antes de abrir el
video se guarda en localStorage de youtube.com `yt-player-volume` = muted (desde `youtube.com/robots.txt`).

**DESCARTADO — `BUSCADOR-IA`** (24/12, «olvidate del buscador ia»): queda en esta rama
(`/admin/nomenclador/buscador-ia`, f78d675) y viaja apagado sin `ANTHROPIC_API_KEY`. No proponerlo ni deployar
la clave salvo que la usuaria lo pida.

21/12 (noche): **LC-02 (Solicitud de compra por licitación) sumado a `/formularios`**, con el mismo circuito
que LC-01/LC-03: se arma a partir del Reporte de Pedido (fecha, área solicitante = sector tal cual, renglones
con cantidad/detalle/precio unitario, costo total estimado), y el botón de descarga solo aparece después de
subir un pedido. La planilla modelo (36 renglones, se clonan filas si el pedido trae más) sale de vaciar un
documento real de Biología Molecular que pasó la usuaria — características específicas, modalidad, servicios
adicionales y fundamento quedan en blanco para completar a mano (no salen del pedido). 239/239 tests.

21/12 (noche): **la Nómina de oferentes (LC-12) de `/neumo` ya trae cargados Air Liquide y Praxair** (los
únicos dos proveedores de ese circuito, según el archivo que pasó la usuaria) como valor por defecto —
`generar_lc12(fecha, modelo=...)` ahora acepta qué molde usar; `/formularios/lc12.docx` sigue con la nómina
genérica en blanco.

21/12 (tarde): **Carolina Retamar confirmó por mail (viernes 19/12) las altas de Anatomía Patológica** —
cruzados sus 19 códigos uno por uno contra el servidor: coinciden exactamente con lo ya registrado el 19/12
(dos tipeos de ella en el mail, «28-4» por «38-4» y «761» repetido por «762», no afectan nada). La usuaria
ya le respondió directamente, sin que Claude mande nada. **Pendiente para mañana: sentarse con Bioingeniería**
a repasar `Bioingenieria_para_reunion_21-12-2026.xlsx` (315 artículos para pedir el alta, agrupados en 16
familias por color cuando podrían unificarse en un mismo pedido; 113 quedaron afuera por parecerse a algo
que ya está en TIMBÓ — confirmar antes de descartarlos) antes de pedir las altas.

21/12 (tarde): **`/formularios` deployado (`bb27672`)** — dos arreglos: los renglones del LC-01/LC-03 pasan
a numerarse 1, 2, 3... en vez de I, II, III... (se saca `_romano`, sin uso); las descargas (LC-01/LC-03/LC-12)
llevan `Cache-Control: no-store` para que el navegador no sirva un `.docx` viejo cacheado al volver a
descargar después de subir un pedido nuevo. Probado en el navegador y por curl contra el servidor real
(headers y contenido del `.docx` verificados). 238/238 tests en local, 147/147 en el servidor. Copia previa
`instance/antes-deploy-formularios-20261221-104000.sqlite3`.

21/12: **borrados del servidor real el revisor de Farmacia «Claudia» y la llave de servicio «informaica»
(Informática)**, a pedido de la usuaria: ninguna de las dos la va a seguir usando el área (Claudia: 122
observaciones de 8.564 amarillos, 1%, último acceso 20/11/2026; informaica: llave ya finalizada y enviada
por la usuaria el 23/11/2026). Copia previa en el servidor:
`instance/antes-de-borrar-claudia-informaica-20261221-082339.sqlite3`. Borrado manual en el orden correcto
(sin cascada declarada en los modelos): historial de observaciones → observaciones → revisor; y
revisiones/necesidades/registro/bodegas → llave. Quedan revisores de Farmacia: bereComputos,
rodriAnatoPatologica. Quedan llaves de servicio: deposito, IMPRENTA, Bioingenieria, in (Intendencia).
Servicio reiniciado y verificado (`systemctl restart timbo-capacitaciones`, 302 en `/admin/nomenclador/revision`
como admin sin sesión, esperado).

19/12: **Anatomía Patológica RESUELTA** — mail de nomencladorms del 19/12 con las altas; verificadas en el Catálogo
WEB del 19/12 (18.439 ítems): los 19 renglones tienen código (37.2.754–762, 38.4.275–277, 38.4.60.4/.5; navajas →
genérico 38.6.14.1). Registradas «Dado de alta» en el servidor con `scripts/registrar_altas_anatpat.py` (copia previa
`copias/antes_altas_anatpat_20261219-1146.sqlite3`). Errores de tipeo en el catálogo (GIEMNSA, TRICOMICA, «TACOS71760»):
la usuaria decidió no reclamarlos. También desestimado (19/12): probar la guía de Ubuntu 20.04 + Apache en un 20.04 real.
19/12: **menú lateral de TIMBÓ sin Glosario ni Nomenclador** (siguen en «Recursos» de la barra superior; miHospital
conserva su Glosario). **Deployado `a02ab0b`** (main y servidor; 147/147, 238 tests): incluye lo del 18/12 (capturas de
miHospital, taller de TIMBÓ Compras, planillas de Intendencia). **Intendencia**: las 26 altas
(`Intendencia_para_cargar_CAByS_18-12-2026.xlsx`) rechequeadas contra el catálogo del 19/12: ninguna apareció, siguen
haciendo falta. **Cargadas en TIMBÓ por Claude (pedido explícito), como BORRADOR, sin enviar**: SDO-202600490867
(renglones 1-13, ya venía del 18/12) y SDO-202600492599 (14-26). Ojo: el ícono de disquete de arriba NO guarda los
renglones; hay que usar «Guardar como borrador» al pie. Encabezado (fecha, jurisdicción, correo), destinatario y
firma conjunta sin completar: los pone la usuaria al enviar. En `/admin/solicitudes-faltantes` (servidor y local):
estado nuevo «Cargado en TIMBÓ (borrador)», Intendencia con 2 solicitudes (`registrar_cabys_intendencia.py`; copia
previa `copias/antes_cabys_intendencia_*`). **Enviados a firma por la usuaria el 19/12** (firma conjunta Vanesa
Seguezzo, estado «Firmar Documento Oficial»): los 26 en «Alta pedida» en servidor y local
(`marcar_cabys_intendencia_enviado.py`); el control diario avisa cuando aparezcan en el catálogo.

17/12: **auditoría UX/UI + accesibilidad (WCAG 2.2)** — commit local, SIN deploy (pedido explícito). Cambios sin tocar
navegación ni lógica: contraste (`--text-faint`, `--success`, etiquetas de color, estrellas), «Saltar al contenido»,
menú lateral como `<nav>`, menú del celular con `aria-expanded`/Escape/foco (cerrado = fuera del teclado), buscador
(se abre al escribir o con clic, no al pasar con Tab; flechas; Escape devuelve el foco; desde 2 letras; descarta
respuestas viejas), chat devuelve el foco al cerrar, formularios con ayuda visible (no en el placeholder) y botón
«Enviando…» (solo `form.form-card`), 404/error con `h1` y salidas, títulos de las tarjetas del inicio como `h2`, «0%»
del menú oculto hasta que hay avance, objetivos de 24px (44px táctil), `prefers-reduced-motion`. Sección al final de
`styles.css` «Usabilidad y accesibilidad (17/12/2026)». **Propuestas pendientes de aprobación** (cambian la navegación):
ver el informe de la sesión — menú lateral de TIMBÓ con ~17 entradas y accesos repetidos (Recursos ×3, consulta ×3).
17/12 (después): **lecciones más fáciles de leer, prueba en «Primeros pasos» de TIMBÓ Compras** (aprobado: «dale»; SIN deploy,
a mostrar en local): bloques nuevos `resumen` («En esta lección») y `link` (enlace con nombre) en `_bloques.html`;
«Lección X de N» en todas las lecciones; las 3 lecciones del módulo sin datos repetidos ni recuadros en fila (de 5
avisos a la vista a 1 en «Requisitos»), mismos datos oficiales. Si la usuaria aprueba: extender al resto de los módulos.
17/12 (noche): regla de la usuaria «no info de más, es agobiante; si se interesa, que expanda». Lecciones de TODOS
los temas: a la vista solo texto, pasos, requisitos, esquemas y UN aviso; consejos, definiciones, más avisos, videos,
PDF y enlaces van plegados en «Más información» (`dividir_bloques_leccion` en `app/__init__.py`, test
`test_lecciones_a_la_vista.py`). Se descartó el recuadro «En esta lección». Versión del sistema al pie del menú
lateral; atajos de la guía rápida solo en celular; sin «Recursos» repetido en el menú lateral de los temas.
17/12 (noche): **menú lateral de los temas más corto** (pedido: hacerlo ya): sin «Primeros 15 minutos», «Mi
progreso» ni «Documentación oficial» (están dentro de «Capacitación», que queda marcada en esas páginas); sin títulos
de sección (un separador); «Dejá tu opinión» y la versión al pie. **Videos de capacitación ELIMINADOS** a pedido
(«que no quede nada»): sección, panel /admin/videos, modelo, tabla (migración d7e8f9a0b1c2), archivos, scripts y
tests; límite de subida vuelve a 8 MB. Siguen en el historial de git y la grabación original en Descargas.
17/12 (tarde): **miHospital Quirófano** — lección «La ficha de la cirugía, paso a paso», situación «Cerré la cirugía y
me olvidé de cargar algo», 6 términos de glosario (fuente: capacitación grabada, `timboDocumentacion/MIHOSPITAL_QUIROFANO_CIRCUITO.md`;
sin capturas: el video muestra datos de pacientes). **Nomenclador contra el catálogo del 17/12** (18.383 ítems, 52 nuevos
desde el 15/12): Intendencia sin códigos dados de baja; paño de microfibra pasa a pedirse dentro del elemento nuevo 13.1.49;
planilla de reunión regenerada (`Intendencia_reunion_17-12-2026.xlsx`, 9 dudas). Bioingeniería (2.532/2.539 respondidos) y
Depósito (1.549/1.823, 252 sin responder) **todavía no enviaron** su revisión; control automático guardado en
`revision_nomenclador_por_servicio/bioingenieria|deposito/`. **Clasificación hecha (17/12)**: `datos_altas_deposito.py`
(162 a mano: 133 con código existente, 29 a pedir) y `datos_altas_bioingenieria.py` (116 «puede existir» a mano + el
resto por familias de equipo: 165 con código existente —reparaciones con 502.3.11.1—, 258 a pedir en 32 elementos).
Planilla de reunión genérica: `scripts/armar_planilla_reunion_servicio.py <servicio> <catalogo> <salida>` (valida
códigos y cobertura; cruza los «sin dueño» con las listas de los otros servicios). 10 «sin dueño» de Intendencia
los pidió Depósito como propios.
17/12 (tarde): **errores siempre explicados** (pedido: «jamás debe aparecer un 502»): handlers en `app/__init__.py`
(400/CSRF, 403, 405, 413, 429, 500, 503; JSON si es pedido de datos), páginas estáticas `app/static/errores/` para
cuando la app no responde (502/503/504, se recarga sola cada 30 s), 413 y 429. **nginx del servidor de prueba editado**
(solo el server block del sitio; copia en /root/timbo-capacitaciones.nginx.bak-*; líneas en `deploy/nginx/errores-timbo.conf`).
Apache oficial: `ErrorDocument` en `deploy/apache/timbo-capacitaciones.conf`. Probado apagando la app: muestra la página.
17/12: **Oxígeno RESUELTO** — las 3 altas aparecieron en el Catálogo WEB del 17/12 (501.2.37.1 concentrador,
501.2.38.1 tanque madre, 501.2.39.1 BPAP), registradas «Dado de alta» en el servidor (`registrar_altas_oxigeno_anatpat.py`,
copia previa en copias/antes_altas_oxigeno_anatpat_*). **Anatomía Patológica**: 19 renglones pasados a «Alta pedida»
(mail del 11/12); el control diario ahora vigila también los pedidos con genérico. Al 17/12 ninguno apareció (58 ítems
nuevos desde el 11/12, 0 parecidos). Bioingeniería: la usuaria da su revisión por terminada (planilla del 17/12).

16/12 (noche): **deployado `015e6e3`** (147/147; las 3 situaciones de TIMBÓ ya no están en miHospital y sí en
TIMBÓ Expedientes, verificado en producción). Después, **glosario propio de miHospital** (aprobado por la
usuaria): página `/temas/mihospital/glosario` (los 20 términos de `GLOSSARY` del JSON, con buscador; vuelve
«Glosario» al menú lateral) y términos explicados dentro del texto (`static/js/glosario-tema.js`: primera
aparición por lección o por situación, se abre al tocar/pasar el mouse). Qué temas lo tienen:
`TEMAS_CON_GLOSARIO_PROPIO` en `app/__init__.py`; los de TIMBÓ siguen yendo al Diccionario. También capturas
atenuadas (brillo 0.86) en miHospital. Revisión en celular (390px): sin desbordes; después, solo en miHospital:
sugerencias de 44px, 96px libres al final (el botón del asistente no tapa la última línea) y «tocá para
ampliar» en pantallas táctiles. TIMBÓ tiene lo mismo pendiente si se quiere (no se tocó).
Pedidos de la usuaria (16/12 noche): en miHospital, cada vez que se habla de iniciar sesión se aclara que
usuario y contraseña son los mismos del sistema de compras del hospital. Capturas de miHospital regeneradas con
`scripts/capturas/mejorar_mihospital.py` desde `timboDocumentacion/manual_img` (originales, no se tocan): cada
captura es un RECORTE de lo que explica la lección (zonas definidas a mano en `ZONAS`), al doble con nitidez,
porque enteras la letra quedaba diminuta (pedido: «están demasiado lejos»). No hay originales de más
resolución: lo ideal sigue siendo capturar de nuevo. Las imágenes de las lecciones llevan `?v=` (fecha del
archivo) para que el navegador no muestre la vieja.
16/12 (noche): **videos de la reunión del 01/12 (alta de bienes) en Recursos → Videos de capacitación**: 5 cortos
armados con `scripts/capturas/recortar_reunion_nomenclador.py` desde `D:\Bere\Downloads\2026-12-01 09-05-31.mp4`
(grabación de pantalla completa de Meet: se recorta SOLO la pantalla compartida; lo conversado va como audio + placa;
borroneados el correo y el nombre/CUIL de la destinataria; afuera los tramos con nombres). Viven en
`app/static/video/capacitacion/` y se cargan con `scripts/cargar_videos_capacitacion.py` (en el deploy), con
«Lo importante de este video» por escrito. Aprobado por la usuaria mirándolo en local. **Deployado: main y
servidor en `094fa01`** (5 videos cargados, 147/147, 235 tests). Ojo: `tests/test_video_capacitacion.py` antes
borraba la carpeta entera de videos (por eso el primer deploy cargó 0); ahora solo borra lo que crea el test.

16/12 (noche, «todas» las sugerencias): zoom en la imagen ampliada (rueda, pellizco, doble clic, botones ±,
arrastrar; `main.js`); **control de datos personales** `scripts/revisar_datos_personales.py` (DNI/H.C./CUIL…
en textos; test + paso 2b del deploy, que vuelve al commit anterior si encuentra algo); arreglos de celular
también en TIMBÓ; «Qué significa…» de miHospital a su glosario; datos del paciente de prueba borroneados
también en `timboDocumentacion` (originales y notas; siguen en el historial de git); hoja imprimible
`/temas/mihospital/una-pagina` (`HOJA_UNA_PAGINA` en `ui/routes.py`, sale de lecciones y situaciones; se
imprime en claro). Pendiente: **capturas nuevas de miHospital** (la usuaria tiene que iniciar sesión en su
Chrome; tapar datos de pacientes, ver [[sin-datos-personales]] en la memoria). Colores fijos de
callouts/quiz/consulta corregidos para el tema oscuro. Color por sistema: tarjetas del portal (miHospital azul
noche, TIMBÓ verde azulado) y menú lateral de TIMBÓ en verde azulado suave.

16/12 (tarde): **miHospital separado de TIMBÓ** (`47b9fff`, `36580c0`,
`51d535e`; aprobado por la usuaria mirándolo en local):
- Portada de cada tema: recuadro «Contenido de <tema> actualizado al DD/MM/AAAA» = fecha del último commit de su
  JSON (`CONTENIDO_POR_TEMA` en `app/__init__.py`; Claves y Consultas no tiene JSON: sin fecha). La versión del
  topbar sigue siendo una sola para todo el sistema (decisión: un sitio = un deploy).
- miHospital con estética propia: oscura azulada + letra Nunito (`app/static/fonts/`, OFL; la CSP solo deja
  fuentes propias). Todo por variables en `body[data-tema-slug="mihospital"]` en `styles.css`. TIMBÓ no cambió
  (pedido explícito: «timbo dejalo como está»).
- **En miHospital no se ve nada de TIMBÓ** (pedido explícito): sin menú Recursos, Novedades de TIMBÓ, Recursos,
  ni «Qué significa…» (ese diccionario es de Compras; miHospital tiene su propio glosario). 3 situaciones de TIMBÓ que estaban en miHospital
  (permisos/curso de Administrador Local ×2, videos en YouTube) pasaron a TIMBÓ (Expedientes) en
  `scripts/importar_faq_chats.py`, que además las borra de miHospital. Verificado recorriendo las 38 páginas.
- **Al deployar: correr también `scripts/importar_faq_chats.py` en el servidor**, si no las 3 siguen en miHospital.
  225/225 tests.

16/12 (noche, ya deployado desde la otra PC): **/formularios
confirmado de punta a punta y con dos protecciones nuevas** (alcance explícitamente limitado a
`/formularios`; `/neumo` queda sin tocar, comparte `_subir_pedido()` pero con los flags en `False`):
- **Validación real de formato**: si el archivo subido no termina en `.html`/`.htm`,
  `_subir_pedido(..., validar_extension=True)` corta antes de intentar parsear y muestra «El archivo
  tiene que ser el Reporte de Pedido en formato .html… No se aceptan PDF, Word ni Excel.» — antes
  dependía de que el parser fallara solo (funcionaba, pero con un mensaje genérico). Aclaración del
  mismo texto agregada también como texto visible debajo de la zona de arrastre en `formularios.html`
  (pedido explícito de la usuaria: que **se vea** que el único formato aceptado es `.html`).
- **La pantalla se resetea entera al refrescar** (`limpiar_al_cargar=True`): antes, un GET a
  `/formularios` (ej. F5) seguía mostrando el pedido de la visita anterior porque leía
  `_pedido_de_sesion()` también en el método GET. Ahora en GET siempre arranca en blanco — la sesión
  sigue viva por debajo (las descargas de LC-01/LC-03 andan igual sin volver a subir nada), pero la
  pantalla no quedó pegada a un resultado viejo.
- **Confirmado el fix del 502 con un archivo real, no solo el test sintético de 300 filas con
  monkeypatch que ya existía** (ese test se mantuvo, sigue siendo válido): se armó un Reporte de
  Pedido de 400 renglones duplicando de verdad la estructura HTML de `tests/datos/pedido_1999_bioingenieria.html`
  (mismas etiquetas `<tbody>/<tr>/<td class="numero">`, no un dict armado a mano) y se subió por HTTP
  real contra el servidor local: `Set-Cookie` de ~220 bytes (nada de 502), y los `.docx` descargados
  se abrieron con `python-docx` con 407 y 421 filas de tabla respectivamente — sin corrupción.
  Repetido además **en un Chrome real** (no curl): un `File` construido con los bytes exactos del
  archivo real (`windows-1252`) subido al input oculto vía `DataTransfer` + evento `change`, igual
  que haría un usuario arrastrando el archivo — el pedido se procesó bien («Pedido N.º 1999 listo —
  3 renglones») y mostró los botones de descarga. (Ojo para la próxima vez que se quiera simular una
  subida de archivo por JS: construir el `File` desde un string JS con `new File([texto], ...)` lo
  re-codifica como UTF-8 y rompe los caracteres `º/ñ/í` al decodificarse como windows-1252 del lado
  del servidor — hay que usar los bytes crudos del archivo, no un string.)
- Tests nuevos en `tests/test_formularios_lc.py`: `test_formularios_rechaza_archivo_que_no_es_html` y
  `test_formularios_refresca_en_blanco_pero_neumo_no` (este último confirma explícitamente que
  `/neumo` NO cambió de comportamiento). 221/221 tests OK.

16/12 (noche, sin deployar todavía): **dos cosas chicas más** —
- **Aclaración de credenciales en miHospital**: bloque `tip` nuevo en la lección `ingresar` (primeros
  pasos) aclarando que el usuario y contraseña son los mismos que ya se usan para el sistema de compras
  del hospital (dato real confirmado por la usuaria, no hace falta pedir uno nuevo). Solo en
  `scripts/content_mihospital.json`, reimportado (mismos 22 tutoriales/19 tareas, sin cambios de conteo).
- **Indicador de versión en el topbar** (`V AAAA/MM/DD HH:MM`, junto al logo «Centro de Aprendizaje»,
  en todas las páginas): se toma solo de la fecha del último commit vía `git log -1` (`app/__init__.py:
  _version_sistema()`, calculado una sola vez al arrancar la app, nunca por pedido — no tiene sentido
  correr git en cada request si no cambia hasta el próximo reinicio). Se oculta en celular (`@media
  max-width:520px`, mismo bloque que ya truncaba el título) para no romper el layout angosto. Pensado
  para que de un vistazo se sepa qué versión está corriendo, sin mantenimiento manual. 218/219 tests
  (el que falla es preexistente y flaky, no relacionado: pasa solo en aislado).

16/12 (noche, deployado `845eece`): **acceso directo «📚 Ver todos los módulos» en la guía rápida de
cada tema** (`tema_inicio.html`, barra `gr-atajos`). Los otros tres pedidos por la usuaria (Tareas,
Problemas, Diccionario) ya estaban armados ahí mismo con otro ícono/nombre («🔎 Quiero hacer…», «🩹
Tengo un problema», «📖 Qué significa…»): no se duplicó nada, solo faltaba el link a `/temas/<tema>/categorias`
(la página «Módulos», que ya lista todo el contenido del tema). Verificado antes de deployar: conteos
exactos contra la base (miHospital: 7 módulos/22 tutoriales, 13 situaciones, 19 tareas) y 219/219 tests.
Deploy: `git push origin nomenclador-capacitacion:main` + `deploy_servidor.sh`, los 7 pasos en verde
(147/147 batería del servidor), confirmado en `timboheep.duckdns.org/temas/mihospital/`.

16/12 (noche): **Videos de capacitación suman «resumen»** — campo de texto libre (`VideoCapacitacion.resumen`,
migración `c4d5e6f7a8b9`, solo agrega la columna), una pregunta clave o ítem importante por línea. Se muestra
como lista («Lo importante de este video») en `/admin/videos` y en el público `/recursos/videos`
(`resumen_items` en el modelo separa por líneas y descarta las vacías). Pensado para que alguien decida si le
sirve mirar el video entero sin tener que arrancarlo (criterio de la usuaria: breve y accionable).

16/12 (tarde): **cuatro cosas nuevas, deployadas** (ver «Deploy» más abajo) — 217/217 tests OK:
- **Videos de capacitación**: modelo `VideoCapacitacion` + admin `/admin/videos` (subir/listar/borrar,
  solo mp4/webm/mov) + público `/recursos/videos`. Archivos en `app/static/video/capacitacion/`
  (fuera de git, pesan). `MAX_CONTENT_LENGTH` general subió de 8 a 500 MB para poder subirlos; la
  ruta de imágenes (`/admin/temas/<slug>/imagenes`) volvió a su propio límite de 8 MB a mano
  (`request.content_length` + `abort(413)`), si no quedaba roto el test que lo cubre.
- **Estadísticas** (`/admin/estadisticas`): dos gráficos nuevos sin JS (`estadisticas.por_dia` /
  `.por_hora` en `app/services/estadisticas.py`, CSS `.mini-bars` en `styles.css`) — uso por día
  (últimos 31) y por horario (todo el historial), hora de Argentina.
- **Recursos reordenado**: la portada (`recursos/inicio.html`) pasa los tres grupos («día a día» /
  «entender» / «profundizar») a `<details>` plegables (solo «día a día» abierto por defecto); sumé
  la tarjeta «📝 Formularios» (va a `/formularios`, lo del 15/12). El nav lateral (`base.html`) tenía
  SU PROPIA lista aparte (`recursos/_grupos.html`): ahí también hubo que sumar Formularios y Videos,
  y anidar cada subgrupo en su propio `<details>` (antes el desplegable «Recursos» del nav mostraba
  los tres grupos juntos de una — mala UX, señalado por la usuaria). Dos listas de tarjetas que se
  pisan un poco (`inicio.html` vs `_grupos.html`): si se agrega un recurso nuevo, revisar las dos.
- **«Mis consultas»** sale del menú (los dos branches de `base.html`); pasa a ser un link dentro de
  «Tengo una duda» (`consulta_nueva.html`).
- Portada del portal (`portal_inicio.html`): acceso directo a «🔄 Nomenclador de artículos», al lado
  de «Timbó paso a paso» (antes solo estaba adentro del desplegable de Recursos).

16/12 (mañana) — **Intendencia, trabajado con la usuaria hasta la planilla de reunión**: ver
«Metodología: planillas de alta por servicio» más abajo en este archivo para el procedimiento
general. Carpeta nueva **`timboDocumentacion/nomenclador/revision_nomenclador_por_servicio/<servicio>/`**
(antes todo suelto en `timboDocumentacion/nomenclador/`): la de Intendencia (`intendencia/`) quedó
con el JSON de origen y **un solo Excel, el de reunión** (`Intendencia_reunion_16-12-2026.xlsx`,
3 hojas: 90 artículos a confirmar agrupados por parecido, 8 dudas con una pregunta clara cada una,
26 pedidos de alta nuevos con 1 advertencia de variante parecida pero no igual) — los otros Excel
técnicos (`armar_altas_intendencia.py`, `armar_planilla_intendencia_estados.py`) se regeneran en
segundos si hacen falta de nuevo, no hace falta guardarlos. **Siguiente paso: la usuaria se sienta
con el agente de Intendencia** a repasar esa planilla; después hay que cargar las respuestas.

15/12: **Servicio de Oxígeno (OP 1090/1091) y Anatomía Patológica, cargados en `/admin/solicitudes-faltantes`
tanto en local como en el servidor**, rechequeados contra el Catálogo WEB del 15/12/2026 (18.331 ítems, bajado
fresco con `scripts/actualizar_catalogo.py`):
- **Oxígeno**: ya estaba cargado en el servidor de una corrida anterior (14/12), solo faltaba en local — cargado
  con `scripts/cargar_solicitudes_faltantes.py` + `solicitudes_oxigeno_14-12-2026.json`. Sigue igual que el
  14/12: concentrador y tanque madre (OP 1090) → `503.2.7.1 SERVICIO DE OXIGENOTERAPIA` (genérico); CPAP y tubo
  (OP 1091) → ya están (`501.2.35.1` y `501.2.28.1`); BPAP (OP 1091 Rg.1) → sigue sin código, **falta que la
  usuaria lo cargue a mano en TIMBÓ** (Documentos oficiales → Gestión → «Timbó Compras: Alta de bienes y
  servicios CAByS», grilla completa en la hoja 2 de
  `Oxigeno_OP1090_1091_Nomenclador_15-12-2026.xlsx` en Downloads). **Pendiente real: avisar cuando se firme** —
  Claude no puede entrar a TIMBÓ por su cuenta ni quedar corriendo solo entre sesiones; en cuanto la usuaria
  cargue el CAByS y pase el número de SDO, hay que anotarlo acá y revisarlo cada vez que se trabaje junto con
  Chrome y la sesión de TIMBÓ de la usuaria abierta.
- **Anatomía Patológica, 19 renglones**: nunca se había cargado el seguimiento (la planilla del 11/12 solo se
  había armado y mandado por mail a nomencladorms@santafe.gov.ar el viernes 11/12, sin número de expediente FORM
  — confirmado por la usuaria). Cargada con `solicitudes_anatomia_patologica_15-12-2026.json` (clasificación
  igual a la del 11/12, verificada de nuevo hoy: los 19 elementos del catálogo no cambiaron en 4 días). **Las 19
  siguen en 0/19 dado de alta** — se mandó el pedido pero el Catálogo WEB todavía no sumó ningún artículo nuevo
  de los pedidos.
- Deploy a producción: commit `d4dd965` pusheado a `main`, `git pull --ff-only` en el servidor, backup previo en
  `copias/antes_cargar_oxigeno_anatpat_20261215.sqlite3`, corrido `cargar_solicitudes_faltantes.py` para
  Anatomía Patológica (Oxígeno ya estaba). Verificado visualmente en `timboheep.duckdns.org/admin/solicitudes-faltantes`:
  coincide con local.

15/12 (más tarde): **licitación nueva de Neumonología (BPAP/CPAP/tubo/concentrador/tanque madre, dic. 2026 –
may. 2027)**, a partir del Pedido interno N.º 2149 (13/11/2026, Neumonología Adultos, Jesica Villarreal) y las
Especificaciones Técnicas de la Dra. Nadia Branda (Nota N.º 36.849/26-I, 27–30/11). Contexto: la Prórroga N.º
07/2025 venció el 30/11 y la Licitación Pública N.º 13/2025 que debía reemplazarla fue dejada sin efecto
(Decisorio N.º 1928) por un error en el pliego — por eso hace falta un circuito LC-01/03/12 nuevo, aparte del
alta de BPAP por CAByS de la entrada de arriba (son dos trámites distintos para el mismo servicio).
- Primero se armó a mano (con `python-docx`) el LC-01 y el LC-03 dentro de
  `nomencladorDb/formulariosOxigenoterapia/FORMULARIO LC 01 Y LC 03(1) (4).docx` (carpeta fuera de git,
  `.gitignore`), tomando como base el Pedido N.º 2149 y las Especificaciones Técnicas de la Dra. Branda. Quedó
  un bug al clonar filas de la tabla de ítems (arrastraba el «I» del molde: II, III, IIII…) — corregido
  limpiando el párrafo antes de poner el número romano — y faltaba un salto de página explícito antes del LC-03
  (si no, el LC-01 con 5 renglones en vez de 1 corre todo y el LC-03 queda cortado entre dos páginas).
- **Generador automático en `/neumo` (sitio público, no en /admin — decisión explícita de la usuaria)**: subís el
  Reporte de Pedido (.html) y te arma el LC-01 y el LC-03 en Word editable, listos para descargar por separado;
  un botón aparte, fijo, descarga el LC-12 (Nómina de oferentes) siempre en blanco — varía de una licitación a
  otra, se completa a mano. UI mínima a propósito (pedido explícito: "sumamente sencillo, extremadamente UI/UX,
  solo la info justa"): una zona de arrastrar/soltar, un botón «Generar», y los links de descarga aparecen
  después. Partes:
  - `app/services/formularios_oxigenoterapia.py`: parser del Reporte de Pedido (por estructura de tabla —
    negrita = etiqueta, celda de al lado = valor — no por clases CSS, para tolerar variaciones de export de un
    pedido a otro) + funciones `generar_lc01/lc03/lc12` que parten de las plantillas **vacías** guardadas en
    `app/recursos/archivos/formularios_lc/` (copiadas del `.docx` oficial antes de tocarlo) y solo completan
    datos, nunca el diseño.
  - Lo fijo del circuito (fundamento, características técnicas, geo-referencia, garantía) vive en
    `app/recursos/neumo_oxigenoterapia.json` → `lc03_generador`; lo que cambia en cada pedido (fecha, sector
    destino, renglones, total) sale del Reporte de Pedido subido.
  - Entre el POST que parsea el pedido y los GET que arman cada `.docx` se guarda el pedido parseado en la
    sesión Flask (los `Decimal` se convierten a string para que sea serializable).
  - Requiere `python-docx` (agregado a `requirements.txt`, no estaba antes).
  - 209 tests OK. Probado en local generando los 3 documentos a partir del Reporte de Pedido real; la descarga
    real en el navegador no se pudo verificar desde acá (la automatización de Chrome cancela descargas que
    dispara el agente) — falta que la usuaria confirme que los `.docx` abren bien en Word.
  - **Deployado**: commit `25d852b` pusheado a `main`, `git pull --ff-only` en el servidor, `python-docx` instalado
    en el venv del servidor (no estaba, lo requiere el generador), `systemctl restart timbo-capacitaciones`.
    Confirmado `https://timboheep.duckdns.org/neumo` responde 200 y se ve igual que en local.
  - **Parser probado con un segundo pedido completamente distinto** (N.º 1999, Bioingeniería/UTI, 3 renglones de
    brazales para monitor MINDRAY — nada que ver con oxigenoterapia): extrajo bien todos los campos
    (solicitante, sector, sector destino, responsable, comentarios, total, los 3 renglones), confirma que el
    parser no depende de nada específico de este circuito, solo de la estructura del Reporte de Pedido.
  - ~~Prueba temporal~~ — **sacada el 15/12**: los 2 pedidos quedaron solo en `tests/datos/` (los usa
    `test_formularios_lc.py`), ya no se publican. Era: 2 links "Pedido 2149 (Oxigenoterapia)" y "Pedido 1999 (Bioingeniería)"
    al pie de `/neumo` para descargar esos Reportes de Pedido de ejemplo y probar el generador sin tener que
    buscar los archivos — copias en `app/static/ejemplos/`. Son solo para la demo, no tienen datos personales
    (el 1999 es de un hospital real pero de 2016, sin paciente identificado), pero no deberían quedar para
    siempre: sacar el bloque de la plantilla y los 2 archivos cuando ya no hagan falta.

15/12 (tarde) — **deployado `9944c3d`** (batería 147/147, controles en verde; `/formularios` 200, las 2 páginas
borradas 404) y `marcar_altas_pedidas.py aplicar` **ya corrido en el servidor** (BPAP + Informática en «Alta
pedida»). Ojo: desde la PC «Administrador» no hay clave SSH autorizada; el deploy se hizo entrando con
contraseña (`ssh -p5440 root@…`, a mano) y corriendo adentro `git pull --ff-only` (como timbo-capacitaciones)
y `sh scripts/deploy_servidor.sh`.
- **`/formularios`** (sitio público): el mismo generador de `/neumo` para cualquier servicio. Del Reporte de
  Pedido completa fecha, sector, renglones, costo unitario y total; lo propio de cada licitación (características,
  modalidad, fundamento, unidad, «Utilización Prevista») queda en blanco para el Word. LC-03 «Área Solicitante» =
  el `sector` del pedido **tal cual** (pedido de la usuaria: en el 1999 es «Bioingeniería», sin el sector destino
  ni pasar a mayúscula inicial). `/neumo` sigue igual (sus datos fijos se pasan como `fijo`). Módulo renombrado a
  `app/services/formularios_lc.py`; los números romanos del LC-03 ya no cortan en X. Tests en
  `tests/test_formularios_lc.py`.
- **Borradas `/admin/diagnostico` y `/admin/comparar-manual`** (pedido de la usuaria), con sus plantillas y los
  lectores de archivos subidos de `control_altas`.
- **`scripts/marcar_altas_pedidas.py`** (idempotente; sin «aplicar» solo muestra): pasa a «Alta pedida» el BPAP
  (Oxígeno, OP 1091 Rg.1) y carga en `/admin/solicitudes-faltantes` la solicitud **Informática
  (SDO-202600469520)** con sus 5 artículos en «Alta pedida»: pedidos y aprobados por expediente oficial, todavía
  no en el Catálogo WEB. El control diario del catálogo (`buscar_altas`, estados «no_esta» + «pedido») los busca
  cada mañana entre los ítems nuevos y manda mail si aparecen. **16/12: Informática DADA DE ALTA** (mail del Dpto. de
  Innovación y Estandarización): 19.1.78.5, 19.1.79.4, 12.2.99.2, 19.1.25.92, 503.4.25.4, verificados en el Catálogo
  WEB y registrados con `scripts/registrar_altas_informatica.py` (local y servidor). Corrido en local (copia previa
  `instance/antes-marcar-altas-pedidas-20261215.sqlite3`). Ya corrido en el servidor (verificado el 16/12 noche: todo «ya estaba (pedido)»).

15/12 (tarde, pasado al repo el 16/12): **Intendencia (llave «in»), planilla de altas armada.** Sale de la revisión
final automática `control-altas-in.xlsx` (15/12 16:44, 100 artículos «para pedir el alta»), rechequeada contra el
Catálogo WEB del 15/12 17:13 (18.339 ítems): **65 no necesitan alta** (código existente + Especificación) y **35 se
cubren con 26 pedidos de alta**. Planilla: `timboDocumentacion/nomenclador/Intendencia_altas_15-12-2026.xlsx`
(RESUMEN, REVISAR ANTES DE ENVIAR, NO ES DE NUESTRO SERVICIO, GRILLA PARA CARGAR, USAR CÓDIGO EXISTENTE, LOS 100
ARTÍCULOS, PASO A PASO y las hojas originales). Se arma con `scripts/armar_altas_intendencia.py <catalogo.csv>
<salida.xlsx>` desde `control_altas_intendencia_15-12-2026.json` (las hojas del control); las decisiones están en
`USAR` y `ALTAS` del script. Muchas sugerencias automáticas estaban mal (lavandina → medicamento, machete → hojas
de bisturí, extintores → carro para matafuegos, etc.) y se corrigieron. **Pendiente antes de enviar**: 90
artículos quedaron «No es de nuestro servicio» sin que ningún otro servicio los tenga (muchos parecen de
Intendencia: papel higiénico, toallas, bolsas, pilas…) — confirmar con el servicio; y decidir si las recargas de
extintor las pide Intendencia o Mantenimiento. **Todavía no se pidió el alta** (no hay SDO ni está marcada en
`/admin/solicitudes-faltantes`).

## Punto de retoma anterior (14/12/2026)

14/12: **las 3 solicitudes del 03/12 (Lab Central 271, Biología Molecular 79, Microbiología 75 — 425
renglones) se verificaron de nuevo, esta vez bajando el Catálogo WEB real del día** (18.331 ítems) y cruzando
cada nombre: **los 425 están, con el nombre exacto, en `37.2.1 REACTIVOS P/LABORATORIO` (gasto 2.5.1.0/2.5.2.0)**
— confirma lo que ya se había visto el 10/12 y descarta que algo se haya caído o pasado a NO UTILIZAR en estos
4 días. Cargadas en **`/admin/solicitudes-faltantes`** (la tabla estaba vacía: nunca se había corrido
`cargar_solicitudes_faltantes.py` con el JSON del 09/12) como **«Dado de alta»**, con el código real asignado
por renglón. Local: `scripts/cargar_altas_lab_biomol_micro.py` + datos en
`timboDocumentacion/nomenclador/altas_lab_biomol_micro_14-12-2026.json` (autocontenido, no depende de los
Excel de Downloads), probado idempotente. **Corrido en el servidor (14/12): ya estaban.** El script detectó
que las 3 ya existían ahí —con catálogo «del 10/12/2026» y los 425 renglones ya en «Dado de alta»/«Ya está»—,
no documentado en su momento en esta bitácora; las salteó sin duplicar (así está pensado). O sea: el
seguimiento del servidor ya estaba resuelto desde el 10/12, y ahora el local quedó igual.

14/12 (mismo día): **Nomenclador de artículos (`equivalencias_articulos.csv`, 27.626 filas) re-cruzado contra
el Catálogo WEB de hoy** (la vez anterior fue el 16-17/11, casi un mes). Mismo método 100 % automático de
`scripts/matching_nomenclador_heep.py` (no se revisa fila por fila a esta escala, como ya aclara el propio
script), solo cambiando el catálogo de referencia a `nomencladorDb/Catalogo_WEB_al_14122026.csv` (la fuente
interna `totalarticulos (1).csv` no cambió). Resultado: **987→1.071 alta, 25.039→24.975 dudosa, 1.600→1.580
sin match** (264 pasaron de sin_match a dudosa, 58 de dudosa a alta; 233 bajaron de dudosa a sin_match —
artículos cuyo candidato de noviembre ya no está o cambió). Reimportado en local y verificado: pytest 208/208,
batería del chatbot 146/147 (la única falla —"cómo hago un pase en timbo" deriva a Compras Directas en vez de
Expedientes— ya estaba igual con el CSV viejo: no es una regresión de este cambio, es un empate de contenido
real entre dos lecciones legítimas que mencionan "pase"). Confirmado en `app/ui/routes.py` (`_buscar_en_otros_temas`,
con `con_nomenclador=False`): el Nomenclador explícitamente no entra en la comparación entre temas, así que estos
cambios no pueden afectar a qué tema deriva el chatbot. Commiteado, pusheado a `main` y **ya corrido en el
servidor (14/12)**: `importar_equivalencias.py` repobló las 27.626 filas; `/temas/timbo-compras/equivalencias`
está al día con el Catálogo WEB de hoy. No hizo falta migración ni reiniciar el servicio.

14/12 (más tarde, sin commit de contenido todavía — queda como pendiente a continuar):
**mail real de Secretaría Financiera/Compras del HEEP pidiendo los códigos del Nomenclador WEB
para el Servicio de Oxígeno**, porque la Orden de Provisión vigente (Prórroga de Licitación
Acelerada N° 07/2025, Ley 14.241, Decr. 219/24, prorrogada por Decr. 2962/24 y Ley 14.412, Expte.
30015) **venció el 30/11/2026** y en Compras todavía no entró nota/pedido/formularios para
renovarla. Si no hay código en el Nomenclador para algún renglón, piden que el servicio informe
cómo sigue la prestación con los proveedores de la prórroga. Adjuntaron de nuevo las 2 últimas
Órdenes de Provisión (período junio–noviembre 2026, ya vencido), que quedaron solo en
`C:\Users\bsolohaga\Downloads\` (no se suben al repo, no tienen dato personal pero no hace falta
versionar PDFs de proveedores):
- **OP 1090/2026 — Air Liquide Argentina S.A.**: Rg.4 alquiler mensual de concentrador de oxígeno
  (0,25 a 5 l/min, vaso humidificador y descartables, tubo de 6 m³ de respaldo por corte de luz,
  caudalímetro, tubo para transporte); Rg.5 alquiler mensual de tanque madre de oxígeno líquido de
  32 l/min + mochila portátil de oxígeno líquido (0,5 a 1,2 l/min, vaso humidificador, caudalímetro
  0,25 a 7 l/min, material descartable).
- **OP 1091/2026 — Praxair Argentina S.R.L.**: Rg.1 alquiler mensual de sistema respiratorio BPAP
  (máscara, tubuladura, descartables); Rg.2 ídem CPAP; Rg.3 alquiler mensual de tubo de oxígeno
  gaseoso de 6 m³ con sistema regulador y caudalímetro 0-15 l/min, vaso humidificador y descartable.

**Pendiente para la próxima sesión (en cualquier PC): buscar estos 5 ítems contra
`nomencladorDb/Catalogo_WEB_al_14122026.csv`** (método ya probado: `scripts/matching_nomenclador_heep.py`
o búsqueda manual si no calzan con el genérico). Ojo: esto es un **servicio** (alquiler + prestación
domiciliaria), no un medicamento/insumo de farmacia — Farmacia ya avisó de palabra que acá NO
interviene la Red Provincial de Farmacia (SUFYD) — así que el rubro esperable es más parecido al de
«ALQUILER DE SOFTWARE, SOPORTE Y SUSCRIPCIÓN» (503.x, ver ejemplo del 10/12 con CM Digital) que al
37/38 de reactivos. Nada cargado ni confirmado todavía, es solo el pedido recibido hoy.

**Búsqueda hecha (14/12, PC Administrador) — PROPUESTA, sin confirmar.** Se buscó en
`D:\Bere\Downloads\Catalogo_WEB_al_09122026.csv` (el del 14/12 está solo en la otra PC: repetir allá
antes de mandar). El rubro correcto NO es 503 sino **501.2 ALQUILER DE MAQUINARIAS Y EQUIPOS**
(objeto 3.2.x); los 38.1.x/42.1.x que existen son de **compra** (objeto 4.3.3.0 / 2.5.1.0), no sirven
para un alquiler. Los artículos internos del HEEP ya existen (bodega AUDITORIA, de la OP anterior) y el
matching automático les puso códigos equivocados (503.4.25.2 = abono de software, etc.):

| Renglón | Art. interno HEEP | Código propuesto | Calce |
|---|---|---|---|
| OP1091 Rg.3 tubo O2 6 m³ | 22154 ALQMENTUBOXI | 501.2.28.1 ALQUILER TUBO DE OXIGENO | exacto |
| OP1091 Rg.2 CPAP | 22016 CPAP2 | 501.2.35.1 CUOTA ALQUILER EQUIPO HUMIDIFICADOR CPAP | bueno (cód. ext. 3055) |
| OP1090 Rg.5 tanque madre + mochila O2 líquido | 22156 ALQMENTANQMOCH | 501.2.28.1 + Especificación | aproximado |
| OP1090 Rg.4 concentrador + tubo respaldo | 22155 ALQMENTANQUEMADRE (¡nombre de código cruzado!) | sin alquiler específico → 501.2.28.1 + Especificación, o pedir alta | falta |
| OP1091 Rg.1 BPAP | 22017 BPAP2 | sin alquiler de BPAP (501.2.36.1 es alto flujo, otra cosa) → pedir alta | falta |

Para pedir alta: «ALQUILER DE CONCENTRADOR DE OXIGENO» y «ALQUILER DE EQUIPO BPAP» en 501.2, a
nomencladorms@santafe.gov.ar. Falta que la usuaria decida si Rg.4/Rg.5 van con el genérico 501.2.28.1.

## Punto de retoma anterior (11/12/2026)

11/12: **deployado `70c7e21`** (servidor y `main` al día, batería 147/147, controles en verde). Cierra el
pendiente de "acortar las lecciones más largas": el plegado de "Más información" (`96d436a`, 10/12) solo
funcionaba en lecciones con pasos (pliega todo lo que viene después del último paso). Las lecciones sin pasos
—son explicación + fuentes, no un paso a paso— se quedaban sin plegar nada. Se extendió la misma lógica en
`templates/tutorial.html`: si no hay bloques `step`, pliega desde el primer `video`/`pdf` (ahí termina la
explicación y empieza la referencia). Afectó 3 lecciones de TIMBÓ Compras: `fuentes-oficiales` (24 bloques →
quedan 2 visibles), `requisitos` (13 → 9) e `impugnaciones` (8 → 6). `pliego-modelo` (8 bloques, todos
diagramas/tablas reales, sin video ni PDF) queda igual a propósito: no hay nada de referencia para esconder.
Probado visualmente en local (las 4 lecciones + `hacer-una-compra` como control de que no se rompió el caso
con pasos) y con la batería completa (208/208) antes de subir.

11/12 (más tarde, sin deployar — es solo una planilla, no toca código): armada
`timboDocumentacion/nomenclador/Solicitud_Articulos_Faltantes_AnatPatologica_HEEP_11-12-2026.xlsx` con los 19
artículos de Anatomía Patológica (mismo método que Lab Central/Biología Molecular/Microbiología: planilla modelo,
art_desc vacía). Clasificación cruzada contra el Catálogo WEB del 11/12 (bajado fresco por la usuaria,
18.358 ítems) artículo por artículo, no por el genérico `37.2.1` de entrada. 16 de 19 con categoría específica
encontrada (no genérica): Portaobjetos borde esmerilado → **38.4.60 PORTAOBJETOS**; Adhesivo uso histológico →
**37.2.227 BIND SILANE**; Histodecal Nitric/Extra → **37.2.464 DECALINAC PA**; Deshidratante 100° → **37.2.13
ALCOHOL ETILICO** (100% = absoluto, no el "Deshidratante 90°/60°" de otro elemento: es la misma familia que ya
tiene ítems por el 96°/70°/absoluto); Histokit Grocott/Tricrómica de Masson/Reticulina y Coloración de PAS →
**38.4.230 SET DE COLORACION PARA TEJIDOS** (existe esa categoría puntual, mejor que el genérico de reactivos);
Pathobox rack contenedor → **37.2.424 GRILLAS O CASSETTES**. Quedaron 3 sin match real; la usuaria le consultó a
Cin (Anatomía Patológica) por WhatsApp el mismo 11/12 y las 3 se resolvieron (2 confirmadas, 1 a criterio):
- **Navajas descartables S-35**: Cin confirmó que pueden estar como "hojas descartables" — en el catálogo existe
  `38.6.14 HOJAS DE BISTURI` (ítems por número: 15, 24, 11, 20, 21, 22, 23), mismo tipo de insumo, sin el modelo
  S-35. Actualizado en la planilla: especie 38 / familia 6 / elemento 14, gasto `2.9.5.0`.
- **Parafina Histoplast Wax**: Cin confirmó que NO está con otro nombre. Queda en el genérico
  `37.2.1 REACTIVOS P/LABORATORIO` — ya no es una suposición sin chequear, es la mejor opción confirmada.
- **Pathobox caja de archivo (400 tacos/1760 vidrios)**: ni Cin lo pudo definir ("son cajas bastante específicas,
  según el tamaño de tacos o vidrios"). **Resuelto después por Alfredo Marinelli** (Informática, el referente al
  que Anatomía Patológica derivó la consulta): mandó una captura del Catálogo WEB mostrando que ambos Pathobox
  (rack y caja de archivo) van juntos en `37.2.424 GRILLAS O CASSETTES` — se cambió de `38.4.69` a ese elemento.
Repasada la planilla completa uno por uno con la usuaria (las 19 filas, con la razón de cada clasificación);
Giemsa se dejó a propósito en el genérico `37.2.1` (la pidió como "solución", no como kit, a diferencia de los
4 Histokit/PAS que sí son `38.4.230 SET DE COLORACION PARA TEJIDOS`). Formato prolijo aplicado (fuente más grande,
columnas anchas, encabezado fijo) en la copia del escritorio. **Lista para enviar.**

11/12 (más tarde): sumada la situación `articulo-generico-con-especificacion` a TIMBÓ Compras (`pedir-alta-articulo`,
28 situaciones ahora) a partir de una consulta real de Intendencia por WhatsApp: el formulario de TIMBÓ tiene
"Detalle" (el ítem del Nomenclador) y "Especificación" como campos separados por renglón — confirmado en el
paso 3 del tutorial `generar-formulario-cd01` ("Cantidad, Detalle, Especificación y Costo Estimado"). Conviene
dejar artículos genéricos en el Nomenclador (ej. "HILO DE ALGODÓN") y usar "Especificación" para lo que cambia
por pedido (color, etc.), en vez de pedir el alta de una variante por cada una. Reimportado (los 5 importadores)
y batería 147/147 antes de subir.

## Punto de retoma anterior (10/12/2026)

10/12 (noche, sin commit — es solo research, no tocó código ni contenido): consulta sobre 19 artículos de
**Anatomía Patológica/Histología** (reactivos e insumos: Giemsa, Fijador de Bouin, Histokit Grocott/Tricrómica de
Masson/Reticulina, Parafina Histoplast Wax, Histodecal Nitric/Extra, Deshidratante 100°, Portaobjetos borde
esmerilado 7102/7105, Navajas descartables S-35, Pathobox, Cloruro de oro, Coloración de PAS, Adhesivo uso
histológico, Tinta marcadora quirúrgica, Limpiador de parafina R-Wax). **Clasificación: son "medicamentos y
productos médicos" (rubro 37 reactivos / rubro 38 equipos-insumos de laboratorio), NO "artículos normales"** —
confirmado cruzando contra el Catálogo WEB real (items análogos ya existentes: "DESHIDRATANTE 90°/60° USO
HISTOLOGICO" y "BIOCLEAR ACLARANTE USO HISTOLOGICO" en 37.2; "PORTAOBJETOS" en 38.4). Van por el mismo circuito que
los reactivos de Laboratorio/Microbiología/Biología Molecular: planilla modelo → visado en Informática.
**Catálogo bajado fresco ese día para el cruce** (no es el de `instance/catalogo/`, que estaba del 09/12): de los 19,
**13 no tienen NADA parecido en el catálogo** (Navajas S-35, Parafina Histoplast Wax, Histokit Hongos Grocott, Tinta
marcadora quirúrgica, Giemsa, Pathobox rack y caja, Fijador de Bouin, Adhesivo uso histológico, Coloración de PAS,
Cloruro de oro, Limpiador de parafina R-Wax, Histokit Tricrómica de Masson, Histokit Reticulina) — van a necesitar
alta. Los otros 3 tienen un genérico parecido pero no exacto, a confirmar si alcanza o hace falta pedir aparte:
Deshidratante (existe en 90°/60°, no "100°"), Portaobjetos (existe genérico, no dice "borde esmerilado"), Histodecal
(existe "DECALINAC PA" 37.2.464.1, nombre distinto, a confirmar si es el mismo producto). Sin avanzar más: falta que
la usuaria diga si sigue con esto (armar la planilla modelo como se hizo con Lab Central/Biología Molecular/
Microbiología) o es de otro servicio que todavía no se sumó al circuito.
Revisado de nuevo el 10/12 contra el Catálogo WEB de ese día (18.358 ítems) con la planilla del servicio
(`D:\Bere\Downloads\ARTICULOS PARA AGREGAR A COMPRAS TIMBO.xlsx`, 19 renglones, sin códigos): ninguno está tal cual.
Parecidos a confirmar con el servicio: Portaobjetos (38.4.60.1), Deshidratante 100° vs ALCOHOL ETILICO ABSOLUTO
(37.2.13.2), Histodecal vs DECALINAC PA (37.2.464.1), Adhesivo histológico vs BIND SILANE (37.2.227.1), Pathobox vs
CAJA PARA PORTAOBJETO (38.4.69.1) / CAJA DE PLASTICO PARA PORTAOBJETOS (37.2.1.398).

10/12 (noche, deployado `619f0dd`): **revisión UX integral, etapas 1-3.** Portada de cada sistema = **Guía rápida**
(`tema_inicio.html`: resumen y «Para:» de cada categoría + «Ver cómo se hace» con el comienzo de cada lección,
`en_corto()` en `ui/routes.py`; orden hospital-primero en `app/recursos/guia_rapida.json`, que también ordena «Quiero
hacer…»). **Capacitación** aparte en `/temas/<tema>/capacitacion` (15 minutos, lecciones, progreso, documentación,
Timbó paso a paso). Menú lateral en 3 grupos. Recursos en «día a día / entender / profundizar». ~~Pendiente: acortar
las lecciones más largas~~ — resuelto el 11/12 (ver punto de retoma de arriba). Sigue pendiente decidir la fecha
«Revisado con la normativa oficial al 16/11/2026».

10/12 (noche): sección nueva **/novedades «Novedades de TIMBÓ»** (`app/recursos/novedades.json`; menú del portal y
aviso en el inicio hasta `destacar_hasta`). Primera: mantenimiento 14 y 16/12 (DOC-2026-00326320-APPSF-PE#MGeIP; el PDF
tiene marca de agua con CUIL: NO se publica, solo el texto). **Después del 16/12, revisar en TIMBÓ la mejora de precios
nueva (una sola solicitud por proceso) y copiar pliego, y actualizar las lecciones del Evaluador.** Lección
`pedir-alta-articulo` corregida: art_desc = descripción (no código interno), ítem específico vacío; captura del
ejemplo de la reunión del 01/12. Planillas de Anatomía Patológica en D:\Bere\Downloads (12 a pedir en 37.2.1,
7 a confirmar con el servicio). Servidor: las 425 altas marcadas en /admin/solicitudes-faltantes (copia previa en
copias/antes_marcar_altas_20261210.sqlite3).

10/12 (tarde): **las 3 solicitudes del 03/12 ya están dadas de alta en el Catálogo WEB.** El catálogo del 10/12
(18.326 ítems) suma 425 ítems nuevos, todos en 37.2.1 REACTIVOS P/LABORATORIO (2.5.1.0), uno por cada renglón de
Lab Central (271), Biología Molecular (79) y Microbiología (75), con el mismo nombre. Se cargaron también los
renglones que ya existían o tenían genérico (73 + 86), así que esos quedaron con 2 códigos. Detalle renglón por
renglón en `D:\Bere\Downloads\Altas_Catalogo_Lab_BioMol_Micro_10-12-2026.xlsx`. Falta actualizar el seguimiento en
/admin/solicitudes-faltantes del servidor (no se tocó).

10/12: repaso de pendientes viejos con la usuaria, uno por uno (sin commit de contenido, solo 2 cambios de código):
- **Circuito de validación interna definido** (ver la sección del Nomenclador más abajo, reunión del 01/12): medicamentos
  y productos médicos (incluye reactivos de Laboratorio/Microbiología/Biología Molecular) se completan en la planilla
  modelo y se **visan en Informática**, no en Bioquímica. Habilita a visar las 3 solicitudes del 03/12.
- **Mail si falla el catálogo + control manual semanal, implementados** en `scripts/actualizar_catalogo.py`:
  `avisar_falla()` manda un mail si la corrida diaria termina en `error` o `alerta`; `avisar_resumen_semanal()` manda,
  todos los lunes, lo acumulado de los últimos 7 días (nuevos/quitados/cambiados/NO UTILIZAR + artículos a revisar de
  nuevo) para el control manual. Misma infraestructura de mail que las consultas (`app/services/notificaciones.py`).
  Probado aislado (base en memoria, sin tocar `instance/`) y batería completa 206/206. Sin deployar todavía.
- Quedan pendientes, esperando a alguien (no son de código): los 5 artículos de Farmacia (punto de retoma anterior),
  «Adjudicar»/«dejar sin efecto» ¿Gestor o Supervisor? (solo se resuelve viéndolo en TIMBÓ), ítem 60 de Biología
  Molecular (¿BCRA o BRCA?), y 10 términos del Diccionario sin fuente oficial.
- **Ya no es un pendiente** (estaba en el `CLAUDE.md` con una cifra vieja del 30/11): las «68 lecciones en revisión
  general» — el inventario real (`app/recursos/inventario.json`) muestra 93 verificadas y solo 2 parciales (la de
  Adjudicar y `mihospital/roles-y-permisos`, sin manual oficial completo). Para saber qué falta verificar, mirar
  siempre ese archivo, no una cifra vieja de una nota de avance.
- **Diccionario: cerrado el pendiente de los términos sin fuente** (sin commitear hasta confirmar batería). Eran
  solo 2, no 10 (la cifra vieja estaba desactualizada): `SIPREC` se sacó del glosario de Expedientes (es un trámite
  real pero de otro ámbito, no del hospital). `Decisorio preventivo` (Compras) se renombró a **`Afectación
  preventiva`** y pasó a `verificado: true`, citando la Ley 12.510 art. 82 inc. 3 (bajado el PDF oficial y leído
  directo: "la afectación preventiva del crédito presupuestario") y la Circ. UG TIMBÓ 9/2026 — mismo criterio que ya
  usaba la lección `circuito-decisorio`. Reimportado en local sin errores.
- **SDO-202600431824 (alta CAByS de 5 artículos de Informática) fue RECHAZADO por Carolina el 10/12**: estaba mal
  armado — Carolina había quedado puesta como **Firmante** en vez de como **Destinataria** (por eso quedó 16 días
  sin firmar: no le correspondía firmarlo a ella). Según la guía oficial: Destinatario = Carolina Retamar y/o
  Maximiliano Sodero; Firma conjunta = el responsable del área en el HEEP (no está definido quién es — ver
  `timboDocumentacion/NOMENCLADOR_INVESTIGACION.md`, pregunta abierta sin responder: "¿Quién es el 'responsable del
  área' que firma el CAByS en el hospital? → Dirección del hospital"). Un documento "Rechazado" en TIMBÓ queda
  **cerrado para siempre** (sin Editar/Continuar, confirmado mirando los 4 menús de esa fila): no se puede retomar,
  hay que cargar uno nuevo.
  **Documento nuevo: `SDO-202600469520`, ya ENVIADO A FIRMAR (10/12, estado "Firmar Documento Oficial")**, mismos 5
  artículos (fuente ATX 19024, combo actualización 19681, conector VGA-HDMI 18649, PC MINI 21428, Servicio Mensual CM
  Digital 22285, mismos rubros/objeto del gasto que la vez pasada). Armado completo y correcto: Destinatarios =
  Carolina Analia Milagros Retamar + Maximiliano Sodero; **Firma conjunta = Vanesa Seguezzo** (CUIL 27307574603,
  Secretaría Financiera / Compras - Hospital Escuela "Eva Perón" — la usuaria confirmó que es el responsable del área
  correcto, cierra la pregunta abierta de `NOMENCLADOR_INVESTIGACION.md`). El propio formulario de TIMBÓ trae una nota
  "Atención" que confirma el armado: "Este documento debe ser firmado por el responsable del área" + "En Destinatario
  seleccionar a Carolina Analia Milagros Retamar". **Queda esperando que Vanesa lo firme** — avisar si pasan varios
  días sin novedad, igual que pasó con el SDO rechazado.
  Ojo para la próxima vez que se arme un CAByS: en medio de esto se cortó la sesión de TIMBÓ una vez (volvió a la
  pantalla de login de ID Ciudadana) y se perdió una selección de destinatario que hubo que volver a cargar — siempre
  reconfirmar qué quedó guardado después de un corte de sesión, antes de seguir.
  **Jurisdicción solicitante confirmada en el PDF real: "Hospital Escuela Eva Perón"** — así se expande la sigla HEEP.

## Punto de retoma anterior (09/12/2026)

09/12 (noche): **/admin/solicitudes-faltantes** (trazabilidad de las planillas de faltantes por mail, rubros 37/38).
Modelos `SolicitudFaltantes`/`ItemSolicitudFaltante`/`EventoSolicitudFaltante` (migración `b9e4f1a7c3d2`), historial
que no se borra, Excel claro para el servicio (todas o una), «Planilla para enviar» (formato modelo, solo «No está» sin
repetidos), «Rechequear», carga de planillas nuevas (lector xlsx propio en `services/xlsx.leer`, sin openpyxl: no está
en el servidor). `actualizar_catalogo.py` ahora busca entre los ítems NUEVOS del día los renglones que esperan el alta,
los pasa a «Revisar» y manda mail. Las 3 planillas del 03/12 (LC 271, BM 79, Micro 75) revisadas a mano contra el
Catálogo WEB del 09/12 (idéntico al CSV que bajó la usuaria): veredicto por renglón en
`timboDocumentacion/nomenclador/solicitudes_faltantes_03-12-2026.json`, se carga con
`scripts/cargar_solicitudes_faltantes.py <json>` (idempotente). Resultado: 73 ya están, 86 genérico, 66 revisar, 200 no
están; **ninguna alta hecha todavía** (de los 108 ítems nuevos desde el 24/11, ninguno es de laboratorio). Criterio:
«genérico» = ítem sin técnica/clase/medida que cubre el pedido (regla de usar genéricos). UI: menos texto en inicio y
Nomenclador, sacada la tarjeta «Se pidieron para cargar», tarjeta Servicios alineada, capa «Pulido UI 12/2026» al
final de styles.css. La usuaria pide **respuestas e interfaz con solo lo justo y necesario**.

09/12: a pedido de la usuaria, el mail **nomencladorms@santafe.gov.ar** del 07/12 (ver abajo) ya no aparece en
ningún lado de la interfaz, ni siquiera logueada como admin (un primer intento lo mostraba solo con sesión de
admin vía `es_admin`/`sesion_admin_activa()`, pero la usuaria lo vio en su propia sesión admin y pidió sacarlo
del todo). En `equivalencias.html`, `content_timbo_compras.json` (lección `pedir-alta-articulo`, cuadro, quiz,
situación `reactivos-protesis-alta-articulo`) e `importar_faq_chats.py` el texto quedó fijo: "comunicate /
se coordina con Informática para que la gestione" (no Administración: lo pidió así explícitamente). El mail real
sigue en este archivo (línea de abajo) para cuando Informática tenga que mandarlo a mano. La tarjeta "📨 ¿No
encontrás un artículo?" de la página del Nomenclador pasó a colapsable (`<details class="situation-card">`,
mismo patrón que "Tengo un problema"): solo título + flecha, el resto adentro. Reimportado y corrido en local
antes de cada deploy (198 tests, batería 147/147 las dos veces). También: catálogo web actualizado a mano
(`actualizar_catalogo.py`), 17.900 ítems, 108 nuevos, 39 artículos afectados.
**Importante para la próxima sesión**: la clave SSH del deploy (`~/.ssh/timboheep_ed25519` según el comentario de
`deploy_servidor.sh`) no está en `C:\Users\bsolohaga\.ssh\` de esta PC — pero `ssh -p5440 root@138.36.238.175`
SIN `-i` igual entra sin pedir contraseña (hay otra clave default ahí, probablemente `id_ed25519`, autorizada en
el servidor). El deploy se corrió dos veces desde esta PC con `tr -d '\r' < centroAprendizaje/scripts/deploy_servidor.sh | ssh -p5440 root@138.36.238.175 'sh -s'` (sin `-i`), ambas con los 7 pasos en verde.
Catálogo web: además del cron de las 6 de la mañana, se corrió a mano directo en el servidor (`ssh ... "cd
/var/www/timbo-capacitaciones/centroAprendizaje && sudo -u timbo-capacitaciones -H .venv/bin/python
scripts/actualizar_catalogo.py"`): 09/12 12:17 (hora que muestra el sitio), 17.900 ítems, 0 nuevos/quitados/cambiados
desde la mañana, 39 artículos afectados (ver abajo), 3.353 respuestas.

**Pendiente de la usuaria (09/12): 5 artículos de Farmacia por WhatsApp**, buscados contra el Catálogo WEB (no
cargados en ningún lado, solo research, sin tocar `/revision/` de Farmacia): L30 Fórmula Infatrini 400g →
`37.16.896.1` (dudosa: la ficha dice "isocalórica", el catálogo "hipercalórica", probablemente error de tipeo
interno); L6 Leche fluida prematuros x 70ml → `37.16.894.1` (dudosa: el catálogo solo tiene la de 250ml); L27
Pepti Syneo (hidrolizado extenso, CON lactosa) → **sin match limpio**, los 2 candidatos contradicen algo
(`37.16.893.1` es parcial no extenso, `37.16.900.7` es extenso pero dice SIN lactosa) — probablemente haya que
pedir el alta; L16/1 Neocate Syneo 400g → `37.16.891.1` (mayores de 12 meses) o `.2` (menores de 12 meses),
**falta que la usuaria diga la franja etaria** para elegir; V6234 Suplemento proteico sobres x 1g tipo Nutrilon
→ `37.16.572.3` FORTIFICADOR DE LECHE MATERNA SOBRES X 1G (match fuerte). Nada de esto se cargó al nomenclador
todavía, quedó solo como respuesta en el chat.

07/12: lo del 06/12 quedó deployado (`4e78779`, migración `d6d2aadf50e3` aplicada en el servidor, batería 147/147).
Después, por indicación de la usuaria: **medicamentos y productos médicos** (rubros 37/38, incluidos reactivos y
prótesis) se piden cargando la planilla modelo (`static/descargas/modelo_solicitud_articulos_faltantes_nomenclador.xlsx`,
idéntica a la que ella pasó) y mandándola por mail a **nomencladorms@santafe.gov.ar**; lo demás, formulario CAByS.
Cambiado en la página del Nomenclador, la lección `pedir-alta-articulo` (cuadro, quiz) y 2 situaciones. La guía
oficial de 4 pasos y la reunión del 01/12 decían «por el Servicio de Farmacia»; la Biblioteca sigue describiendo esos
documentos tal cual. Con esto queda resuelto el pendiente del circuito de reactivos/prótesis.

06/12 (rama `nomenclador-capacitacion`): «terminar todo».
- **Videos:** el control mensual no miraba la pestaña de transmisiones en vivo: había 20 videos de TIMBÓ sin leer.
  Leídos todos (lista y descartados en FAQ_SOPORTE_TIMBO.md 4.2). `revisar_fuentes.py` ahora mira /streams, /shorts y
  3 listas más: da «Todo revisado». YouTube: si `web_embedded` da «Only images are available», usar `player_client=ios`.
- **Contenido nuevo:** lección `mesa-de-entradas-presentaciones` (guía de Mesas de entrada, SGP 11/2026);
  `publicar-en-portal` ampliada con la capacitación de la Cartelera (SCyGB) + Res. SCyGB 081/25 (vía Circ. SCyGB
  04/2025); `pedir-alta-articulo` rehecha con la **reunión del 01/12** (SCyGB + Sectorial de Salud; video en el Drive de
  la usuaria, transcripto con faster-whisper «small» int8 en esta PC: anda, ~15 s por minuto; resumen en
  `timboDocumentacion/nomenclador/REUNION_NOMENCLADOR_01-12-2026.md`); ~32 situaciones nuevas con su fuente.
- **Chat «Compras H E Eva Perón»** (export hasta el 03/12, copia en `historialWp/`): lo que responde la referente de
  implementación de TIMBÓ cuenta como confirmado (pedido de la usuaria). Pasaron a `verificado: True` en
  `importar_faq_chats.py` y hay 4 nuevas; 3 quedaron sin respuesta (solo /admin).
- **Lecciones:** verificadas `gestor-mientras-esta-publicado`, `firmador-digital-web`, `documento-importado-y-embebidos`
  y `hacer-tramite-como-ciudadano` (con correcciones, ver VERIFICACION_LECCIONES.md 06/12). Quedan parciales solo
  `gestor-adjudicar` (contradicción de roles) y `mihospital/roles-y-permisos`.
- Base local: migración `d6d2aadf50e3` aplicada (copia `instance/antes-de-reimportar-20261206.sqlite3`). 198 tests,
  batería 147/147. El venv del proyecto está en `D:\Bere\GIT\GIT-HEEP\.venv` (no en centroAprendizaje).
- **Falta (necesita personas):** «Adjudicar» y «dejar sin efecto» ¿Gestor o Supervisor? (mirarlo en TIMBÓ); oferta
  presentada después de la apertura y pagaré físico (preguntar en el grupo); `art_desc` de las planillas de Laboratorio, Biología
  Molecular y Microbiología (código interno del hospital) y el ítem 60 «BCRA/BRCA» de Biología Molecular.

## Punto de retoma anterior (29/11/2026)

Estado (29/11): main deployado en ea2bc96 (auditoría del 28/11 y lecciones en pasos con capturas de los videos
oficiales; método en `scripts/capturas/LEEME.md`, cambios anotados en `timboDocumentacion/VERIFICACION_LECCIONES.md`).
Todas las lecciones con video propio tienen capturas, incluida «Buscar un expediente» (de la capacitación larga).
Control mensual de videos nuevos: `python scripts/revisar_fuentes.py` (hoy: todo revisado). Batería del chatbot:
140 preguntas. Simulador: ejercicio 7 con el expediente por dentro (desde videos oficiales), deployado. Lecciones sin video oficial (p. ej. vincular y fusionar) siguen sin capturas. Pendientes que necesitan a la usuaria:
«Adjudicar» ¿Gestor o Supervisor? (mirarlo en TIMBÓ con un proceso preadjudicado) y el material del admin.

30/11 (sin deployar): revisión de pendientes viejos. Base local reimportada (batería 140/140, tests 194/194).
Ya estaban hechos y el CLAUDE.md seguía como pendientes: el art. 116 de la Ley 12.510 (biblioteca: arts. 114 a 126
leídos) y el inventario y la trazabilidad (`/admin/inventario`, con fuente oficial por fila y exportación). También las 4
páginas del 15/11 (sistemas, roles, explicame, evaluación final), que se revisaron con capturas y están bien. Hecho hoy: textos «pendiente de leer» en algoritmo y
capacitación, cambiados por Disp. 282/16 y Dec. 652/2020; 4 videos de Timbó Rendiciones leídos (coinciden con la
lección); Res. 211/2018 (Convenio Marco) con los flujogramas de los Anexos I y II en la biblioteca y en el
algoritmo. Lo que queda del inventario: 57 términos del Diccionario sin fuente, 68 lecciones con «revisión general»,
y URC/Convenio Marco en TIMBÓ (consultas a la SCyGB/UG). Lo de personas: ver «Pendientes (actualizado 2026-11-14)».
Más tarde (30/11, commits 04ca278 y siguiente): inventario al día con lo verificado el 27-29/11 (lecciones ok: 48 de 96),
45 términos del Diccionario verificados (quedan 10 sin fuente), lecciones de firma, roles y AAR cotejadas y corregidas;
detalle en VERIFICACION_LECCIONES.md (30/11). Textos oficiales: se bajan de las URL de biblioteca.json y se pasan con
`pdftotext -enc UTF-8`. YouTube corta los subtítulos después de ~15 videos seguidos: bajar de a pocos. Falta: 22
lecciones de miHospital y ~24 de Expedientes en «revisión general».
Fuente clave para Expedientes: las guías del curso «Timbó paso a paso» en app/static/docs/timbo-paso-a-paso/ (pasar
con pdftotext). Al 30/11 noche: 82 lecciones verificadas, 11 parciales, 3 en revisión (las de Expedientes que dependen de videos:
firmador-digital-web, documento-importado-y-embebidos, hacer-tramite-como-ciudadano). miHospital: cotejada contra su
manual relevado (no hay manual oficial publicado).
01/12: las 8 parciales de Expedientes pasaron a verificadas (frases sin fuente sacadas o repuestas con el curso «Timbó paso
a paso»: Módulos 2 y 3 y evaluación) y 3 términos más al Diccionario (Acreditación de representación, Siglas, IUP).
Quedan: 90 verificadas, 3 parciales (gestor-mientras-esta-publicado y gestor-adjudicar, que dependen del video, y
mihospital/roles-y-permisos), 3 en revisión; sin fuente en el Diccionario: Decisorio preventivo y definitivo, SIPREC.
Detalle en VERIFICACION_LECCIONES.md (01/12).

02/12 (sin deployar, sin commit): cerrada la grieta del glosario por tema (ver VERIFICACION_LECCIONES.md 02/12):
campo `verificado` en `EntradaGlosario` + migración `d6d2aadf50e3`, 3 términos ocultados del buscador/chatbot
(Decisorio preventivo, Decisorio definitivo, SIPREC) y corregido «AAR» que tenía una frase ya descartada. 198 tests,
140/140 batería. Guía oficial del CABYS (Procedimiento Digital de Catalogación, solicitud de artículos faltantes al
Nomenclador) sumada a la Biblioteca y a la página pública de Equivalencias de cada tema (tarjeta «📨 ¿No encontrás un
artículo?», con la guía y la planilla modelo para descargar desde `static/descargas/`). Planilla de 271 artículos de
Laboratorio (LC HEEP, expediente FORM-2026-00140797, solo medicamentos y productos médicos) pasada al formato de
la planilla modelo: `timboDocumentacion/nomenclador/Solicitud_Articulos_Faltantes_LC-HEEP_03-12-2026.xlsx` (columna
`art_desc` vacía: falta el código interno del hospital). Pendiente: transcribir y volcar al Centro la reunión del
01/12 sobre el proceso de incorporación al Nomenclador (75 min, audio en
`%TEMP%\claude\video_nomenclador\`, reunión con Carolina — no es un tutorial de pantalla).
03/12: reimportada la misma lista desde el Google Sheet fuente (mismas 271 filas) y corregidos 2 errores de tipeo
del sheet original: fila 1 tenía el texto del encabezado pegado al nombre («ítem específico 17-OH PROGESTERONA...»)
y la fila 156 (FACTOR V COAGULOMETRICO 2) tenía Inciso en 0 en vez de 2 (las otras 270 filas usan 2.5.1.0). Archivo
viejo del 16/11 reemplazado por el del 03/12 (mismo contenido + estas 2 correcciones).
03/12 (misma tanda): 2 solicitudes más de otros servicios, mismo método (Google Sheet del servicio → formato de la
planilla modelo, validación fila por fila: encabezados, especie/familia/elemento consistentes, sin huecos ni
duplicados, clasificador único, art_desc vacía) — **solo locales, NO en el repo**: Biología Molecular (expediente
FORM-2026-00140789, 79 filas de reactivos de PCR, sin errores en el sheet de origen — ítem N° 60 «qPCR BCRA 1/2» a
confirmar con el servicio, puede ser «BRCA 1/2») y Microbiología (expediente FORM-2026-00141635, 75 filas de medios
de cultivo, 1 corrección: fila 24 «BLISTER IMIPENEM 10 UG» tenía la Partida Subparcial como la letra «O» en vez del
número 0). Las 3 solicitudes del día (Lab Central, Biología Molecular, Microbiología) están en
`C:\Users\bsolohaga\Downloads\enviarTimbo\` con el nombre de cada servicio; de esas, solo la de Lab Central también
quedó en el repo (ver arriba).
03/12: transcripta la reunión del 01/12 con Carolina (75 min, audio en `%TEMP%\claude\video_nomenclador\completo.wav`,
con faster-whisper modelo "small" porque no había whisper.cpp instalado en esta PC). Texto completo en
`timboDocumentacion/transcripciones/reunion_nomenclador_01-12-2026.txt` (gitignored, nombra participantes).
Confirma varias cosas del método que venimos usando: el Excel de carga masiva (10-15+ artículos) lleva exactamente
las columnas de la planilla modelo (especie, familia, elemento, ítem específico en blanco, objeto del gasto) más
una columna de «código externo» que **solo se completa para artículos de Farmacia bajados de SUFYD** — para
Laboratorio/Microbiología/Biología Molecular NO corresponde completarla (confirma que dejar `art_desc` vacía en
esas 3 solicitudes está bien); mayúsculas sí importan, tildes no rompen nada; nace de la Resolución 2/92 (2020) de
la Subsecretaría (a confirmar el número exacto, se escuchó poco claro).

**Circuito de validación interna, definido (10/12):** medicamentos y productos médicos (incluye los reactivos de
Laboratorio, Microbiología y Biología Molecular) se completan en la planilla modelo
(`Modelo_Solic_Artículos_Faltantes_Nomenclador.xlsx`) y después **se visan en Informática** antes de mandarse
(no interviene Bioquímica, como se especulaba el 01/12). Con esto quedan habilitadas para visarse las 3
solicitudes del 03/12 (Lab Central, Biología Molecular, Microbiología).

Estado anterior (27/11, ya superado: Licencias de personal es pública desde 766d2e0): pendiente de
deploy: «Licencias de personal» pasada a SOLO /admin (`/admin/capacitacion/licencias-de-personal`, botón en
Capacitación, franja «Oculto por ahora»; la ruta pública `/licencias-de-personal` ya no existe, test
`test_licencias_de_personal_solo_en_admin`). En el servidor nunca estuvo pública. Revisión de material oficial (26/11):
los índices de normativa TIMBÓ, normativa de Compras y tutoriales de Compras ya están todos cargados (comparar por
número/título, no por URL: varias están con otra codificación); falta mirar YouTube y el Aula «Timbó paso a paso».
La carga de altas de Informática en TIMBÓ ya se hizo y quedó enviada a firmar. Las herramientas
`/admin/diagnostico` y `/admin/comparar-manual` están deployadas pero solo funcionan en local (`_solo_local`).
Seguir desde acá:

- **Simulador de TIMBÓ (commit `41b5de4`, deployado el 26/11; solo /admin, oculto al público)**: réplica de la «Bandeja de trámites» para practicar, en
  `/admin/capacitacion/simulador-timbo` (botón «🖥️ Simulador de TIMBÓ» en Capacitación). Archivos:
  `templates/admin/simulador_timbo.html` (página aparte, sin base_admin), `static/js/simulador_timbo.js`,
  `static/css/simulador_timbo.css`, datos en `app/recursos/simulador_timbo.json`. Pantallas relevadas en el Chrome de
  la usuaria (solo mirar, formularios descartados sin guardar): Tablero de Inicio, menú lateral, Expedientes ›
  Solicitud de caratulación (formulario completo, con los errores reales «La Oficina seleccionada no posee Código de
  Identificación.» y «Este campo es requerido»), Expedientes › Gestión, Documentos oficiales › Gestión + formulario
  (tipos CD01-CD04). La «Guía de Proceso» oficial (botón dentro de TIMBÓ, 20 pasos) quedó transcripta en
  `timboDocumentacion/simulador/guia_proceso_gd_monto_menor_tope.md`. 4 ejercicios con puntaje (carátula, CD-01,
  quién hace cada paso, en qué paso va cada documento); resultados en localStorage. Lo no visto queda «no relevado»
  (la bandeja de expedientes estaba vacía: falta ver un expediente por dentro: actuaciones, vincular, pase).
  Siempre con franja «SIMULADOR · no es TIMBÓ», sin logos oficiales ni pantalla de login. Test:
  `test_simulador_timbo_solo_en_admin`.
  Segunda tanda (25/11 noche, pedido «revelá todo lo posible»): relevados TODOS los menús (detalle en
  `timboDocumentacion/simulador/relevamiento.md`) y sumados al simulador: Consulta y Visibilidad de expedientes,
  Gestión de visualización (+ sus 2 formularios), Consulta de documentos oficiales, Comunicaciones Internas/Externas,
  Listas de destinatarios, Biblioteca de Procedimientos (los 20 de Compras con su guía), Consulta de usuarios,
  Autorregistro, Apoderamientos, bandejas del Tablero, menú de usuario, «Externo» (persona física/jurídica), menú ⋮ e
  Historial de un documento oficial, los 129 tipos de Documento Oficial. Sin ver: un expediente por dentro (el usuario
  no tiene ninguno a la vista, ni en Consulta), el organigrama. «Ver Flujo» ya se vio (26/11, detalle en
  `timboDocumentacion/simulador/relevamiento.md`): diagrama BPMN de solo lectura, con el camino recorrido marcado en
  verde. Guías largas de la Biblioteca: bajadas con su
  permiso (25/11, quedan en D:\Bere\Downloads, con marca de agua de su CUIL: NO van al repo) y pasadas a texto con
  PyMuPDF descartando las líneas rotadas (la marca de agua); textos limpios en `timboDocumentacion/simulador/guias/`.
  Son 12 guías con paso a paso en el simulador (monto menor al tope, reparación, in situ, exclusividad,
  especialización, entre organismos, convenio marco, alquiler nuevo y renovación, y certificación de pagos A/B/C:
  las tres vienen en un mismo PDF). Ejercicios 3, 4 y 5 (quién hace cada paso, en qué paso va cada documento, ordenar
  los pasos) se hacen con cualquiera de ellas. Licitación Privada y Pública NO tienen guía (genérica). Truco del navegador: si la pestaña de TIMBÓ queda en
  segundo plano Chrome no la dibuja (las capturas fallan); en la Biblioteca el menú ⋮ necesita clic real y, tras
  cerrar el visor, el primer clic se pierde.
  **29/11: el expediente por dentro ya está** (ejercicio 7, «Trabajar un expediente y hacer el pase»): asignar, subir,
  vincular, incorporar con firma, subsanar, guarda temporal y pase; copiado de los videos oficiales (qVf-yyXoE0k,
  LW7dfhIkwmQ, chjAuO6mX1c, ZippZTO_onI) porque su usuario real no tiene expedientes (relevado 29/11, todo vacío).
  «Agregar documento» y la oficina de destino no se simulan (no se ven en los videos).
  **FALTA en el simulador (26/11; no se vio en TIMBÓ, no inventar):** 1) ~~un expediente por dentro~~ (hecho 29/11; antes: pases, vincular
  documentos, firmas): su usuario no tiene ninguno a la vista, ni compartido; es lo más importante para practicar una
  compra completa (si consigue acceso, aunque sea en modo vista, relevarlo); 2) los campos de un trámite «Externo»
  después de elegir persona física/jurídica; 3) el organigrama de oficinas (solo están las 3 probadas); 4) la guía
  de la Ley 14237 (no se abrió); 5) Licitación Privada y Pública no tienen paso a paso oficial (solo la genérica).
  «Ver Flujo» ya no está pendiente (26/11): se vio el diagrama BPMN completo, queda relevado pero sin sumar todavía
  como gráfico al simulador (solo en `relevamiento.md`; si se quiere que se vea en el simulador, hay que diseñarlo
  a mano como los gráficos de `app/procesos/`, porque TIMBÓ no expone el SVG/XML del diagrama).
- **Trámite real enviado**: SDO-202600431824, «Timbó Compras: Alta de bienes y servicios CAByS», Destinatario y
  Firmante Carolina Analia Milagros Retamar. Estado actual: esperando su firma (Paso 6 de
  `PASO_A_PASO`). Después evalúa la Unidad Rectora Central y asigna el código SIPAF — anotar cuando llegue el mail.
- **5 artículos cargados** (marcados «Se pidieron para cargar» en el Nomenclador, con ese mismo N° de SDO):
  - fuente atx 500w o superior (cód. 19024) → 19 / 19.1 / **19.1.78 FUENTE DE ALIMENTACION** (ya existía en 300W,
    300W≠500W: se pide la nueva medida dentro del mismo elemento). Obj. gasto 2.9.3.0.
  - Combo Actualizacion +Micro+ Mother + Memoria + Gabinete (cód. 19681) → 19 / 19.1 / **19.1.79 MOTHERBOARD**
    (no existe como combo; aproximación elegida por la usuaria entre MOTHERBOARD/19.1.3 PROCESADOR/19.1.48
    MEMORIAS). Obj. gasto 4.3.6.0. Ojo: el cód. 19613 (mismo nombre) había quedado «fuera» — revisar si es
    duplicado del 19681 (aviso de `inconsistencias()`, sin resolver).
  - conector VGA-HDMI (cód. 18649) → 12 / 12.2 / **12.2.99 CABLE HDMI** (no existe tal cual, aproximación: un
    conector no es lo mismo que un cable). Obj. gasto 2.9.9.2.
  - PC MINI CX INTEL I3 10110U+8G+SSD240GB (cód. 21428) → 19 / 19.1 / **19.1.25 COMPUTADORA PERSONAL**. Obj.
    gasto 4.3.6.0. (Investigado y confirmado el 23/11, el más seguro de los 5.)
  - Sevicio Mensual CM Digital (cód. 22285) → **503 - SERVICIOS TECNICOS Y PROFESIONALES / 503.4 - SERV. DE
    INFORMATICA Y SISTEMAS COMPUTARIZADOS / 503.4.25 ALQUILER DE SOFTWARE, SOPORTE Y SUSCRIPCION** (mismo patrón
    que los ítems ya existentes «ABONO MENSUAL SISTEMA DE FACTURACIÓN/LABORATORIO» bajo ese elemento). Obj. gasto
    3.4.6.0. Qué es "CM Digital" puntualmente: sin confirmar con la usuaria, era un rubro de SERVICIO (503), no de
    bien (19), ojo si se repite el patrón con otro artículo así. Cód. 22286 era el mismo ítem: no se pidió aparte.
- **NO se pidió** (ya existen genéricos, confirmado 23-24/11): pendrive 64 GB → 19.1.143.1 (mismo nombre, misma
  medida); cable UTP → 12.2.17.2 (ídem); Ubiquiti U6PRO → 19.1.94.2 ACCESS POINT (el buscador automático NO lo
  detecta solo, cero palabras en común — es un caso a mano, no de `control_altas.Buscador`).
- **Herramientas nuevas (solo en local, `python run.py`, nunca en el servidor real — ver `_solo_local` en
  `app/admin/diagnostico.py`)**, útiles para la próxima vez que haya que aprobar altas de otro servicio:
  - `/admin/diagnostico`: historial de `ActualizacionCatalogo.respuestas` corrida por corrida (no solo cuando hay
    alerta) + desglose por servicio y por revisor de Farmacia. Para investigar antes de asumir que una alerta de
    pérdida de datos es grave.
  - `/admin/comparar-manual`: subís el Catálogo WEB (CSV) + el Excel de «Revisión final automática» (sin
    aprobar) y rehace toda la comparación sin tocar la base ni el servidor, con Rubro/Subrubro/Elemento/Objeto del
    gasto editables fila por fila (`control_altas.comparar`, `filas_desde_excel`, `leer_catalogo_subido`,
    `libro_carga(..., extra=...)`).
- **Caso resuelto (24/11): alerta de -979 respuestas NO fue pérdida de datos.** Fue el borrado intencional de la
  llave vieja duplicada «informatica» (ver más abajo, 24/11), con copia de seguridad previa en el servidor. Antes
  de asumir que una alerta así es grave, mirar `/admin/diagnostico` y el `git log` de esa ventana horaria.
- **Curso de Administrador Local de Timbó** (Aula Virtual id=1427, 7 módulos que se desbloquean aprobando cada
  evaluación). SOLO en /admin: `/admin/capacitacion/administrador-local` (botón en Capacitación), datos en
  `app/recursos/curso_admin_local.json`, archivos en `app/recursos/archivos/admin-local/` (solo con sesión de admin;
  la lista blanca sale del JSON, tipos `pdf` y `video`). Deployado en `55da77c` con **módulos 1 a 4** (Introducción,
  Firma Digital con el video mp4, ITOP, Oficinas) y resúmenes «Lo clave del módulo». **Los 7 módulos ya están
  cargados y deployados** (5 Asignación de Usuarios con Autorregistro `e0c06e3` + `b98dbdf`, 6 Gestión de Permisos
  `0250b37`, 7 Desarrollo de formulario y servicios `79afdd1`; cargados desde la otra PC, incluidos en `ea2bc96`).
  Si el Aula suma material nuevo: entrar al curso en el Chrome de la usuaria (tiene que tener sesión iniciada), listar los enlaces de cada
  `mod/page/view.php`, pedir permiso de descarga con nombre y tamaño, bajar los «nube/…/s/<token>» con curl
  `/download`, leerlos con `pdftotext` (si es imagen, en el visor de la Nube) y sumarlos al JSON. Enlaces del
  Módulo 2 rotos en la Nube (instalador Windows y driver LM-CryptoID): avisado en la página. NUNCA hacer las
  evaluaciones en su lugar (son su certificación): si pregunta, decir qué dice el material sin marcar V/F.
- Reglas: ssh/push/deploy los corre la usuaria con `!` (o Claude por SSH para LEER, nunca para escribir en la
  base real sin pedir permiso); nada de commits/deploy sin su ok; no tocar Farmacia ni Laboratorio; nunca perder
  datos (copias antes de borrar); nunca cargar ni confirmar nada en el formulario real de TIMBÓ — eso siempre lo
  hace la usuaria a mano, Claude solo le pasa los datos ya resueltos.

## Qué es

Portal de capacitación y soporte interno para hospitales de Santa Fe.
Es multi-tema, y hoy tiene tres temas: **miHospital**, **TIMBÓ (Expedientes)**
(con la categoría interna **Licitaciones y Compras**) y **TIMBÓ Compras**
(lado proveedor/oferente). Flask + SQLAlchemy + SQLite (con migraciones
Alembic), y chatbot + buscador global 100% locales por palabras clave
(`app/services/buscador.py`), sin IA externa.

## Cómo levantarlo en una PC nueva

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/importar_mihospital.py
python scripts/importar_timbo_expedientes.py
python scripts/importar_timbo_compras.py
python scripts/importar_equivalencias.py   # siempre DESPUES de importar_timbo_compras
python scripts/importar_faq_chats.py       # siempre al final
python run.py                          # http://127.0.0.1:5000
```

La base (`instance/*.sqlite3`) no está en git: se recrea con los scripts.
Para cambios de esquema se usa Flask-Migrate (`flask db migrate` / `flask db upgrade`),
no hace falta borrar la base para eso.

🔴 **Trampa encontrada 2026-11-13**: `importar_timbo_compras.py` borra y
recrea el `Tema` completo, y `EquivalenciaArticulo` tiene
`cascade="all, delete-orphan"` contra `Tema` — así que reimportar el
contenido de TIMBÓ Compras borra en cascada TODAS las equivalencias de
artículos. Si tocás `content_timbo_compras.json` y reimportás, correr
`scripts/importar_equivalencias.py` inmediatamente después (nunca antes)
o se pierde el trabajo de equivalencias sin aviso ni error.

## Criterios de la usuaria (respetarlos siempre)

- **FIJO (16/12/2026): el deploy SIEMPRE tiene que ser compatible con Ubuntu 20.04.2 LTS y Apache 2.4.41
  (Ubuntu).** El servidor de prueba actual (timboheep.duckdns.org) es Ubuntu 22.04 + nginx + Python 3.10: no
  sirve de referencia. En 20.04 el Python del sistema es 3.8 y Flask 3.1 / python-docx 1.2 piden ≥3.9 → usar
  `python3.9` de los repos de focal; nada de sintaxis 3.10+ (`match`, `X | None` evaluado, `zip(strict=)`).
  Web: Apache como proxy inverso a gunicorn (mod_proxy, mod_proxy_http, mod_headers); lo de nginx en
  `scripts/servidor/` hay que adaptarlo cuando se instale ahí. **Hecho (16/12): guía
  `timboDocumentacion/INSTALACION_UBUNTU2004_APACHE.md`, `deploy/apache/` (sitio, servicio, variables) y
  `scripts/servidor/instalar_ubuntu2004_apache.sh`**; `deploy_servidor.sh` y las tareas diarias aceptan
  `APP`/`SERVICIO`/`URL` (por defecto, el servidor de prueba). Sin probar en un Ubuntu 20.04 real todavía.
- El chatbot y los tutoriales tienen que ser **muy prácticos, intuitivos y
  fáciles**: completos pero sin saturar. Van respuestas cortas, y lo extra se
  pone en "Ver más" o en botones para tocar, no en párrafos largos.
- Escribir en español rioplatense (voseo), con lenguaje simple.
- **Nunca** cargar datos personales de los chats de soporte (nombres,
  teléfonos, correos, CUIL). Los exports de WhatsApp en
  `timboDocumentacion/historialWp/` están en `.gitignore` por eso: no se
  suben. Si hacen falta en otra PC, se copian a mano.
- Las respuestas que no quedaron confirmadas van con `verificado: False`
  (el chatbot les muestra un aviso "sin confirmar").
- Antes de subir una captura de pantalla real al repo, revisar que no
  tenga de fondo contenido ajeno al tutorial (otras ventanas, videollamadas,
  nombres de personas, otras sesiones) — recortarla si hace falta.
- **Rol permanente de especialista UX/UI** (pedido del 16/12/2026): en cada tarea relevante, sin esperar
  que lo pida, evaluar UX, UI, usabilidad, accesibilidad (contraste, tamaños, teclado), responsive,
  arquitectura de información y feedback visual. Cada mejora se presenta con: problema, cómo afecta al
  usuario, propuesta, beneficio y prioridad (alta/media/baja), separando **indispensables** de
  **opcionales**. Criterios: simple y claro antes que decorativo, menos clics, patrones consistentes,
  respetar la identidad visual y lo que ya funciona, no inventar necesidades. Si hay una alternativa mejor
  que lo pedido, proponerla antes de implementar cambios relevantes. Objetivo: que cualquier trabajador
  lo use solo, sin saber informática. La evaluación va breve (ver «solo lo justo»).

## Dos líneas de trabajo en paralelo (2026-11-12)

Este proyecto se trabajó un tiempo desde dos PCs distintas, con historias de
git completamente separadas (sin commits en común) y hasta una estructura de
carpetas distinta (todo bajo `centroAprendizaje/` acá vs. en la raíz del repo
en la otra). Se reconciliaron a mano el 2026-11-12, usando esta carpeta como
base: se portó el tema **TIMBÓ Compras** completo (contenido, importador
genérico `importar_timbo_expedientes.importar(ruta_json, orden_tema)`,
situaciones de FAQ y el bloque de tutorial `{"type": "video", ...}`) desde la
otra línea de trabajo, sin tocar el contenido ya verificado de esta. Si
aparece de nuevo una divergencia de git sin commits en común, es probable que
sea por lo mismo: confirmá en qué PC se trabajó antes de asumir que es un
error.

## Segunda reconciliación y deploy (2026-11-13)

Volvió a pasar: la PC "BERE-PC" (repo `D:\Bere\GIT\GIT-HEEP`, todo en la raíz)
trabajó un día entero en paralelo. Se integró acá con una combinación de 3
vías del contenido (base: commit `2537247` de esa línea) y se deployó. Lo que
sumó:
- Revisión contra fuentes oficiales: circulares SCyGB y UG TIMBÓ, Pliego
  Único, guías PDF y videos (listas "APP-TimboCompras", "Timbó para la
  Reforma", "Timboteca", "Timbó Rendiciones").
- Compras: lecciones por rol (Gestor, Supervisor, Evaluador), pliego modelo,
  montos 2026, adjudicar y después de adjudicar; alta de artículos con la vía
  de Farmacia (SUFYD) para medicamentos y descartables.
- Expedientes: licencias (SJL), documento importado y embebidos, Firmador
  Digital Web, módulo "Rendiciones de subsidios".
- Chatbot: puntaje mínimo y "¿Te referís a...?", sugerencias, pasos plegados,
  sinónimos y errores de tipeo, derivación a otro tema; 👎 queda en
  estadísticas como "sin respuesta".
- `app/services/importacion.py`: al reimportar un tema, consultas, feedback y
  eventos pasan al tema nuevo (antes quedaban huérfanos). El nomenclador se
  borra con el tema: correr siempre `importar_equivalencias.py` al final.
- miHospital figuraba como "TIMBÓ" en su JSON: corregido.

**Deploy en el servidor** (app en
`/var/www/timbo-capacitaciones/centroAprendizaje`, con su `.venv` e
`instance/` adentro; servicio `timbo-capacitaciones`): `cd` a esa carpeta, y
`git pull` y scripts (`.venv/bin/python scripts/...`) como el usuario
`timbo-capacitaciones` (`sudo -u timbo-capacitaciones -H ...`), nunca como
root: quedaron 132 archivos a nombre de root y el `git pull` fallaba. Orden:
importar_mihospital → importar_timbo_expedientes → importar_timbo_compras →
importar_faq_chats → importar_equivalencias, y después
`systemctl restart timbo-capacitaciones`. Antes, backup de
`instance/centro_aprendizaje.sqlite3`.

Hecho después (13/11, commit `2108bcb`, deployado): se revisaron los 10
videos oficiales sin subtítulos. Los que tienen voz se transcribieron en esta
PC con whisper.cpp; los mudos (y la Clase 01, que whisper leyó como
"música") se miraron cuadro por cuadro con mosaicos de ffmpeg. Lo útil quedó
en el portal: tips en subir archivo, pase, vincular, buscar, documentos
oficiales; tabla "¿Dónde pedir asistencia?" en "Hacer una compra"; y la
lección del RUPC con los 7 pasos del instructivo oficial (servicio
"API_ECON SANTA FE REGISTRO ÚNICO DE PROVEEDORES Y CONTRATISTAS" en ARCA).
6 videos de las listas son privados y no se pueden ver. "Edición
MS-Compras" y "Del papel a la IA" no aplican al hospital.

Cómo transcribir (por si aparecen videos nuevos): yt-dlp
`--js-runtimes node` para bajar el audio; whisper.cpp b5130 para Windows,
variante `ggml-cpu-sse42` (esta PC es un Celeron sin AVX:
faster-whisper/ctranslate2 se cuelga), modelo `ggml-base.bin`, con
`-l es -t 2 -mc 0 -sns` (sin `-mc 0 -sns` entra en un bucle de "(Música)").
Necesita el Visual C++ Redistributable (VCOMP140.DLL). El clasificador de
permisos no deja que Claude ejecute `whisper-cli.exe`: lo corre la usuaria
con un `.bat`.

## Revisión del 14/11

- **Deploy**: el 14/11 se subió `integracion-deploy` a `main` y al servidor
  (lección de urgencia/desierto y chatbot de `d407af2`). Más tarde ese día
  se deployó también `e7e93ab`, con todo lo de esta sección. Se hizo copia
  de la base, se corrieron los 5 importadores y se reinició el servicio.
  En el servidor, la batería del chatbot dio 88/88. **El servidor y `main`
  están en `e7e93ab`.**
- **Videos**: se cruzó el canal oficial completo con el portal (sección 4.2
  de `timboDocumentacion/FAQ_SOPORTE_TIMBO.md`). Se leyeron por subtítulos
  los 13 que no estaban enlazados, incluido "Atención Virtual ¿Cómo lo
  hacemos?", y el CD-01 (mudo) se miró cuadro por cuadro. Lo nuevo quedó en
  16 lecciones, y cada video, enlazado en su lección. Lo único que falta es
  el texto hablado de la Clase 01 de Compras (resuelto el 16/11: ver
  pendiente 4).
- La integración del 13/11 había perdido las secciones 4.1 y 5 de
  `FAQ_SOPORTE_TIMBO.md`: se recuperaron de la otra PC.
- **Chatbot**: la batería ahora está en `scripts/bateria_chatbot.py` (88
  preguntas; correrla después de importar). Pasó de 69 a 88 bien. Cambios:
  tareas nuevas de Atención Virtual (agente), situaciones "No me deja
  firmar" (Expedientes y Compras), palabras clave afinadas, "¿qué es X?"
  reconoce la sigla al final del término ("... (SIN)"), el bonus por título
  exacto ya no deriva a otro tema, y la respuesta trae "▶ Ver el video
  oficial" (el más corto de la lección).
- El test que fallaba a veces era un error real: un mensaje del usuario con
  la misma hora que la última vista del admin quedaba como leído. Ahora el
  mensaje siempre queda después (`_despues_de_la_vista_del_admin`).
- miHospital sigue sin contenido de "evolución" ni "receta": no están en el
  manual. Hay que relevarlo con alguien que use el sistema.
- Sugerencias que quedaron:
  - Una vez por semana, revisar en /admin/chatbot las preguntas sin
    respuesta y los 👎, y sumarlas a la batería.
  - Tener copia de los videos más cortos en la red interna, porque en
    muchos hospitales YouTube está bloqueado.

La vista previa local se cierra sola si a la PC le falta memoria (7,7 GB):
levantarla solo cuando haga falta.

## Revisión del nomenclador por una persona externa (16/11/2026)

- **Colores del nomenclador** (`templates/equivalencias.html`): son los
  estados de `confianza`, sin datos nuevos. 🟢 `alta` = revisado y correcto,
  🟡 `dudosa` = revisar, 🔴 `sin_match` = problema pendiente (no está en el
  catálogo). Hay leyenda, chip con texto en cada fila y franja de color.
  Clases compartidas: `.estado-verde/-amarillo/-rojo` en `styles.css`.
- **Acceso de la revisora** (`app/revision/routes.py`, blueprint `/revision`):
  enlace privado `/revision/acceso#<token>`. El token va después del `#`
  (no viaja en la URL ni queda en logs); `revision.js` lo manda por POST con
  CSRF. En la base solo se guarda el hash (`revisores_nomenclador`). La
  sesión usa `revisor_id`, aparte de `admin_autenticado`: no entra al panel.
  Se da de baja o se genera un enlace nuevo desde `/admin/nomenclador/revision`
  (el enlace se muestra una sola vez, con botón para descargar el acceso
  directo `.url` de Windows).
- **Observaciones** (`observaciones_nomenclador` + `_historial`): una por
  revisor e ítem, editable, con fecha y versiones anteriores. Solo para ítems
  en amarillo. Se vinculan por `clave_item` (nombre interno normalizado),
  NO por el `id`, porque `importar_equivalencias.py` borra y recarga la
  tabla en cada deploy. Nunca modifican `equivalencias_articulos`.
- **Migración** `5e1f0a7c2b90` (solo crea las 3 tablas). El deploy ahora
  corre `flask db upgrade` (paso 3b de `scripts/deploy_servidor.sh`).
- Tests: `tests/test_revision_nomenclador.py`.

### Validación de equivalencias por farmacia (17/11/2026, deployado en `8a667ee`)

Pedido de la usuaria: que farmacia solo valide los amarillos, rápido y sin
capacitación. La comparación automática y los colores NO se tocan.
- **Pantalla `/revision/`** (la llave sigue igual): lista con buscador como
  el nomenclador público, **de a 15** con flechas (y teclas ← →). Filtros
  Por revisar / Revisados / Todos. Cada tarjeta: pedido + código interno del
  hospital (sale de `[cod. interno N]` en las notas), TIMBÓ + código +
  Copiar, la nota limpia (`nota_visible`, mismas reglas que el público), y
  tres botones con ayuda al pasar el mouse: **✓ Confirmar**, **✎ Editar**
  (abre el campo con un mini botón **Guardar**; también guarda al salir) y
  **✗ No coincide**. Si solo escribe, sin ✓ ni ✗, queda "con dudas". Los
  revisados se ven teñidos y con la marca del resultado y la fecha. Los
  guardados van en cola (de a uno), para que no se pisen.
  La usuaria pidió esta forma después de ver la versión "de a un artículo",
  que se descartó: prefiere la lista con buscador.
- **Datos:** columna `validacion` (`si` / `no` / `duda` / NULL) en
  `observaciones_nomenclador` y en el historial (migración `8a3c4d2e1f07`,
  solo agrega columnas). Las observaciones viejas quedan sin respuesta =
  "sin revisar". `/revision/observacion` acepta `validacion` y/o `texto`.
- **Excel sin dependencias** (`app/services/xlsx.py`, sin openpyxl en el
  servidor): filas pintadas por color (verde sí, rojo no, naranja dudas,
  gris sin revisar).
  - Farmacia: `/revision/mis-revisiones.xlsx`, solo lo suyo, sale de la
    sesión (no acepta parámetros). Hojas COINCIDENCIAS / NO COINCIDEN /
    DUDAS (+ SIN RESPUESTA si hay observaciones viejas).
  - Admin: `/admin/nomenclador/revision/exportar` con 4 hojas
    (COINCIDENCIAS, NO COINCIDEN, DUDAS, SIN REVISAR) + "YA NO EN AMARILLO"
    si hay. `?revisor=<id>` = Excel de una sola persona (botón ⬇️ Excel en
    la tabla de accesos).
- **Panel:** resumen Total / Confirmados / No coinciden / Con dudas / Sin
  revisar, que también son filtros (+ "Con observación escrita"). Si dos
  personas responden distinto, el ítem cuenta como "Con dudas".
- **Local:** `python run.py` usa siempre la contraseña `admin123` (pedido de
  la usuaria). El servidor no pasa por ahí (gunicorn `run:app`).
- Instructivo de la llave (`static/descargas/llave_de_acceso_revision.pdf`,
  2 páginas: farmacia y administración), rehecho el 17/11 más simple. Su
  fuente está en `scripts/instructivos/` (HTML + captura; el comando para
  regenerarlo está en el comentario del HTML).
- No hay asignación de artículos por persona: cada llave ve todos los
  amarillos.

## Gestión de procesos y circuitos (deployado el 18/11/2026; solo /admin)

Editor visual en **/admin/procesos** (botón "🧭 Procesos" del panel). Solo
la administradora edita; el personal de Compras participa mirando la
pantalla proyectada.
- **Dos clases de circuito que no se mezclan:** `hospital` (relevamiento;
  arranca VACÍO, sin pasos supuestos) y `oficial` (TIMBÓ según documentos).
  El oficial `oficial-timbo-licitacion` se cargó solo con fragmentos
  textuales de PDFs leídos completos el 17/11 (punto + página del PDF que
  enlaza la biblioteca). Lo no documentado quedó como bloque "pendiente"
  (pasos de la directa, qué pasa tras un rechazo del Supervisor, cierre).
- **Reglas en el servidor** (`app/procesos/logica.py::normalizar`):
  "Documentado con fuente oficial" exige una fuente verificada; en el
  oficial no existe "Confirmado por el equipo"; solo se guardan fuentes de
  la biblioteca o enlaces https. El servidor corrige y avisa (no rechaza el
  autoguardado).
- **Datos:** el dibujo es JSON en `procesos_circuitos.borrador`
  (autoguardado) y en `procesos_versiones` (al "Guardar versión", con la
  lista de cambios). Recuperar una versión = versión nueva (y antes guarda
  lo no versionado). Comentarios, rangos de montos, sugerencias y auditoría
  en tablas aparte. Migración `b7d41c9e3a10` (solo crea tablas).
- **Carga inicial:** `scripts/sembrar_procesos.py` (en el deploy, paso 4):
  solo crea lo que falta, nunca pisa. Rangos 2026 = Circ. SCyGB 01/2026.
- **Editor:** `static/js/procesos-editor.js`, sin librerías (la CSP no deja
  usar CDN). Atajos: letras para agregar (A actividad, D decisión, X
  error…), Ctrl+Z/Y, Supr, Ctrl+D, Ctrl+S. Errores = bloques unidos al
  paso con una flecha "Incidencia"; papel/digital = campo "soporte" y
  flecha "Digitalización" entre las dos instancias de un documento.
- **Flujo de compras de la reunión** (`circuito-compra-reunion`, `app/procesos/grafico_reunion.py`): el
  gráfico de 21 pasos del material de la reunión, editable, con 3 carriles de fondo (`contenido.carriles`,
  solo visuales). Mismas citas que el oficial; lo del hospital queda «a relevar». A diferencia del gráfico
  impreso, la rama A no dice «sigue en 18» (no está documentado).
- **Revisión normativa del circuito (18/11/2026)**: matriz consolidada v5.1 (D1 a D20, estados VERIFICADO /
  DOCUMENTADO / PENDIENTE / OBSERVADO) y gráfico de capacitación en
  `timboDocumentacion/circuito_compras/maquetas/` (`circuito_v5_1.html`, `matriz_v5_1.html`; scripts en
  `fuente/`). La guía de la reunión con Compras está en `circuito_compras/reunion/`. Nada de esto es público.
  Pendiente: consultas a la SCyGB y a la UG TIMBÓ (lista en la matriz), y recién después sincronizar
  `algoritmo.json` (alimenta el sitio público) y probar sus consumidores. Las fichas `dec-1247-2008` y
  `dec-2175-2022` de la biblioteca quedaron SIN subir (la biblioteca es pública): la usuaria decide.
- Otras pantallas: comparación (la relación la marca la administradora en
  cada paso del hospital), rangos de montos (con discrepancias), historial,
  informe imprimible y presentación + registro de sugerencias.
- Tests: `tests/test_procesos.py` (41). Se ajustó `test_seguridad.py` para
  que el recorrido de rutas use un número en todo parámetro `<int:...>`.

## Revisión de artículos por servicio (22/11/2026, deployado en `25e8b4c`)

Objetivo (fijado por la usuaria): que **cada servicio termine con su planilla final** de lo que hay
que cargar en el Catálogo WEB de TIMBÓ, para unificar el nomenclador antes de que las compras pasen
a TIMBÓ. Ella carga las altas una por una. **Farmacia y Laboratorio no se tocan** (tienen su revisión
en `/revision/` y ya empezaron): no se ofrecen en el sistema nuevo. La base de compras del hospital ya
no cambia; solo se actualiza el Catálogo WEB.

- **Llaves de servicios** (`/admin/servicios`, `app/admin/servicios.py`): una llave por servicio con
  una o más bodegas (la asignación la decide la administradora y queda en el historial de la llave).
  Al entrar (`/servicio/acceso#token`, blueprint `app/servicio/`) cada persona escribe nombre y
  apellido. El filtro de bodegas sale SIEMPRE de la llave en el servidor. **Una llave nueva empieza
  vacía**: para volver a entrar se usa «Enlace nuevo» en la misma llave.
- **Pantalla** (mismo JS que la planilla descargable, `static/js/revision_servicio.js`, con
  `DATOS.servidor` = modo en línea): dos preguntas por artículo («¿lo usan?» / «¿es este el de
  TIMBÓ?»), opción **ítem general** (código + detalle para la observación, caso «remanufactura de
  tóner»), pendientes al centro, izquierda (rojo) lo que hay que cargar, derecha (verde) lo que no.
  Deshacer (Ctrl+Z) en todo; nada se borra (historial por respuesta). Repetidos: un artículo en dos
  bodegas de la llave aparece una vez; los que comparten código propuesto van en una card.
- **Revisión final** antes de «Terminé»: Hay que cargar / Ya están en TIMBÓ / Quedan fuera / Falta.
  Los «no coinciden» se deciden ahí (agregar / sé el código / no se usa). El Excel del servicio
  (`/servicio/planilla-final.xlsx`) y el del panel tienen esas hojas. Criterio único:
  `clasificar()` en `services/llaves_servicio.py` (y su copia en el JS).
- **Traer respuestas de Farmacia** a una llave (botón en el panel): solo lee `/revision/`; Sí →
  Correcto, No → No corresponde (falta decidir), Dudas → Aclaración; nunca pisa.
- **Comparación diaria con el Catálogo WEB** (`scripts/actualizar_catalogo.py`,
  `services/catalogo_diario.py`): copia la base, baja el catálogo, si viene raro no lo usa, guarda la
  copia del día (`instance/catalogo/`, nunca pisa), compara y marca los artículos con códigos que ya
  no existen o son «NO UTILIZAR» (se ven en el panel y en la tarjeta del servicio). Alerta si baja la
  cantidad de respuestas. En el servidor se programa con `scripts/servidor/instalar_catalogo_diario.sh`
  (6:00). Primera corrida local: 17.792 ítems, 43 artículos afectados.
- Instructivo de una página: `/servicio/instructivo`.
- Migraciones `d4a7e2b9c1f3` y `e8b3c5d1a2f4`: solo crean tablas / agregan una columna con valor por
  defecto. Tests: `test_llaves_servicio.py`, `test_catalogo_diario.py`, `test_revision_servicio.py`.
- Para deployar (con autorización): commit, `git push`, `deploy_servidor.sh` (ya corre
  `flask db upgrade`), después `instalar_catalogo_diario.sh`.
- 22/11 mañana (pedidos de la usuaria: «el usuario es ignorante y vago, MUY sencillo»):
  - Pantalla simple: lo secundario va detrás de un «＋» (cómo se usa, pasos, más datos, observación,
    más opciones). Avance y «Todo guardado» en la barra amarilla «Pendientes de revisión» del centro.
  - Colores: izquierda VERDE = se va a poder pedir en TIMBÓ (hay que cargar + ya están); derecha
    ROJA = queda fuera (no se usa / no es del servicio). En las columnas solo hay «↶ Deshacer».
  - Resultado nuevo `otro_servicio` («No es de nuestro servicio»): queda fuera; hoja propia en el
    Excel del panel («NO SON DE ESTE SERVICIO»).
  - Sección 1 (no están en TIMBÓ): «Sí, se usa» alcanza (= pedir que lo carguen). Sección 2: «Sí, es
    este» / «No, es otro» (= pedir que lo carguen) / «No sé» + enlace «＋ Ya está en TIMBÓ con otro
    código» (código + detalle opcional = ítem general). Sección 3: solo para mirar, cuenta como «ya
    están» sin responder (cliente y `clasificar` del servidor).
  - Sin repetidos en pantalla: lo respondido sale del centro (también de las cards agrupadas) y la
    sección 3 no se repite en la columna.
  - Envío definitivo: botón rojo «Enviar la revisión» (`POST /servicio/enviar`, `{confirmo:true}`).
    Enviada = todo POST del servicio da 409 y la pantalla queda de solo lectura; solo el admin la
    reabre (`/admin/servicios/<id>/reabrir`, queda registrado). Migración `f2c6a9d3b8e1` (solo
    agrega `enviado_en`/`enviado_por`). Aplicada a la base local (copia previa en
    `instance/antes-de-envio-20261122.sqlite3`). pytest 168/168.
  - Instructivo con «¿Qué está pasando y por qué?»; el enlace se llama «Quiero saber más».
- 22/11 (segunda tanda, SIN commit):
  - Tarjeta de UNA sola pregunta: con código propuesto «✓ Sí, es este / Es otra cosa (= no_corresponde +
    agregar) / Ya no se usa / No es de nuestro servicio»; sin código «✓ Sí, se usa / Ya no se usa / No es de
    nuestro servicio». Ya no se pide código de TIMBÓ ni hay «No sé» (las respuestas viejas se muestran).
    «En TIMBÓ figura como» muestra solo la descripción; el código va en «＋ Más datos». Arriba del nombre:
    «Así figura hoy en el sistema de compras del hospital».
  - Ejemplo de artículo general verificado en el catálogo oficial: «LÁMPARA LED» (21.2.1.11) para las
    lámparas LED de 12 W, 14 W… del hospital. Cards agrupadas: «✓ Sí, es este para todos» / «Ninguno es este».
  - Columnas: una línea por artículo (✓/✗, nombre, «↶»); al tocarla se abre el detalle. Sin avisos «Listo…»
    ni «Todo guardado» (solo errores). Aviso «Te faltan N en «…» →» para las otras pestañas.
  - Revisión final / planilla / Excel en orden y color: cargar (verde), ya están (azul), no se revisaron
    (amarillo), quedan fuera (rojo). `xlsx.COLORES` suma azul y amarillo.
  - Envío: un solo camino («Ver la revisión final» → botón rojo «Enviar la revisión»), con aviso «NO se
    puede cambiar, deshacer ni revisar nada». `/servicio/copia`: copia de solo lectura (imprimir / PDF).
  - `/servicio/tutorial`: video (`static/video/tutorial_servicio.mp4`, ~1 MB, 15 pasos, sin voz) + capturas
    (`static/img/tutorial_servicio/`). Se generan con una llave de prueba en una COPIA de la base (scripts en
    el scratchpad: servidor_prueba.py en el puerto 5078 + cdp_tutorial.mjs + ffmpeg). Voz: solo hay voces de
    España en la PC; quedó pendiente instalar Español (México).
  - «❓ Tengo una duda» = el sistema de consultas que ya existía (`/temas/timbo-compras/consultas/nueva`),
    ahora en el menú y la portada del portal y en la pantalla del servicio (con contexto). Nombre y email
    OBLIGATORIOS (en todo el sitio). Mientras se escribe, sugiere respuestas ya publicadas (`/buscar.json?origen=consulta`,
    no cuenta en estadísticas).
  - Los .js/.css de /static llevan `?v=<mtime>` (`url_defaults` en `create_app`) para que nadie quede con JS/CSS viejo.
  - Probado en ancho de celular (390 px, sin scroll horizontal). pytest 170/170.
  - Catálogo diario: la pantalla del servicio muestra «Catálogo WEB actualizado el …»
    (`catalogo_diario.ultima_actualizacion`). Cada corrida guarda en `detalle` el resumen por servicio
    (cargar / ya están / no se revisaron / fuera; en /admin/servicios con la diferencia contra la corrida
    anterior) y «posibles altas ya hechas» (lo que un servicio pidió cargar vs. ítems NUEVOS del catálogo,
    por palabras en común; solo sugerencia). Aviso en el panel si pasaron más de 26 h sin actualizar.
  - Horario: cron cada hora (`5 * * * *`) con `actualizar_catalogo.py --diario`, que solo trabaja a las 6 de
    Argentina (UTC−3 fijo, sin tzdata) y una vez por día. A mano, sin `--diario`, corre siempre. Hay que
    volver a correr `instalar_catalogo_diario.sh` en el servidor (todavía no se instaló). pytest 172/172.
  - Eficiencia: cada respuesta busca solo ese artículo (`ls.item_de`), no arma la lista de la bodega
    (MANTENIMIENTO: 0,4 s → 0,6 ms por clic). Límites: `limitar(..., por=_por_llave)` cuenta por llave en
    los POST del servicio (en el hospital muchas PCs comparten IP); acceso 60/15 min, persona 120/10 min,
    «Tengo una duda» 30/10 min. Los de Farmacia (`/revision/`) no se tocaron.
  - Cada «Catálogo WEB» que ve el servicio enlaza a la página oficial (index.php?a=catalogo.index).
    pytest 174/174.
  - /admin/servicios, sección «Catálogo WEB» rehecha: vigente (fecha + ítems), «🔄 Actualizar ahora»
    (`admin.catalogo_actualizar`: lanza el script en segundo plano con `--ya-marcado`; la marca
    `instance/catalogo/.en_curso` evita dos a la vez, vale 20 min), «⬇ Bajar el catálogo (CSV)»
    (`admin.catalogo_descargar`), cambios, tabla por servicio y listas plegadas con scroll propio.
  - Arreglo: `leer_catalogo` normaliza espacios/saltos de línea (7 ítems con salto de línea daban
    «cambiados» falsos: \r\n al bajarlo vs \n al leer la copia). pytest 177/177.
  - Prueba sobre COPIA de la base del servidor (22/11 07:36, `D:\Bere\Copias\timbo-capacitaciones\ahora.sqlite3`,
    en c3e9a1d4f2b7): las 3 migraciones crean 7 tablas y no cambian ninguna fila de las existentes.
    bereComputos en Farmacia: 70 ✓ y 864 ✗ (la ✗ mezcla «no es de Informática» y «código equivocado»).
    Al traerlas: ✓ → «Sí, es este»; ✗ → quedan PENDIENTES en el centro con la nota «En la revisión de Farmacia
    se marcó ✗» (cliente: `sinDecidirGuardado` — «No sé» y «no corresponde» sin decisión vuelven al centro;
    la respuesta guardada no se toca).
  - ANTES DE SUBIR A MAIN: los commits 59071c9..b6109ba traen `timboDocumentacion/historialWp/*.zip`
    (historiales de WhatsApp), una imagen «…nómina.png» y un .docx: decidir si se sacan.
- Deploy 22/11: `25e8b4c` en el servidor (migraciones aplicadas, chatbot 117/117).
  `instalar_catalogo_diario.sh` instalado (primera copia: 17.792 ítems). Si da «set: Illegal option -»,
  el .sh quedó con CRLF: `.gitattributes` fuerza LF para `*.sh`.
- 23/11: borradas las llaves de prueba test, test2, comprasAnaEmi y cris (local y servidor, copia previa
  `instance/antes-de-borrar-llaves-20261123-093712.sqlite3` en el servidor). Quedan Claudia, bereComputos
  y rodriAnatoPatologica.
- 23/11 (commit siguiente a `25e8b4c`):
  - `/admin/nomenclador/revision` (Farmacia): lista de a 10 con páginas y sección de métricas
    (`_metricas_revision` en `admin/routes.py`): barra total revisados/faltan, reparto Sí/No/Duda/Pendiente
    con %, revisados por día (14 días), ritmo y días estimados, y una tarjeta por persona (hechos, total,
    faltan, %, última vez). Nadie tiene lista asignada: el total de cada persona son los amarillos de las
    bodegas donde tiene ≥5 respuestas (o la que más tiene). Filtro de plantilla `numero_ar` (17.934; 0,3).
  - Página pública de equivalencias: «Equivalencias cargadas el … · Catálogo WEB verificado el …» y aviso
    ⚠ por fila (y total) si el código ya no existe o es «NO UTILIZAR» en el catálogo del día
    (`catalogo_diario.aviso_codigo`).
  - Portada del portal: el recuadro «Tengo una duda» va debajo de Recursos.
- **PROCEDIMIENTO FIJO (23/11, pedido de la usuaria): toda revisión enviada pasa por la «Revisión final
  automática» antes de pedir altas** (`/admin/servicios/<id>/control-altas`, `services/control_altas.py`):
  1) catálogo al día (si la copia tiene más de 6 h la actualiza sola); 2) «Hay que cargar» contra el catálogo
  por palabras (PEN DRIVE = PENDRIVE, plurales, tipeos con difflib que empiecen igual, genéricos sin medida) y
  aparte la medida → aparecio / puede_existir / repetido / otra_medida / sin_buscar / limpio; 3) grupos que se
  pueden pedir como UNO genérico (y si el genérico ya existe); 4) `inconsistencias()`: mismo nombre con
  respuestas distintas, fuera parecido a lo que sí usan, respuestas con la pantalla anterior (antes de
  `PANTALLA_DOS_PREGUNTAS`), compartidos con otros servicios, «no es nuestro» que nadie más tiene, altas
  parecidas a algo que ya está; 5) la administradora aprueba (nombre) → registro en la llave + planilla
  guardada en `instance/altas/` (nunca pisa) con PASO A PASO (pasos 1-22 de la guía oficial CAByS), GRILLA
  PARA CARGAR (orden de la ventana «Solicitud de alta de bien o servicio», «Cód. externo: …» en el nombre),
  NO SE CARGAN y APROBACIÓN. Solo lee respuestas.
- **Caso PC MINI (23/11, gravísimo para la usuaria):** «PC MINI CX INTEL I3» (muy usado) quedó «Ya no se usa»:
  la tarjeta mostraba «PROCESADOR INTEL PENTIUM III» de TIMBÓ y estaba agrupada con otro artículo. Arreglo:
  la tarjeta pregunta 1) «¿En el servicio usan «<artículo del hospital>»?» (Sí, lo usamos / Ya no lo usamos /
  No es de nuestro servicio) y recién si lo usan 2) «¿Es lo mismo que «<TIMBÓ>»?» (Sí, es lo mismo / No, es
  otra cosa). Sin tarjetas agrupadas (`unidades()` devuelve una por artículo). NUNCA volver a una pantalla
  donde una respuesta pueda leerse como del artículo de TIMBÓ. El tutorial (video y capturas) todavía muestra
  la pantalla anterior: hay que regenerarlo.
- 23/11: «Se pidieron para cargar»: tabla `pedidos_alta` (migración `a7d3e5f9c2b4`, solo crea la tabla; probada
  en copia del servidor: 0 filas cambiadas). En la revisión final, «📨 Marcar lo que ya pediste» (artículos de
  «Hay que cargar» + N° de SDO + nombre; nunca borra, re-marcar actualiza). Se ven en el Nomenclador (4ª tarjeta y
  filtro «Se pidieron para cargar», chip por artículo). Tutorial (video + 15 capturas) regenerado con la pantalla de
  dos preguntas (scratchpad: servidor_prueba.py 5078 + cdp_tutorial.mjs + ffmpeg); video y capturas del tutorial
  llevan `?v=mtime`. Revisión final: 25,6 s → 4,5 s con 6.128 artículos (índices); no relanza una descarga fallida
  antes de 1 h; solo se aprueba con catálogo de menos de 6 h; planillas `altas-<id llave>-<servicio>-<fecha>.xlsx`.
- 23/11: en Informática, 44 artículos de laboratorio/odontología (bodega INFORMATICA compartida con
  FARMACIA+MICROBIOLOGIA/ODONTOLOGIA en la base de compras) quedaron en «Hay que cargar» como «Es otra cosa»;
  la usuaria los corrigió a mano. La usuaria va a reabrir/empezar de cero Informática con la pantalla nueva.
- 24/11: la pestaña 3 «Ya están en TIMBÓ» ya no es solo para mirar: cada tarjeta tiene «¿Está mal? Corregilo
  acá» con «No es lo mismo» (no_corresponde+agregar → «Hay que cargar») y «No es de nuestro servicio»
  (otro_servicio → fuera), más «Quitar corrección». Motivo: en «informaica» «PC DE ESCRITORIO» tenía 11.2.3.6
  ESCRITORIO (un mueble) y 14 de laboratorio/odontología figuraban como de Informática, sin poder corregirse.
  La revisión final avisa «Corregidos en «Ya están en TIMBÓ»» y «otro servicio» ahora incluye los de la pestaña
  3 sin tocar. También (d373709): un ítem genérico del catálogo cuyas palabras están todas en el artículo cuenta
  100% (CABLE UTP para un cable UTP de marca). Llave vieja «informatica» reemplazada por «informaica»: BORRADA el 24/11 (copia previa en el servidor:
  instance/antes-de-borrar-llave-informatica-20261124-062116.sqlite3) con
  el script del scratchpad `borrar_llave_informatica.py` (ensayo sin «aplicar»; con «aplicar» hace copia antes).
- 30/11: aviso 8 de la revisión final automática (`control_altas.inconsistencias`, tipo «mismo_codigo»): varios
  artículos del hospital en «Ya están en TIMBÓ» con el mismo código a usar = posibles duplicados de la base (determinación
  3). Solo avisa; quién unifica sigue pendiente. Con la copia del 29/11: IMPRENTA 7 códigos (p. ej. 3 «sobre para CD» en
  10.1.1.7, pero también «clips N3» y «clips Nº 10» en 10.1.35.5, que parece error) y Bioingeniería 1. Los repetidos
  dentro de «Hay que cargar» ya los marcaba el control («Posible repetido»), y las necesidades nuevas (determinación 5)
  ya estaban en la pantalla del servicio.
- Pendientes ofrecidos (esperan el sí de la usuaria): botón «⬇ Planilla para pedir altas (CAByS)» en
  admin (sin repetidos, rechequeo contra el catálogo, columnas en el orden de la grilla del formulario
  Timbó Compras CAByS, seguimiento por expediente); mail si falla la actualización del catálogo; control
  manual semanal. Farmacia va por su circuito (SUFYD), tema aparte. Quién firma en cada servicio lo pide
  ella. «Cód. Sistema Externo» del catálogo: probablemente SUFYD, falta confirmarlo con la Unidad Rectora.

## Metodología: planillas de alta por servicio (armada con Intendencia, 15-16/12/2026)

Regla de negocio para repetir con cualquier otro servicio después de tener su **control final
automático** (`control-altas-<llave>.xlsx`, exportado a `control_altas_<servicio>_<fecha>.json`,
ver «Revisión de artículos por servicio» arriba). Carpeta de cada servicio:
`timboDocumentacion/nomenclador/revision_nomenclador_por_servicio/<servicio>/` (guarda el JSON de
entrada y todos los Excel que salen). Scripts de ejemplo (Intendencia, llave «in»): `scripts/datos_altas_intendencia.py`
(datos + helpers compartidos) y los 3 que arman cada Excel a partir de esos datos.

**Paso 1 — Clasificar a mano los «para pedir el alta»** (en un módulo `datos_altas_<servicio>.py`
nuevo, copiando la forma de `datos_altas_intendencia.py`):
- `USAR`: artículos que YA tienen código en el Catálogo WEB — anotar código, especificación sugerida
  para cuando se compre, y una nota si la sugerencia automática del sistema estaba equivocada (pasó
  mucho: lavandina → medicamento, machete → hojas de bisturí, etc. — la sugerencia automática es un
  punto de partida, nunca la respuesta final).
- `ALTAS`: artículos que NO existen — agrupar varios artículos del hospital bajo un mismo pedido
  cuando en realidad son el mismo producto (p. ej. 3 escobas de distinto largo → un solo pedido con
  especificación «la medida va en la Especificación al comprar»).
- `REVISAR_FIJO`: las inconsistencias que señala `app/services/control_altas.py: inconsistencias()`
  (contradicciones, parecidos, repetidos) que no se resuelven solas — para cada una, una nota de
  **qué pasa** y (si hace falta decidir algo) **qué hacer**; si es solo un aviso ya resuelto, dejarlo
  con «qué hacer» vacío, no es una duda real.
- `GRUPOS_<SERVICIO>` o similar: los «huérfanos» («no es nuestro servicio» y nadie más lo tiene) **agrupados
  a mano por parecido** (misma familia de producto: pilas, bolsas, vehículos, etc.), no en el orden
  en que salieron — así se puede preguntar por grupo en vez de uno por uno.
- Validar siempre con un `assert` que las 100 (o el total) filas del excel original quedan cubiertas
  exactamente una vez entre `USAR` y `ALTAS` (ver `validar()` del módulo).

**Paso 2 — Bajar el catálogo del día antes de armar cualquier Excel final**
(`python scripts/actualizar_catalogo.py`, deja el CSV en `instance/catalogo/`): el Catálogo WEB se
publica una sola vez por día (6 AR), así que alcanza con una corrida. Volver a correr
`armar_altas_<servicio>.py` con el catálogo nuevo antes de la reunión — puede que algo ya haya
aparecido y no haga falta pedirlo (pasó: ver nota del ítem 1 de `USAR` en Intendencia).

**Paso 3 — Dos Excel distintos, mismos datos**: uno técnico completo (rubro/subrubro/partida, pasos
para cargar, todas las hojas originales sin perder nada — es el que se usa para el trámite real) y
uno simplificado **para repasar en la reunión con el servicio** (sin códigos ni términos técnicos,
columnas en blanco para completar ahí mismo), con esta estructura fija de hojas (en este orden, cada
una con su color en el RESUMEN):
1. 🔴 **Quedaron afuera** — huérfanos agrupados; columnas para anotar si es del servicio y, si no, de
   cuál.
2. 🟡 **Dudas a decidir** — una pregunta clara por fila (nunca «qué pasa» separado de «qué hacer»:
   la pregunta tiene que poder leerse en voz alta y entenderse sola); los avisos que no son preguntas
   reales NO van en esta hoja, se nombran en el RESUMEN nomás.
3. 🔵 **Solicitados para alta** — lo que no existe en el catálogo; columna «¿Se pide?» en blanco.
   **Ojo con las coincidencias automáticas de texto**: si un nombre pedido aparece como substring
   de un ítem ya cargado, puede ser la MISMA variante (hay que sacarlo de la lista) o una DISTINTA
   (color, medida — pasó con «Tela Milusos»: existe en verde, pedían amarillo). Nunca marcar «ya
   está» solo por el texto: marcarlo en amarillo como advertencia a confirmar, nunca en verde como
   certeza.
4. 🟢 **Ya están en TIMBÓ** — lo que el servicio ya tiene cubierto, agrupado por el código que
   comparten; solo para mostrar, sin columnas de decisión (no hay nada que resolver).

**Para aplicarlo con el próximo servicio**: decirme «hagamos lo mismo con <servicio>» — repito estos
3 pasos partiendo de su control-altas-<llave>.xlsx. El trabajo manual de clasificar `USAR`/`ALTAS`/
dudas/grupos no se automatiza (cada servicio tiene artículos distintos); lo que sí se reutiliza es
esta estructura y los scripts base como plantilla.

## «Timbó paso a paso» (23/11/2026, deployado en `8ee7e9d`)

Copia del curso oficial del Aula Virtual (course/view.php?id=1486, edición 2026_2) en `/timbo-paso-a-paso`
(`templates/curso_timbo.html`, datos en `app/recursos/curso_timbo.json`, PDF y portada en
`static/docs/timbo-paso-a-paso/`). Videos y Genially quedan como enlaces (igual que en el curso). Chequeos de
lectura y evaluación final con `quiz.js`, textuales de las revisiones de la usuaria, con la respuesta correcta
oficial. No se copiaron foros (mensajes de terceros) ni la encuesta. El curso pide login: se bajó desde el Chrome
de la usuaria. Menú del portal: Inicio, Recursos, Timbó paso a paso, Mis consultas, Tengo una duda (al final,
pedido de la usuaria). Si cambia la edición del curso, rehacer el JSON y los PDF.

## Estado al 16/11/2026 (deployado: servidor y `main` al día)

**Reglas nuevas de la usuaria (16/11), además de las de arriba:**
- **Nada que no esté chequeado como oficial, en TODO el centro.** Cada
  frase normativa u operativa se coteja con el texto oficial (bajar el PDF
  y buscar el punto). No deducir ni completar con sentido común. Lo que no
  tiene respaldo se saca o queda solo en /admin. Ya aparecieron errores así:
  garantía de impugnación "150%" (el Pliego Único dice 3%) y "una persona
  puede tener más de un rol" (la Circular UG 7/2026 no lo dice).
- **Todo formulario o documento que se nombre va con su link oficial.**
- Los manuales y videos de miHospital cuentan como fuente oficial.
- Mostrar en local antes de subir; la usuaria decide cuándo se deploya.

**Cómo funciona "solo lo oficial" en el sitio público:**
- `app/recursos/__init__.py`: `es_publico(estado)` (confirmado o
  discrepancia), `glosario_publico()` y `algoritmo_publico()` filtran lo
  pendiente, didáctico o de práctica. En /admin se ve todo. Las plantillas
  usan `oficial(estado)` (lo da el context processor de `ui/routes.py`).
- `OCULTOS_PUBLICO = {"simulador", "checklists"}`: dan 404 en el sitio y
  siguen en /admin. (Los "Modelos de mensajes" se volvieron a mostrar por
  pedido de la usuaria.)
- Los importadores no cargan los casos con `verificado: False`.
- `tests/test_recursos.py::test_sitio_publico_solo_muestra_lo_verificado`
  controla que no quede nada pendiente o didáctico en las páginas públicas.

**Lo nuevo del 16/11:**
- Inicio con "¿Qué necesitás hacer hoy?" (9 accesos directos), Recursos
  plegado (botón desplegable, barra lateral y "Ir a otro recurso"), un solo
  glosario (el de cada tema redirige al Diccionario filtrado), buscador
  global que incluye Recursos, "¿Te sirvió esta página?" (votos en
  /admin/estadisticas), "Revisado al…", ícono de la pestaña.
- Recursos: Roles corto (tarjetas + matriz + "Ver más"), **Montos y topes
  2026** (copia de la Circular SCyGB 01/2026), **Para proveedores**
  (requisitos, RUPC, paso a paso con las guías y videos oficiales, mensaje
  para copiar), **Ficha A4 para asignar roles** (`/recursos/roles/ficha`;
  PDF en `timboDocumentacion/capacitacion/`), formularios **CD-01 a CD-05**
  en el Diccionario.
- `app/static/js/topes.js`: en todo el sitio, "monto menor al tope",
  "licitación privada", etc. muestran el tope al pasar el mouse
  (`recursos.topes()`), los formularios (CAByS, CD-01 a CD-04, Pliego
  Único) se vuelven link oficial (`recursos.enlaces_oficiales()`; CAByS y
  CD abren TIMBÓ en tramites.santafe.gob.ar porque se crean adentro) y las
  direcciones santafe.gob.ar/gov.ar escritas como texto quedan clickeables.
- Solo en /admin: **Flujos paso a paso** (`/admin/recursos/flujos`) y el
  **Gráfico de flujo** en SVG (`/admin/recursos/grafico`,
  `app/recursos/grafico.py`).
- Biblioteca nueva: Circular UG TIMBÓ 2/2025 (compras directas 100%
  digitales), videos oficiales de compras directas, guías para
  proveedores, manuales del Firmador Digital Web.
- **Seguridad del servidor aplicada** (`scripts/servidor/aplicar_seguridad.sh`):
  base y copias con permisos 600 en `/var/www/timbo-capacitaciones/copias`,
  copia diaria a las 3:15 (14 días) y pip-audit el día 1 de cada mes
  (resultado arriba en /admin), nginx sin versión y con límite de intentos
  en `/admin/login`. Sin contraseña extra en /admin (la usuaria no quiso).
- **Copia en la PC:** tarea de Windows "Centro de Aprendizaje - copia de la
  base" (10 h) corre `scripts/traer_copia.sh` → `D:\Bere\Copias\timbo-capacitaciones`.
  En otra PC hay que crearla de nuevo (PowerShell como administrador, ver
  el script) si se quiere ahí también.

**Deploy:** `git push origin integracion-deploy:main` y después, aparte,
`tr -d '\r' < scripts/deploy_servidor.sh | ssh -i ~/.ssh/timboheep_ed25519 -p5440 root@138.36.238.175 'sh -s'`.
El script hace copia, pull, dependencias, los 5 importadores, batería del
chatbot (88/88), reinicio y controles. El clasificador de permisos suele
bloquear que Claude corra el deploy: lo corre la usuaria con `!` (un
comando por mensaje: si se pegan dos juntos, el segundo no corre).

**Transcripciones de videos:** `timboDocumentacion/transcripciones/` (no
se sube a git: nombran a participantes). Se regeneran con yt-dlp
(`--extractor-args "youtube:player_client=web_embedded"`, y para los que no
salen, `player_client=ios`) y `scripts/vtt_a_texto.py`.

**Verificación frase por frase (16/11, en curso):** el registro está en
`timboDocumentacion/VERIFICACION_LECCIONES.md`. Tandas 1 (proveedor) y 2
(compras directas): hechas. **Tanda 3 (gestión interna): van 10 de 17**
(quedan 7: las de Gestor/Supervisor/Evaluador y "notificar-proveedor",
bloqueadas por ahora porque no se pudieron bajar subtítulos de YouTube —
yt-dlp devuelve "Only images are available" con varios clientes). Esta
tanda encontró y corrigió 4 atribuciones de rol que contradecían la
Circular UG TIMBÓ 7/2026 (el Supervisor carga los actos de adjudicación y
"sin efecto", no el Gestor). Lista de lo que falta y las fuentes en ese
archivo. Copia de la memoria de Claude de esta PC: `timboDocumentacion/memoria_claude/`.

**Deploy 16/11 (commit `484777d`): servidor y `main` al día.** Además de
lo de la tanda 3: se sacaron del nomenclador las 89 filas de "Pedido 1984
- Microbiología" (quedan las 1000 del nomenclador interno completo), el
inicio del portal se simplificó (se sacó "¿Qué necesitás hacer hoy?",
queda "Elegí un sistema" + Recursos) y en `/admin/estadisticas` se
agregaron "Todas las búsquedas" y "Todas las preguntas al asistente" (antes
solo se veían las que no tuvieron resultado). Batería del chatbot: 88/88.

**Sigue (punto 2):** verificar frase por frase las lecciones de TIMBÓ
Compras (empezando por proveedor: las 8 guías ya están en texto), después
Recursos y el diccionario, TIMBÓ (Expedientes) y miHospital; a cada
formulario, su link oficial. Pendientes institucionales: aplicación de la
URC al hospital, vigencia del RUPC, quién autoriza los roles, si una
persona puede tener más de un rol, Convenio Marco en TIMBÓ (la intervención
de la SCyGB en otras causales quedó resuelta el 16/11: Dec. 652/2020 y Disp. 282/16), "Territorio 5.0" (lección de compra directa:
falta identificar la norma).

## Segunda etapa (15/11/2026) — deployada el 16/11

- **Seguridad** (`timboDocumentacion/AUDITORIA_SEGURIDAD.md`, `app/seguridad.py`,
  `tests/test_seguridad.py`): límites de intentos, sin contraseña por
  defecto, cookies seguras, CSP con nonce (no usar JS en línea: los
  `onsubmit`/`onclick` van en `admin.js` con `data-*`), Flask 3.1.3. Al
  deployar: `pip install -r requirements.txt`. Pendientes en el servidor
  (con autorización): `chmod 600` a la base y las copias, `server_tokens
  off` y `limit_req` en nginx.
- **Investigación** (`timboDocumentacion/INVESTIGACION_SEGUNDA_ETAPA.md`):
  fuentes, confirmado y pendiente.
  - Hay **dos "Circulares 03/2026"**: la UG TIMBÓ (obligatoriedad) y la
    SCyGB (URC y mesa de ayuda).
  - Hay una discrepancia sobre la vigencia del RUPC.
  - El control de la URC en el hospital queda pendiente.
- **Recursos** (`/recursos` en el sitio y `/admin/recursos`): roles y
  alcances, circuito, glosario de todos los temas, biblioteca y
  nomenclador. Datos en `app/recursos/*.json`, con estado (confirmado,
  didáctico, práctica, pendiente o discrepancia) y fuentes por id de la
  biblioteca. Plantillas en `templates/recursos/`, compartidas entre el
  sitio y el panel.
- **Capacitación** (privado, `/admin/capacitacion`): guía de la primera
  clase, material para participantes y presentación de 20 diapositivas
  (`app/recursos/archivos/`, se descarga solo con sesión). Para
  regenerarla: `timboDocumentacion/capacitacion/generar_presentacion.js`
  (pptxgenjs). El PDF se exporta con PowerPoint.
- **15/11, segunda tanda (local):**
  - algoritmo "¿Qué camino sigue una compra?", con las ramas A a E (`algoritmo.json`);
  - simulador con 6 escenarios (`simulador.json`);
  - checklist por procedimiento;
  - diccionario A–E (`glosario.json`);
  - plazos, a quién preguntar, modelos de mensajes y estados (`herramientas.json`);
  - modo capacitadora (`/admin/capacitacion/modo-capacitadora`) y modo participante (`/recursos/aprender`).

  `tests/test_recursos.py` valida fuentes y caminos.
- **Faltan:**
  - ~~el inventario exhaustivo y la matriz de trazabilidad~~: hechos (`/admin/inventario`, ver 30/11 arriba);
  - capacitación: "qué se hace en cada sistema" (`/recursos/sistemas`), la
    matriz de responsabilidades (en Roles), "explicame este paso"
    (`/recursos/explicame`) y la evaluación final (simulador, 12 preguntas)
    quedaron hechos el 15/11 y se revisaron con capturas el 30/11 (bien);
  - ~~las fichas FP~~: tanda 1 hecha el 30/11 (`/admin/capacitacion/fichas`, `app/recursos/fichas_fp.json`,
    `recursos.fichas_fp()`): FP-01 a FP-12 = las 12 guías oficiales de la Biblioteca de Procedimientos (texto en
    `simulador_timbo.json` → guias), cada paso con área, marca «Expediente electrónico» y «También en SIPAF» solo donde
    la guía lo nombra; imprimibles. Licitación/Concurso no tienen guía oficial con paso a paso: sin ficha.
  - ~~el examen profesional~~: hecho el 30/11 (`/admin/capacitacion/examen-profesional`,
    `app/recursos/examen_profesional.json`, `static/js/examen.js`): 28 casos de un hospital en 7 áreas, cada uno con
    la cita exacta (Circ. UG 7/2026, 2/2026, 8/2026, 1/2026, 3/2025, 9/2026; Circ. SCyGB 3, 4 y 6/2026; Res. 110/2026;
    Res. ME 73/2026), cotejados contra el texto oficial. Examen completo o por área, casos y opciones al azar,
    corrección recién al entregar, resultado por área e imprimible. Sin nota de aprobación (no hay una oficial).
  - ~~Leer el art. 116 de la Ley 12.510~~: leído (arts. 114 a 126, ver biblioteca).

## Pendientes (actualizado 2026-11-14)

Contenido:
1. ~~Lección de contrataciones directas por urgencia o por proceso
   desierto~~ — hecha: `directa-urgencia-o-desierto` (Gestión interna),
   armada con el texto completo de la Circular UG TIMBÓ 8/2026. Los nombres
   de las opciones en pantalla para estos casos no están relevados (la
   lección lo avisa): confirmarlos con Compras.
2. Montos de "¿Qué procedimiento corresponde según el monto?": actualizarlos
   cada año con la circular nueva de la SCyGB.
3. ~~"Atención Virtual ¿Cómo lo hacemos?"~~: hecho el 14/11.
4. ~~Texto hablado de la Clase 01 de Compras (7rIDyLtWlHM)~~: transcripto el
   16/11 con faster-whisper "small" limpiando antes la voz con ffmpeg (receta en
   la sección 4.1 de FAQ_SOPORTE_TIMBO.md). Lo nuevo quedó en "Hacer una compra".

Para confirmar con personas del hospital:
5. Compras: los nombres exactos de botones del lado del hospital en "Hacer
   una compra" (salen de los videos y circulares; la lección lo avisa), y si
   les aplica el control de la URC (Circular SCyGB 03/2026, dirigida a la
   Administración Central).
6. RRHH: si ya rige el domicilio digital para el personal.
7. Consultas abiertas de los chats: ~~SIN sin "comenzar una carga"~~ (resuelta
   el 16/11 con el video oficial SDAEZ_4rjZo: Ingresar → Cargar → Comenzar una
   carga; si no aparece, bibliotecanormativa@santafe.gob.ar), numeración de
   decisorios (para resoluciones en AAR el número lo pone TIMBÓ al protocolizar,
   Circ. UG 2/2024; falta saber si el decisorio del hospital va por AAR), documentos HTML→PDF y servidor propio para los
   videos. Cuando haya respuesta, pasar a `verificado: True` en
   `scripts/importar_faq_chats.py`.

Técnico:
8. ~~Test que fallaba a veces~~: corregido el 14/11.
9. Pulido final de UI/UX. Hecho el 14/11:
   - Caja "¿Qué necesitás hacer?" en el inicio de cada tema. Las preguntas
     escritas ahí y los botones abren el chatbot ya respondiendo.
   - En el celular: tarjetas en fila, tablas que bajan de línea y chatbot
     casi a pantalla completa.
   El 15/11, en el resto de las páginas:
   - "Tengo un problema": tarjetas plegables, con buscador. El link del
     chatbot abre la situación justa (`#s-<slug>`). Solo se marca "Sin
     confirmar".
   - "Quiero hacer": tareas agrupadas por módulo.
   - Formularios con margen interno y campos sin el hueco del ícono: solo
     los `.input` dentro de `.input-wrap` dejan lugar para el ícono.
   - Nomenclador: de a 30 artículos.
   Las capturas se sacan con Chrome headless por CDP (Node 22, sin
   dependencias), con el servidor local levantado solo para eso.

## Estado (2026-11-12)

Hecho:
- Los 3 temas completos (miHospital, TIMBÓ Expedientes con Licitaciones y
  Compras, TIMBÓ Compras).
- Consultas con estado, estadísticas de uso, buscador global, migraciones
  con Alembic.
- Relevamiento de preguntas frecuentes de los chats de soporte:
  `timboDocumentacion/FAQ_SOPORTE_TIMBO.md`.

Pendiente (ver también la sección 3 de FAQ_SOPORTE_TIMBO.md y el README):
1. ~~Ver a mano 3 videos que YouTube no dejó procesar~~ — resuelto 2026-11-13:
   se miraron **tSYfZ3yVE58** (documento embebido) y **Wb4ZRvB3YSo** (registro
   de proveedor, sin subtítulos; se leyó visualmente paso a paso) directo en
   el navegador y se agregaron como tutoriales nuevos a
   `scripts/content_timbo_compras.json`: `ver-documentos-embebidos` (categoría
   `ofertar`) e `inscribirse-como-proveedor-rupc` (categoría `primeros-pasos`,
   primero en el orden — es el paso previo real a "requisitos"). Sumaron
   también 2 tareas y 2 términos de glosario (RUPC, Documento embebido).
   Reimportado y verificado: 12 tutoriales, 22 términos, 12 tareas.
   ~~Quedan pendientes los otros 2 de la lista~~ — resuelto 2026-11-13 (2):
   se miraron también **Yp3TIlDxpms** (49 min, capacitación en vivo completa)
   y **JJExl9hnYbo** (35 min, ídem), ambos con transcripción completa. Como
   se esperaba, la mayor parte se solapaba con los videos cortos ya cargados,
   pero salió información nueva y concreta que no estaba:
   - ID Ciudadana tiene que estar en **nivel 2** (no alcanza con crearla
     nomás) — se sube con foto de DNI, ARCA o la app Mi Argentina.
   - El domicilio digital tiene la **misma validez legal** que el domicilio
     físico.
   - Santa Fe no tiene identidad digital de personas jurídicas/UTE: quien
     oferta siempre es una persona física que acredita representación
     (contrato social o poder especial) — esto no estaba cubierto para nada.
   - Los decimales se cargan con **coma, no punto** (con punto se pierde el
     decimal) — error común, nuevo.
   - Los anexos solo aceptan **PDF** (nada de ZIP ni imágenes), con un tope
     de **45 MB** por oferta; los documentos embebidos sin descarga previa
     entran en vigencia recién el 21/09.
   - Se puede marcar un requisito como "vigente en el Registro Único de
     Proveedores" en vez de adjuntarlo (si no está vigente ahí, te lo piden
     como subsanación), y se pueden cargar ofertas alternativas por renglón.
   - Garantía de impugnación: habitualmente **150%** del valor de la oferta;
     plazo para revisar competidores: 2 días hábiles administrativos + 1 de
     gracia (igual que en el mundo papel).
   - Mail de soporte: **timbocompras@santafe.gob.ar**.
   Todo esto se sumó ampliando los tutoriales `requisitos`,
   `completar-y-presentar`, `impugnaciones` y `ver-documentos-embebidos` (no
   se crearon tutoriales nuevos, ya estaba el lugar natural para cada dato) y
   se agregaron los 2 videos largos como referencia ampliada donde correspondía.
   Sumó además 2 situaciones nuevas (precio mal cargado por el punto decimal,
   cómo ofertar en nombre de una empresa/UTE), 2 tareas y 1 término de
   glosario (Acreditación de representación). Reimportado y verificado:
   12 tutoriales, 23 términos, 7 situaciones, 14 tareas.
   Lista completa: https://www.youtube.com/playlist?list=PLJKcMr5XTsSc5jJV-Uszw7OXCzG3LwG76

   **Búsqueda exhaustiva 2026-11-13 (3) — lado Compras Directas / gestión
   interna del hospital.** El canal de YouTube "Secretaría de Gestión
   Pública" tiene muchas más playlists de las que se habían mirado (Timbó
   Rendiciones, APP-TimboCompras, Edición MS-Compras, Santa Fe Evalúa,
   Timboteca con 26 videos, Timbó para la Reforma, etc. — ver
   `@SecretariadeGestionPublica/playlists`). Se encontró un circuito
   **completamente nuevo y no cubierto en ningún JSON**: la compra directa
   por monto menor al tope, que NO pasa por TIMBÓ Compras (licitaciones)
   sino que se tramita dentro del expediente electrónico con un documento
   oficial especial, el **CD-01** (hay CD-01 a CD-04 para las distintas
   etapas, y un CD-05 que es nota de rechazo). Fuente: transcripción
   completa de **QH7zvgZ7sbQ** ("Gestión Timbó. Capacitación en Compras
   directas a través de la plataforma digital.", 70 min) más el video corto
   **BzxCGnsajmw** ("Gestión de pago para compras directas"). El video corto
   **b76RDFmcV3c** (CD-01) no tiene transcripción ni se pudo mirar bien a
   mano (autoplay lo interrumpía constantemente) — queda pendiente si se
   quiere profundizar más.
   Se creó la categoría nueva `compras-directas` en
   `scripts/content_timbo_compras.json` (se evaluó ponerla en
   `content_timbo_expedientes.json` por ser técnicamente un Documento
   Oficial del módulo de Expedientes, pero se decidió dejarla en
   TIMBÓ Compras por audiencia y descubribilidad: la busca el mismo
   personal de Compras/Mesa de Entradas que ya usa ese tema) con 3
   tutoriales: `que-es-compra-directa`, `generar-formulario-cd01` y
   `armar-expediente-y-pase`. Incluye datos operativos concretos: nombre
   exacto del trámite a caratular, marco normativo (inciso 1 art. 116 Ley
   12.510 y Decreto 1104), cómo generar el CD-01 como Documento Oficial con
   firma conjunta, diferencia entre documento incorporado/informativo,
   límite de 50 MB por archivo (solo PDF, nunca escaneados), cómo vincular
   el CD-01 ya firmado al expediente, cómo hacer el pase, y que un
   documento incorporado no se puede eliminar (solo subsanar). Sumó 3
   términos de glosario (CD-01, Gestión Directa por Monto Menor al Tope,
   Documento informativo), 3 tareas y 1 situación nueva.
   Reimportado y verificado: 15 tutoriales, 26 términos, 8 situaciones,
   17 tareas (sobre la base que ya traía los cambios de la sección anterior).
   **No se tocó** `content_timbo_expedientes.json` en esta pasada (otro
   trabajo en paralelo estaba sobre ese archivo). Quedó identificado pero
   sin revisar en detalle: la serie corta "Paso 01" a "Paso 04" (¿cómo
   iniciar/aprobar/evaluar/preadjudicar una licitación?, ~7 meses, más nueva
   que las Clases 01-03) y "Clase 02 - Confección de Pliego..." (1:06:01,
   la que le faltaba a la numeración Clase 01/03 ya cargada) — es altamente
   probable que sean puramente redundantes con la categoría
   `licitaciones-compras` ya cargada (mismos pasos, mismas imágenes), pero
   no se confirmó. Si se quiere cerrar del todo, agregarlos como referencia
   de video a esos tutoriales ya existentes.
   **Búsqueda exhaustiva 2026-11-13 (4) — lado TIMBÓ Expedientes / Atención
   Virtual / ID Ciudadana (trabajo en paralelo al punto anterior, mismo
   canal).** Se armó el catálogo completo del canal "Secretaría de Gestión
   Pública" (81 videos, 11 playlists — ver `@SecretariadeGestionPublica/videos`
   y `/playlists`: Timbó Rendiciones, Enlace Digital, Timboteca con 26 videos,
   Timbó para la Reforma con 13, etc.). El hueco más grande encontrado: casi
   todo el contenido de `content_timbo_expedientes.json` está narrado del
   lado del **agente/oficina**, pero el canal tiene varios videos del lado
   del **ciudadano** que no tenían ningún equivalente en el tema:
   "¿Cómo crear tu ID Ciudadana?" (transcripción completa obtenida),
   "¿Cómo realizar una gestión online en Atención Virtual?" (sin transcripción,
   relevado con screenshots), "Atención Virtual ¿Cómo lo hacemos?" (sin
   transcripción, resultó ser del lado agente — no se profundizó),
   "¿Cómo adherirme al Domicilio Digital en Atención Virtual?", "Consultar un
   Expediente mediante Atención Virtual", "Solicitud de registro en el SIPREC
   por Atención Virtual" y "Presentación de Oficios ante el Registro Civil
   por Atención Virtual" — estos últimos 4 quedaron identificados por título
   pero **sin mirar en detalle** por la limitación de abajo.
   Se agregó el tutorial nuevo `crear-id-ciudadana` (categoría
   `primeros-pasos`, con el detalle completo: URL real
   www.santafe.gob.ar/portalciudadano, que no coincide con la que ya estaba
   en `content_timbo_compras.json` — revisar cuál es la vigente —, 3 formas
   de registro, requisitos de contraseña, cómo adherir el domicilio digital,
   y las 3 formas de recuperar la contraseña + teléfono 0800-770-801) y
   `hacer-tramite-como-ciudadano` (categoría `atencion-virtual`, aclarando
   la diferencia de perspectiva con el resto del módulo). Se amplió la
   situación `olvide-mi-contrasena` con el detalle de recuperación y se sumó
   el término de glosario "Portal Ciudadano". Reimportado y verificado:
   42 tutoriales, 25 términos, 20 situaciones, 33 tareas.
   🔴 **Limitación encontrada — no usar dos forks de navegador en paralelo
   sobre el mismo canal/playlist.** Este trabajo corrió al mismo tiempo que
   el del punto anterior (ambos usando `claude-in-chrome`) y las pestañas
   se pisaron entre sí varias veces (navegaciones de un fork aparecían en la
   pestaña del otro, y `tabs_create_mcp`/`tabs_context_mcp` con
   `createIfEmpty` a veces recreó el grupo completo y tiró el tab del otro).
   Por eso quedaron sin revisar en detalle los 4 videos cortos de Atención
   Virtual mencionados arriba, y el video "Atención Virtual ¿Cómo lo
   hacemos?" (8:45) solo se miró parcialmente. Si se retoma, hacerlo de a
   un fork de browser por vez, o en sesiones separadas.

   ~~Limitación de arriba~~ — resuelto 2026-11-13 (5), trabajando solo (sin
   otro fork tocando el navegador a la vez):

   - **URL de ID Ciudadana, resuelta.** Confirmado en la transcripción de
     "¿Cómo crear tu ID Ciudadana?" (se repite 3 veces) y navegando a ambas
     URLs reales: **www.santafe.gob.ar/portalciudadano** es el punto de
     entrada oficial para crear la cuenta (tiene el botón "Crear cuenta");
     `santafe.gob.ar/idciudadana/...` existe y funciona, pero es para otra
     cosa — **editar datos de una cuenta que ya existe** (aparece como
     link "si tus datos son incorrectos, entrá a santafe.gob.ar/idciudadana"
     dentro de los trámites de Atención Virtual). Se corrigió
     `content_timbo_compras.json` (tutorial `requisitos`) para que use
     `portalciudadano`, igual que ya tenía `content_timbo_expedientes.json`.
   - **Los 4 videos cortos, revisados.** "¿Cómo adherirme al Domicilio
     Digital en Atención Virtual?" (gV_qoxpmAjE) y "Consultar un Expediente
     mediante Atención Virtual" (M2AUtzccRyI) no tenían transcripción —se
     miraron a mano con scrub de video (`currentTime` por JS) y capturas—;
     salieron dos más que no estaban identificados: "Solicitud de registro
     en el SIPREC por Atención Virtual" (XyDulXhA2d0) y "Presentación de
     Oficios ante el Registro Civil por Atención Virtual" (5fTbgJH5Ru8),
     tampoco con transcripción, mismo método. Datos nuevos encontrados:
     - Si la ID Ciudadana está en **nivel 1**, Atención Virtual la rechaza
       con el mensaje exacto "Nivel incorrecto: Usted tiene nivel 1 de
       idCiudadana, para el servicio que desea ingresar debe contar con
       nivel 2 o superior" + botón "Subir nivel" (4 formas: DNI, Mi
       Argentina, Token, AFIP/ARCA).
     - El **Domicilio Digital es obligatorio** para usar Atención Virtual:
       si no está adherido, aparece automáticamente la pantalla "No te
       encuentras adherido" con el texto legal completo y botón
       "Adherirme" → pide correo (de los ya cargados en ID Ciudadana, o
       agregar uno nuevo entrando ahí), celular y aceptar términos.
     - El login de Atención Virtual acepta **CUIL, email o IUP** como
       usuario (IUP: término nuevo de glosario).
     - El buscador de "Nuevo trámite" sugiere por nombre (ej. "SIPREC" →
       "Solicitud de registro en el Sistema Provincial de Capturas,
       Secuestros y Paraderos"); si no aparece el trámite buscado, hay un
       catálogo completo en **santafe.gob.ar/tramites**.
     - Antes de arrancar cualquier trámite, una pantalla "Datos del
       trámite" muestra los datos de contacto ya cargados y el link para
       corregirlos (ver URL de ID Ciudadana arriba).
     - Al consultar el expediente generado: tabla con Nombre/Usuario y
       fecha/Referencia/Orden (carátula, formulario, constancias) más una
       sección aparte "Documentos enviados" con lo que el ciudadano fue
       adjuntando después.
     Todo esto amplió el tutorial `hacer-tramite-como-ciudadano` (categoría
     `atencion-virtual` de `content_timbo_expedientes.json`), sin crear
     tutoriales nuevos. Sumó 1 situación (`nivel-incorrecto-atencion-virtual`),
     2 términos de glosario (IUP, SIPREC) y 2 tareas. **"Atención Virtual
     ¿Cómo lo hacemos?" (8:45) sigue sin profundizar** — ya se había
     confirmado que es del lado agente, de menor prioridad para este hueco
     del lado ciudadano.
     Reimportado y verificado: `content_timbo_expedientes.json` → 42
     tutoriales, 27 términos, 21 situaciones, 35 tareas.
     `content_timbo_compras.json` → 16 tutoriales, 27 términos, 8
     situaciones, 17 tareas (solo cambió la URL, no el conteo).
2. ~~Consultas abiertas en los chats~~ — pasó a "Pendientes (actualizado
   2026-11-13)", más arriba.
3. ~~Conseguir y cargar las guías PDF de artículos o nomenclador SIPAF~~ —
   hecho. Desde el 15/11/2026 se usa solo la guía oficial en 4 pasos
   (`como-solicitar-alta-de-articulos.pdf`). La de "Búsqueda Nomenclador
   SIPAF" se borró porque no es la oficial: no volver a cargarla.
4. Pulido final de UI/UX — pasó a la lista de arriba.

## Equivalencia de artículos (cerrado 2026-11-13)

Sección nueva bajo "Recursos" (junto a "Documentación oficial") en
TIMBÓ Compras: traduce el nombre libre con el que se pide un artículo en
el sistema interno de compras del hospital al código/nombre del Catálogo
WEB oficial de la Provincia, que es el que hay que usar para cargar la
gestión en TIMBÓ Compras. Modelo `EquivalenciaArticulo`
(`app/models/equivalencia_articulo.py`), ruta pública
`/temas/<tema_slug>/equivalencias` (`app/ui/routes.py`), template
`equivalencias.html` (buscador + lista con badge de confianza), semilla
en `scripts/equivalencias_articulos.csv`, importador
`scripts/importar_equivalencias.py`.

Las 89 filas del Pedido 1984 (Microbiología) quedaron completas: no a
mano en el navegador, sino cruzando el nombre de cada artículo contra
`infoTimbo/Catalogo_WEB_al_13112026.csv` (descarga completa del catálogo
oficial, 17.818 filas, columnas separadas por `|`) con un script de
coincidencia de palabras clave — mucho más rápido y confiable que buscar
ítem por ítem en `gestionesdecompras`. Se hicieron **tres** pasadas de
revisión manual (no solo automática) fila por fila, pedido explícito de
la usuaria de dejarlo "lo más completo posible":
1. Primera pasada automática + revisión de las "dudosa" (antibióticos
   combinados con ácido clavulánico/sulbactam, sinónimos de laboratorio,
   errores de tipeo del catálogo) → subió 2 a "alta", corrigió 30.
2. Segunda pasada sobre los "sin_match" con sinónimos técnicos más
   amplios no probados antes (anaerobiosis, sorbitol/O157, Stuart, LAM/
   tuberculosis, papel indicador de pH de rango amplio) → subió 6 más
   (1 a "alta": el escobillón con medio Stuart calzaba exacto; 5 a
   "dudosa").
3. Se completó la nota de los "sin_match" que quedaban sin explicación,
   para que cada uno declare qué sinónimos se buscaron y por qué no hay
   nada razonable (ej. "safranina", "decolorante/alcohol cetona",
   "micoplasma", "agar chocolate" no existen en absoluto en el catálogo).
Resultado final: **19 "alta"** (match exacto), **57 "dudosa"** (hay un
ítem candidato pero sin coincidencia perfecta — ver columna `notas` del
CSV para el motivo puntual de cada uno; 29 de estas 57 son los distintos
antibióticos de la familia BLISTER, para los que el catálogo solo tiene
el ítem genérico "MONODISCOS PARA ANTIBIOGRAMAS" sin discriminar por
antibiótico salvo 2 excepciones ya resueltas como "alta"), **13
"sin_match"** confirmado, cada uno con nota de qué se buscó (puede hacer
falta pedir la incorporación de un ítem nuevo al catálogo para estos
13). Si aparece un pedido nuevo, repetir este método (cruce contra el
CSV del catálogo + revisión manual de las dudosas y sin_match con
sinónimos técnicos del dominio, no búsqueda manual en el navegador desde
cero) salvo que la descarga del catálogo haya quedado desactualizada.

**Ampliado el 13/11 con el nomenclador interno completo**
(`infoTimbo/articulos.csv`, 1000 filas, no solo el Pedido 1984). Mismo
método (cruce contra `Catalogo_WEB_al_13112026.csv`), pero a esta escala
no se revisó cada fila a mano — se usó un script de matching automático
más elaborado que el del Pedido 1984, con dos reglas duras agregadas
después de encontrar errores en una muestra:
1. Los números (dosis de medicamento, calibre de sutura/sonda/tubo) se
   comparan como tokens completos ("3-0" ≠ "0" suelto) — sin esto,
   "ESPIRONOLACTONA 100 mg" matcheaba con "50 MG" por tener el resto del
   texto parecido.
2. "con" / "sin" nunca se tratan como palabras de relleno — sin esto,
   "con aguja" matcheaba con "sin aguja" (la negación se perdía).
Con ambas reglas: un ítem solo sube a "alta" si tiene cobertura total de
palabras clave, similitud de texto alta, Y los números coinciden exacto.
**Las "alta" del nomenclador ya se revisaron a mano, línea por línea
(pedido explícito de la usuaria)** — las 357/361 que había tras el
matching automático, leídas completas (no muestreo). Antes de esa
lectura se agregaron dos reglas automáticas duras más (ambas a partir de
errores reales encontrados en una muestra):
- Forma/vía especial: "SL" (sublingual), "LP"/"AP" (liberación o acción
  prolongada — se tratan como sinónimos), "VAG" (vaginal) y "rectal" no
  pueden ser intercambiables aunque el resto del texto coincida.
- Unidad de dosis como token (ya existía desde el Pedido 1984).
Con esas reglas puestas, la lectura manual completa encontró 6 errores
más que ningún script iba a atajar solo: el pedido pedía un fármaco
**solo** y el único ítem del catálogo era la **combinación en dosis
fija** de ese fármaco con otro (abacavir+lamivudina, fentanilo
+droperidol, timolol+pilocarpina), o una vía distinta no capturada por
las reglas (isosorbide SL↔LP, metronidazol oral↔vaginal, pramipexol
sin especificar↔LP) — las 6 bajaron a "dudosa" con nota explicando el
motivo exacto. Tasa de error real tras las reglas automáticas: ~1,7%
(6 de 357) — bajo pero no cero, por eso vale la pena la lectura manual
en vez de confiar ciegamente en el script.

Las 1000 filas del nomenclador llevan `origen = "Nomenclador interno
completo"` (vs. `"Pedido 1984 - Microbiologia"`) y la nota incluye
`[cod. interno NNN]` para rastrear el artículo original — se puede
filtrar por origen en la UI pública y en el artifact. Resultado final
(1089 filas = 89 del Pedido 1984 + 1000 del nomenclador, ambos con sus
"alta" ya revisadas a mano): **374 "alta"**, **701 "dudosa"**, **14
"sin_match"**.

**Las 644 "dudosa" del nomenclador también se revisaron a mano, completas
(no muestreo) — 2026-11-13.** Fue la pasada más grande: se leyó el archivo
entero y se corrigieron errores sistemáticos que ningún umbral automático
iba a atajar solo. Patrones encontrados, cada uno con docenas de casos:
- **Insumos con marca comercial** (Abbocath, Kertz, Peezer, Argyle, etc.)
  matcheando por palabras genéricas ("descartable", "x1 unidad") contra un
  producto de función clínica totalmente distinta — ej. catéter IV
  matcheado con catéter urinario externo, "tubo de Kertz" con tubo de
  centrífuga de laboratorio, sensor de oximetría con memoria RAM.
- **Medicamentos con el fármaco completamente distinto** al candidato — el
  matching por palabras clave eligió "lo menos malo" cuando no había
  ningún candidato real (Aciclovir↔Timolol, Azatioprina↔Olanzapina,
  Ciclosporina↔Clozapina, Ritonavir solo↔combinado con Lopinavir). Se
  armó una regla automática (`detectar_farmaco_distinto.py` en el
  historial de esta sesión): si la primera palabra del nombre del fármaco
  pedido no aparece en absoluto en el candidato, es señal fuerte de error
  — encontró 20 casos reales entre 34 candidatos sospechosos (el resto eran
  falsos positivos por plurales/sinónimos).
- **Diferencias críticas de concentración/dosis** que cambian el uso
  clínico (agua oxigenada 100 vol vs 10 vol, morfina 50x menos
  concentrada, penicilina 10x menos dosis).
- **Contradicciones de población o tipo** (neonatal vs adulto, estéril vs
  no estéril, con/sin aguja o balón) que el matching por palabras clave no
  detecta porque ambas palabras están "presentes" en algún lado del texto.
- Variantes **ortográficas del mismo fármaco** que en realidad SÍ eran
  buenos matches y estaban subvaloradas (Diazepan/Diazepam,
  Isoniacida/Isoniazida, Octreotide/Octreotida) — estas subieron a "alta".
Resultado de esta pasada sobre las 644: ~50 subieron a "alta", ~86
bajaron a "sin_match", el resto quedó en "dudosa" con nota mejorada donde
aplicaba. Total final (1089 filas): **424 "alta"**, **542 "dudosa"**,
**123 "sin_match"**.

**Las "sin_match" se revisaron a mano, dos veces.** La primera ronda
confirmó que el candidato que había (si lo había) era incorrecto y lo
sacó. La segunda ronda (pedido explícito de la usuaria: "revisá a mano
las sin_match de nuevo con esto") buscó si existía un candidato
**correcto** alternativo que el matching automático simplemente no había
encontrado por usar sinónimos o abreviaturas distintas. Esto resultó ser
un hallazgo grande: **~46 de las "sin_match" SÍ tenían un candidato
correcto en el catálogo** que el algoritmo de palabras clave nunca
encontró —
- Sinónimos de jerga hospitalaria no contemplados: "bigotera" = cánula
  nasal de oxígeno, "Urodrop" = catéter externo masculino, "Tuohy" =
  aguja/kit epidural, "papagayo" = orinal con asa.
- Nombres comerciales sin su equivalente genérico en la búsqueda:
  "Abbocath"/"Terumo" → "catéter intravenoso [calibre]G".
- **El hallazgo más serio: varios medicamentos (Adalimumab, Etanercept,
  Azatioprina, Amiodarona, Nistatina vaginal, Olanzapina, Atropina
  colirio, Ciprofloxacina, Clonazepam, Morfina) SÍ estaban en el
  catálogo con un match casi exacto, pero el algoritmo había elegido
  otro candidato completamente ajeno en su lugar** (ej. Aciclovir
  puntuaba más alto contra Timolol que contra el Aciclovir real del
  catálogo). Esto es un bug real del script de matching, no solo una
  limitación de cobertura — no se investigó la causa raíz en el código
  del script (quedó en el historial de esta sesión, no en el repo), pero
  vale la pena tenerlo presente: **el script de matching automático no es
  confiable al 100% ni siquiera para casos obvios**, cualquier "sin_match"
  merece una revisión manual con grep directo contra el catálogo antes
  de darla por perdida.
Las que siguen sin equivalencia tras ambas rondas tienen en `notas` el
detalle de qué se probó o por qué el candidato descartado era incorrecto.
Si se necesita alguno de estos artículos, la vía es pedir la
incorporación del ítem al catálogo oficial (ver el PDF "Guía en 4 pasos"
en Documentación oficial), no forzar una equivalencia aproximada.
Estado tras esta segunda ronda: **456 "alta"**, **556 "dudosa"**, **77
"sin_match"**.

## Página pública del nomenclador — rediseño 2026-11-13

A pedido de la usuaria ("sumamente UI/UX sencillo y fácil de entender",
"debe estar en el inicio"), se rehizo `equivalencias.html` desde cero:
3 tiles grandes (Listos para cargar / Confirmar antes de usar / Hay que
pedir que se agreguen) que funcionan como filtro al tocarlos, buscador,
selector de origen (Pedido 1984 vs Nomenclador completo), filas en dos
columnas ("Como figura en el pedido" / "Buscar en TIMBÓ como"), y el
paso a paso en 4 pasos (con link a Documentación oficial) que aparece
automáticamente al filtrar por "Hay que pedir que se agreguen". Todo el
filtrado es client-side (los 1089 ítems se mandan una sola vez como JSON
embebido vía `| tojson` — ver `ver_equivalencias` en `routes.py`), sin
recargar la página. Se agregó también:
- Una tarjeta "Nomenclador de artículos" en la portada del tema
  (`tema_inicio.html`), condicionada a `tema.equivalencias_articulos`,
  para que sea visible desde el inicio y no solo en el sidebar.
- El texto del sidebar pasó de "Equivalencia de artículos" a
  "Nomenclador de artículos" (`base.html`).
- Fecha de "Última actualización" (el máximo de `creado_en` de las filas,
  que coincide con la fecha del último `importar_equivalencias.py`
  porque ese script borra y recarga todo).
- Tarjeta "Nomenclador de artículos" también en el portal general
  (`portal_inicio.html`), debajo de las tarjetas de los temas (no
  arriba) — visible desde el `/` del sitio, no solo dentro de TIMBÓ
  Compras.
- Callout corto explicando "Confirmar antes de usar" (categoría
  "dudosa"), visible solo con ese filtro activo.
  🔴 **Bug real encontrado y corregido**: el callout usaba la clase
  `.callout` del sistema de diseño, que fija `display:flex` explícito —
  esto **anula el atributo HTML `hidden`** por empate de especificidad
  (gana la última regla de autor). El bloque quedaba siempre visible sin
  importar el filtro. Se corrigió agregando `#id[hidden]{display:none}`
  específico. Ojo con esto si se reusa `.callout` (o cualquier clase con
  `display` explícito) en otro lugar controlado por el atributo `hidden`
  vía JS — hace falta la misma regla de override.
- Se agregaron 2 PDFs más a Documentación oficial (misma carpeta
  `app/static/docs/timbo-compras/`): "Guía en 4 pasos..." y "Guía
  completa: búsqueda en el Nomenclador TIMBÓ y solicitud de artículos
  faltantes (paso a paso del formulario CAByS)" — este último es el
  instructivo detallado (6 páginas, con capturas reales del sistema) que
  complementa al resumen de 4 pasos.

## Buscador/chatbot: ahora indexa el Nomenclador

`app/services/buscador.py` → `construir_indice(tema)` agrega una entrada
por cada `EquivalenciaArticulo` del tema (`kind: "Nomenclador"`), indexando
solo nombre/bien/ítem específico (nunca las `notas`, que son texto libre
largo y ensuciarían el ranking con coincidencias espurias). Esto hace que
el buscador global, el buscador por tema, y el chatbot encuentren
artículos del nomenclador por nombre. `armar_respuesta_chatbot()` tiene
un caso nuevo para este `kind`: muestra el código si lo hay, avisa
"confirmá antes de usarlo" si es "dudosa", o "hay que pedir que lo
agreguen" si es "sin_match". Probado con `curl` contra
`/temas/timbo-compras/buscar.json`, `/buscar.json` (global) y
`/temas/timbo-compras/chatbot` (POST) — los tres funcionan.

## Nomenclador contra el Catálogo WEB completo (16/11/2026)

- El catálogo oficial completo se baja del Catálogo WEB con «Descargar Excel» sin filtros
  (`output.php?a=catalogo.get_csv`, 17.818 ítems, separado por `|`). No trae bodega.
- Los 936 renglones con código siguen existiendo y con el mismo texto.
- 34 renglones rojos tenían un candidato claro en el catálogo completo (butterfly, Kehr,
  Peezer, manguitos neonatales, lanreotida, cotrimoxazol, ortoftalaldehído, etc.): pasaron a
  amarillo con la nota "candidato encontrado el 16/11/2026… Confirmar antes de usar". Quedan
  30 rojos. Para repetir: bajar el catálogo y cruzar los rojos por palabras y medidas.
- Amarillos (16/11/2026): se cruzaron los 533 con el catálogo completo. En 119 había un ítem que
  coincide en medida o dosis con el pedido (sobre todo remedios con otra dosis, tubos
  endotraqueales, sondas, suturas y agujas): se cambió el código, siguen en amarillo con la nota
  "actualizado el 16/11/2026…". Se revisaron a mano; los dudosos quedaron como estaban.
- Estadísticas: desde el 16/11 no cuentan robots ni controles automáticos
  (`estadisticas.es_automatico`). Las vistas viejas mezclan robots (≈452 de 769) con personas.
- Rojos y amarillos sin medida (16/11/2026, noche): 25 amarillos sin medida apuntaban a un código
  de otra edad o tipo (pañales de niño con código de adulto, válvula espiratoria con "cemento
  biológico", etc.): se cambiaron y siguen en amarillo. Los guantes de látex apuntaban a un bien
  que el catálogo marca «NO UTILIZAR». El manguito neo Nº 5 y la cánula CPAP grande no existen en
  el catálogo: pasaron a rojo. Quedan 437 verdes, 531 amarillos y 32 rojos. Al reescribir notas,
  conservar el `[cod. interno N]` (se había perdido en 117 y se devolvió desde 85d04c6).
- Página del nomenclador: la búsqueda no distingue tildes ni orden de palabras y busca también
  por código; botón "Copiar" junto al código; las etiquetas dicen lo mismo que las tarjetas; las
  notas se muestran sin lo técnico ("match automatico…").

## Documentos oficiales leídos el 16/11/2026 (noche)

Se cruzaron las páginas de normativa de TIMBÓ (`/ms/timbo/normativa/`) y de Compras
(`compras.santafe.gob.ar/normativas/`) contra la biblioteca: 12 documentos nuevos (Circ. UG
1/2024, 2/2024, 3/2024, 1/2025, 5/2025, 4/2026, 5/2026, 6/2026; Dec. 2233/2016, 923/2019,
914/2018; Circ. SCyGB 003/2025 del RDAM) y se completó la lectura de la Circ. UG 3/2025, la 2/2025,
el Dec. 667/2019 (tope 30 %), la Res. 101/2019 y, con reconocimiento de texto de Windows, las
escaneadas (Disp. 226, 227, 282 y Res. 211/2018, Ley 14.295). Para repetir el OCR: renderizar con
pymupdf y pasar `Windows.Media.Ocr` (es-ES) desde PowerShell. Respuestas nuevas: RDAM, trámites de
personal solo digitales, plazo de las comunicaciones oficiales, número y rechazo de resoluciones,
convenios, Compre Santafesino, alquileres, economía social, OCA, Convenio Marco, Foja Cero.
Videos: la capacitación qVf-yyXoE0k y el de la Biblioteca Digital de Normativa (SDAEZ_4rjZo) ya
tienen subtítulos y están leídos. La Ley 12.510 y el Dec. 1104/16 siguen "por temas" (son largos;
las lecciones citan los artículos que usan).
