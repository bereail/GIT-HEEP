# Guía de UX/UI

Guía de referencia para diseñar, revisar y aprender. Cada principio trae: qué dice, cuándo usarlo, un ejemplo bueno y uno malo, y cómo se aplicó en el **Centro de Aprendizaje**.

> Regla de la casa (pedido de la responsable del proyecto): **no info de más, es agobiante. Si a alguien le interesa, que lo despliegue; a la vista, solo lo justo.**

---

## Índice

1. [Los 15 mandamientos](#1-los-15-mandamientos)
2. [Metodologías y marcos de trabajo](#2-metodologías-y-marcos-de-trabajo)
3. [Las 10 heurísticas de Nielsen](#3-las-10-heurísticas-de-nielsen-resumen)
4. [Cuándo usar cada cosa](#4-cuándo-usar-cada-cosa)
5. [Checklist antes de dar algo por terminado](#5-checklist-antes-de-dar-algo-por-terminado)
6. [Estado del Centro de Aprendizaje](#6-estado-del-centro-de-aprendizaje-171222026)
7. [Fuentes](#7-fuentes)

---

## 1. Los 15 mandamientos

### 1. Conocé a quien lo usa (diseño centrado en las personas)
**Qué dice:** se diseña para las necesidades, capacidades y dificultades reales de quienes usan el sistema, no para el gusto de quien diseña.
**Cuándo:** siempre, y sobre todo al principio: antes de dibujar una pantalla, saber quién la va a usar, para qué y en qué situación.
- ✅ Bien: escribir «Contanos qué te pasó» porque quien llega a ese formulario tiene un problema.
- ❌ Mal: «Formulario de incidencias – Tipificación».
- **En el Centro:** el público es personal del hospital con distintos niveles de manejo de la computadora, muchas veces apurado y con un problema concreto. Por eso existen «Quiero hacer…» y «Tengo un problema», escritos en palabras de quien pregunta.

### 2. Menos es más (KISS: *Keep It Simple*)
**Qué dice:** cada elemento tiene que ganarse su lugar. Si no ayuda a hacer la tarea, sobra.
**Cuándo:** al revisar cualquier pantalla, preguntarse por cada elemento «¿qué pasa si lo saco?». Si la respuesta es «nada», se saca.
- ✅ Bien: la versión del sistema, en chico al pie del menú.
- ❌ Mal: la versión en el encabezado, al lado del nombre, donde compite con lo importante.
- **En el Centro:** se sacó el recuadro «En esta lección» porque agregaba texto. Se eliminó la sección de videos de capacitación. El menú de los temas pasó de unas 15 entradas a 10.

### 3. No hagas pensar a la persona (*Don't Make Me Think*, Steve Krug)
**Qué dice:** lo que se puede hacer tiene que ser obvio. Si alguien se detiene a pensar «¿esto se toca?, ¿dónde estaba…?», hay un problema de diseño.
**Cuándo:** en botones, enlaces, menús y textos de acción.
- ✅ Bien: «Enviar consulta».
- ❌ Mal: «Enviar» a secas, o un ícono solo (🔎 sin texto) para una acción poco conocida.
- **En el Centro:** el buscador ahora se abre apenas se empieza a escribir. Antes había que hacer clic primero en un campo que no dejaba escribir.

### 4. Consistencia ante todo
**Qué dice:** lo que se parece tiene que comportarse igual. El mismo botón, en el mismo lugar, con el mismo nombre y la misma reacción.
**Cuándo:** al crear un componente nuevo, mirar primero si ya existe uno parecido y reutilizarlo.
- ✅ Bien: todos los desplegables («Tené en cuenta», «Más información», «Comprobá lo aprendido») se ven y se abren igual.
- ❌ Mal: un formulario con etiquetas en negrita arriba y otro con el texto adentro del campo.
- **En el Centro:** los formularios de consulta y de opinión usan ahora las mismas clases (`campo`, `campo__etiqueta`, `campo__ayuda`). El botón del chat y «Hacer una consulta» están en el mismo lugar en todas las páginas, que es lo que pide WCAG 3.2.6 (Ayuda consistente).

### 5. Jerarquía visual
**Qué dice:** el tamaño, el peso de la letra, el color, el espacio y la posición dicen qué es importante. Lo principal se tiene que ver primero sin que nadie lo explique.
**Cuándo:** al decidir qué va arriba, qué va grande y qué va en gris.
- ✅ Bien: un solo botón primario (azul, relleno) por pantalla; los demás, secundarios.
- ❌ Mal: cinco recuadros de colores seguidos. Si todo está destacado, nada lo está.
- **En el Centro:** cada lección muestra a la vista **un solo aviso** (el primero). Los demás van plegados. Lo que hay que tener antes de empezar se lee en el color del texto, no en gris.

### 6. Ley de Hick
**Qué dice:** cuantas más opciones hay, más se tarda en elegir (y más se duda).
**Cuándo:** en menús, portadas y en cualquier lugar donde la persona tenga que decidir.
- ✅ Bien: la portada muestra 3 sistemas para elegir.
- ❌ Mal: un menú lateral de 15 entradas, con la misma opción repetida en 3 lugares.
- **En el Centro:** del menú salieron «Primeros 15 minutos», «Mi progreso» y «Documentación oficial», porque están dentro de «Capacitación». Salió «Recursos» repetido. En la computadora se ocultaron los atajos repetidos de la guía rápida.

### 7. Ley de Fitts
**Qué dice:** un objetivo chico o lejano cuesta más de tocar. Lo que se usa mucho tiene que ser grande y estar a mano.
**Cuándo:** en todo lo que se toca, sobre todo en el celular.
- ✅ Bien: botones de 44 px de alto en pantallas táctiles.
- ❌ Mal: un enlace de 16 px de alto en las migas de pan, o un ícono de 18 px para cerrar.
- **En el Centro:** objetivos de 24 px como mínimo (WCAG 2.5.8) y 44 px en el celular: migas de pan, desplegables, botones «Copiar», letras del diccionario y sugerencias.

### 8. Reconocer antes que recordar
**Qué dice:** mostrar las opciones es mejor que obligar a recordarlas. Etiquetas visibles, ejemplos, «estás acá».
**Cuándo:** en formularios, navegación y búsquedas.
- ✅ Bien: preguntas de ejemplo debajo del buscador («¿Cómo me inscribo como proveedor?»).
- ❌ Mal: dejar la explicación del campo solo adentro del campo (*placeholder*): al escribir desaparece y hay que recordarla.
- **En el Centro:** las ayudas de los formularios se ven debajo de cada etiqueta. Las migas de pan y el menú marcan dónde estás. El menú del celular se abre parado en la página actual.

### 9. Feedback inmediato (que se vea qué está pasando)
**Qué dice:** toda acción tiene una respuesta visible: «cargando», «listo», «no se pudo».
**Cuándo:** al enviar, guardar, buscar, copiar o cualquier cosa que tarde o cambie algo.
- ✅ Bien: el botón pasa a «Enviando…» y se bloquea mientras se manda la consulta.
- ❌ Mal: un botón que no cambia. La persona hace clic dos veces y la consulta llega duplicada.
- **En el Centro:**
  - El botón «Enviando…» en los formularios de consulta y opinión.
  - El buscador muestra «Seguí escribiendo…» con una sola letra.
  - El chat muestra los puntitos de «buscando respuesta».
  - Los avisos breves (*toast*) los anuncia también el lector de pantalla.

### 10. Prevenir errores
**Qué dice:** es mejor que el error no pueda pasar que explicarlo después.
**Cuándo:** en datos obligatorios, acciones que no se pueden deshacer y formatos (correos, fechas, números).
- ✅ Bien: un campo de correo con `type="email"`, que no deja enviar uno mal escrito; una confirmación antes de borrar.
- ❌ Mal: aceptar cualquier cosa y avisar del error por mail dos días después.
- **En el Centro:**
  - Los campos obligatorios están validados.
  - El bloqueo de doble envío evita consultas repetidas.
  - Antes de mandar una consulta se muestran respuestas parecidas que ya existen.
  - El buscador descarta respuestas viejas, para que una búsqueda lenta no pise a la nueva.

### 11. Accesibilidad desde el diseño (WCAG 2.2)
**Qué dice:** el sitio tiene que poder usarlo cualquier persona: con poca visión, solo con teclado, con lector de pantalla o con temblor en las manos. No es un agregado del final.
**Cuándo:** desde la primera línea de código.
**Lo mínimo:**
- **Contraste de 4,5:1** para el texto común y de 3:1 para textos grandes e íconos.
- Todo se puede usar con teclado y el foco siempre se ve.
- Etiquetas en todos los campos y títulos en orden (h1 → h2 → h3).
- Imágenes con texto alternativo.
- Respetar a quien pidió «menos movimiento» en su computadora.
- ✅ Bien: «Saltar al contenido» como primer enlace al apretar Tab.
- ❌ Mal: un menú cerrado cuyos enlaces se pueden recorrer con Tab sin verlos.
- **En el Centro (17/12/2026):**
  - Se corrigió el contraste de los textos grises y de las etiquetas de color.
  - El menú y el buscador cerrados no se pueden recorrer con el teclado.
  - Escape cierra y el foco vuelve a donde estaba.
  - El menú del celular avisa si está abierto (`aria-expanded`).
  - La página de error tiene título.

### 12. Pensar primero en el celular (*mobile-first*) y adaptable
**Qué dice:** se diseña pensando en la pantalla más chica y después se aprovecha la grande. No alcanza con achicar la versión de computadora.
**Cuándo:** siempre. Una parte importante del uso es en el celular.
- ✅ Bien: en el celular los atajos de la guía rápida aparecen porque el menú está escondido; en la computadora no, porque el menú ya está a la vista.
- ❌ Mal: botones en dos columnas con el texto centrado y cortado («Nomenclador de…»).
- **En el Centro:**
  - Se revisó todo a 390 px de ancho y no hay desplazamiento horizontal.
  - Hay espacio libre al final para que el botón del chat no tape la última línea.
  - Las imágenes dicen «tocá para ampliar» en las pantallas táctiles.

### 13. Proximidad y agrupación (principios de la Gestalt)
**Qué dice:** lo que está cerca se percibe como relacionado. Agrupar, separar y alinear ya comunica sin palabras.
**Cuándo:** al ordenar menús, tarjetas y formularios.
- ✅ Bien: la ayuda de cada campo pegada a su etiqueta; una línea que separa «lo del tema» de «ayuda y portal» en el menú.
- ❌ Mal: un dato de la ID Ciudadana en la lista y la otra mitad en un recuadro tres bloques más abajo.
- **En el Centro:** en las lecciones de «Primeros pasos», cada dato quedó una sola vez y en su lugar. Por ejemplo, las tres formas de crear la ID Ciudadana van dentro del mismo punto de la lista.

### 14. Carga cognitiva
**Qué dice:** cada cosa que hay que leer, recordar o decidir cansa. Hay que repartir la información compleja en partes manejables y mostrar de a poco.
**Cuándo:** en lecciones largas, formularios y procesos de varios pasos.
- ✅ Bien: **mostrar de a poco** (*progressive disclosure*): a la vista lo necesario, el resto en «Más información».
- ❌ Mal: el texto, cinco consejos, tres definiciones, tres videos y dos PDF, todo abierto y uno abajo del otro.
- **En el Centro:** en todas las lecciones se ven el texto, los pasos, los requisitos, los esquemas y un aviso. El resto va plegado. Los recuadros a la vista bajaron de unos 200 a unos 40 entre los dos sistemas de TIMBÓ.

### 15. Decidir con evidencia
**Qué dice:** «se ve lindo» no es prueba de que funcione. Las decisiones se respaldan en heurísticas, mediciones, pruebas con personas y normas.
**Cuándo:** antes de rediseñar algo y después, para comprobar que mejoró.
- ✅ Bien: medir el contraste con una herramienta; mirar qué se busca y no se encuentra; ver qué lecciones reciben «👎 No».
- ❌ Mal: cambiar colores o el orden del menú porque «a mí me parece».
- **En el Centro:**
  - Auditoría automática de 23 páginas, en computadora y celular: contraste, títulos, etiquetas, tamaños y errores de consola.
  - 20 pruebas de interacción con teclado, buscador, menú, chat y formulario.
  - Pruebas automáticas del código.
  - Ya hay datos para decidir: búsquedas sin resultado, votos de «¿Te sirvió?» y consultas.

---

## 2. Metodologías y marcos de trabajo

| Nombre | Qué es, en simple | Cuándo sirve |
|---|---|---|
| **Design Thinking** | Empatizar → definir el problema → idear → prototipar → probar. | Cuando el problema no está claro o hay que inventar algo nuevo. |
| **Double Diamond** (doble diamante) | Dos rombos: primero abrir (investigar) y cerrar (definir el problema); después abrir (ideas) y cerrar (entregar). | Para no saltar a la solución antes de entender el problema. |
| **User Journey Map** (mapa del recorrido) | El recorrido completo de una persona, con lo que hace, piensa y siente en cada etapa. | Para ver dónde se frustra o abandona. Ej.: de «me llegó una licitación» a «presenté la oferta». |
| **User Flow** (flujo) | Las pantallas y decisiones para completar *una* tarea. | Para contar pasos y sacar los que sobran. |
| **Arquitectura de la información** | Cómo se organiza, se nombra y se encuentra el contenido. | Al armar menús, categorías y nombres. Se puede probar con *card sorting*: que la gente agrupe tarjetas. |
| **Atomic Design / Sistema de diseño** | Piezas chicas (botón, campo) → componentes (formulario) → pantallas. Reglas y variables compartidas. | Para mantener la consistencia cuando el sitio crece. |
| **Jobs To Be Done** (el «trabajo» que se quiere hacer) | Se diseña para lo que la persona quiere lograr, no para la función. Ej.: «quiero saber qué código pedir sin llamar a nadie». | Para priorizar qué construir. |
| **Progressive Disclosure** (mostrar de a poco) | A la vista lo esencial; los detalles, a pedido. | En lecciones, configuraciones y formularios largos. **Es la regla de este proyecto.** |
| **WCAG 2.2** | La norma internacional de accesibilidad web. El nivel AA es el que se exige normalmente. | Siempre. |
| **Pruebas de usabilidad** | Pedirle a 5 personas reales que hagan tareas concretas mientras se las observa, sin ayudarlas. | Antes y después de un cambio importante. Con 5 personas aparecen la mayoría de los problemas. |
| **Pruebas A/B** | Mostrar dos versiones a grupos distintos y medir cuál funciona mejor. | Cuando hay mucho tráfico y una métrica clara. Con poco uso, conviene más la prueba de usabilidad. |
| **Diseño adaptable** (*responsive*) | Que el diseño se acomode a cualquier pantalla. | Siempre. |
| **Microinteracciones** | Las pequeñas respuestas: un botón que cambia, «Copiado ✓», una animación corta. | Para dar feedback, nunca como adorno. |

---

## 3. Las 10 heurísticas de Nielsen (resumen)

1. **Que se vea qué está pasando:** cargando, enviado, error.
2. **Hablar como la persona**, no como el sistema: «Contanos qué te pasó», no «Alta de ticket».
3. **Control y libertad:** que se pueda deshacer, cancelar y volver. Escape cierra.
4. **Consistencia y convenciones:** lo mismo se ve y se comporta igual, y como en otros sitios.
5. **Prevenir errores** antes que mostrarlos.
6. **Reconocer antes que recordar:** opciones y ayudas a la vista.
7. **Flexibilidad y eficiencia:** atajos para quien ya sabe (por ejemplo, escribir directo en el buscador) sin complicar a quien recién empieza.
8. **Diseño estético y minimalista:** cada dato de más le resta visibilidad a lo importante.
9. **Ayudar a reconocer y salir de los errores:** decir qué pasó y qué hacer. Ej.: la página de error con «Buscar una capacitación».
10. **Ayuda y documentación:** fácil de buscar, centrada en la tarea, con pasos concretos. Es justamente lo que hace el Centro.

---

## 4. Cuándo usar cada cosa

- **Algo nuevo y poco claro** → Double Diamond o Design Thinking, Jobs To Be Done y mapa del recorrido.
- **Una pantalla que «no se entiende»** → heurísticas de Nielsen, jerarquía visual y prueba con 5 personas.
- **Mucho contenido** → mostrar de a poco, carga cognitiva y proximidad.
- **Menús y nombres** → arquitectura de la información, Ley de Hick y *card sorting*.
- **Formularios** → reconocer antes que recordar, prevenir errores, feedback y accesibilidad.
- **El celular** → *mobile-first* y Ley de Fitts.
- **Para decidir entre dos opciones** → evidencia: pruebas, datos de uso o A/B si hay tráfico.
- **Para que todo crezca ordenado** → sistema de diseño y consistencia.

---

## 5. Checklist antes de dar algo por terminado

**Claridad y contenido**
- [ ] ¿Alguien que nunca lo usó entiende qué es y qué puede hacer en 5 segundos?
- [ ] ¿Hay **un solo** objetivo principal por pantalla, y se ve primero?
- [ ] ¿Sobra algo? (Probar sacando cada elemento.)
- [ ] ¿Lo secundario está plegado y no a la vista?
- [ ] ¿Los textos están en palabras de quien lo usa, cortos y sin repetirse?
- [ ] ¿Los enlaces tienen nombre y no son una dirección larga?

**Navegación**
- [ ] ¿Se sabe dónde estás (menú marcado, migas de pan, título)?
- [ ] ¿Se puede volver y salir de cualquier lugar?
- [ ] ¿Hay pocas opciones y ninguna repetida?

**Interacción y feedback**
- [ ] ¿Cada acción responde (cargando, listo, error)?
- [ ] ¿Se evitan los errores (validación, sin doble envío, confirmación antes de lo irreversible)?
- [ ] ¿Los mensajes de error dicen qué pasó y qué hacer?

**Accesibilidad (WCAG 2.2 AA)**
- [ ] ¿El texto tiene contraste de 4,5:1 (3:1 el grande y los íconos)?
- [ ] ¿Todo se puede hacer con teclado, con el foco visible y sin quedar atrapado?
- [ ] ¿Escape cierra paneles y el foco vuelve a donde estaba?
- [ ] ¿Todos los campos tienen etiqueta y las imágenes, texto alternativo?
- [ ] ¿Hay un solo h1 y los títulos van en orden?
- [ ] ¿Los objetivos táctiles miden 24 px como mínimo (44 px en el celular)?
- [ ] ¿Se respeta la preferencia de «menos movimiento»?

**Celular y rendimiento**
- [ ] ¿Funciona a 390 px de ancho sin desplazamiento horizontal?
- [ ] ¿El botón flotante no tapa contenido?
- [ ] ¿Carga rápido, sin errores en la consola?

**Evidencia**
- [ ] ¿Las pruebas automáticas pasan?
- [ ] ¿Se probó la tarea principal de punta a punta?
- [ ] ¿Se miró con una persona real (o, como mínimo, con las heurísticas)?

---

## 6. Estado del Centro de Aprendizaje (17/12/2026)

**Ya aplicado:**
- Accesibilidad WCAG 2.2: contraste, teclado, foco, etiquetas, títulos, tamaños y movimiento reducido.
- Lecciones con lo justo a la vista y el resto plegado.
- Menú de los temas de unas 15 a 10 entradas.
- Buscador más ágil.
- Formularios con ayuda visible y sin doble envío.
- Página de error útil.

**Pendiente o para la próxima etapa, con evidencia:**
1. **Prueba con 5 personas del hospital.** Tareas propuestas:
   - «encontrá cómo inscribir a un proveedor»;
   - «buscá qué código usar para un artículo»;
   - «mandá una consulta».

   Medir si lo logran, cuánto tardan y dónde dudan. (Mandamientos 1 y 15.)
2. **Mirar los datos que el sitio ya guarda:**
   - búsquedas sin resultado, para saber qué contenido falta;
   - lecciones con «👎 No», para saber qué hay que reescribir;
   - consultas repetidas, para saber qué conviene responder en el sitio.
3. **Menú «Recursos» de arriba:** tiene más de 12 opciones entre enlaces y botones (Ley de Hick). Agruparlas o reducirlas.
4. **Capturas de TIMBÓ:** las lecciones de TIMBÓ son casi solo texto. Conviene sumar capturas con los datos tapados (reconocer antes que recordar).

---

## 7. Fuentes

- W3C — [Novedades de WCAG 2.2](https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/)
- WebAIM — [WCAG 2.2](https://webaim.org/standards/wcag/wcag22)
- Nielsen Norman Group — [Las 10 heurísticas de usabilidad](https://www.nngroup.com/articles/ten-usability-heuristics/)
- Nielsen Norman Group — [Ayuda y documentación](https://www.nngroup.com/articles/help-and-documentation/)
- Nielsen Norman Group — [Mostrar de a poco (*progressive disclosure*)](https://www.nngroup.com/articles/progressive-disclosure/)
- Nielsen Norman Group — [Los placeholders en los campos son perjudiciales](https://www.nngroup.com/articles/form-design-placeholders/)
- Nielsen Norman Group — [Pautas para chatbots con IA](https://www.nngroup.com/articles/ai-chatbots-design-guidelines/)
- Nielsen Norman Group — [Por qué alcanza con probar con 5 personas](https://www.nngroup.com/articles/why-you-only-need-to-test-with-5-users/)
- GOV.UK Design System — [Navegación paso a paso](https://design-system.service.gov.uk/patterns/step-by-step-navigation)
- Steve Krug — *No me hagas pensar* (*Don't Make Me Think*), 3.ª ed.
- Design Council — [El doble diamante](https://www.designcouncil.org.uk/our-resources/the-double-diamond/)
- Brad Frost — [Atomic Design](https://atomicdesign.bradfrost.com/)
