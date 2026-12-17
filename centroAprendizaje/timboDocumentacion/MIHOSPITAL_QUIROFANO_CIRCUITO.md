# miHospital — Módulo Quirófano: el circuito completo de una cirugía

**Fuente:** grabación de una capacitación por videollamada sobre el Módulo Quirófano de miHospital, de 34 minutos. La dio gente que lo implementó en el **Hospital Provincial de Rosario**, mostrando el sistema en vivo (pie de pantalla: «Sectorial Informática – Ministerio de Salud – Gobierno de Santa Fe»).
- Video: https://drive.google.com/file/d/1hngPec_o51oOQo1U9j4-zSMlFnF5fQes/view
- Documentado el 17/12/2026, a partir del audio transcripto y de las pantallas.

> **Datos personales:** en el video se ven nombres, DNI y domicilios de pacientes y nombres de profesionales. Acá no se copia ninguno, y **no se usan capturas de este video**.
>
> **Qué es general y qué no:**
> - Lo marcado como **(HPR)** es configuración propia del Hospital Provincial de Rosario. Puede ser distinto en otro hospital.
> - Lo marcado como **(no quedó claro)** se dijo con dudas en la capacitación y conviene confirmarlo antes de enseñarlo.

---

## 1. El recorrido de una cirugía, en orden

1. **El pedido.** La persona tiene un turno con un especialista, que indica que hay que operar. Se define el circuito prequirúrgico que tiene que hacer: según el riesgo, las enfermedades previas (comorbilidades), si es oncológica, etc.
2. **La carga.** Primero se busca en la **Lista de Espera** si la cirugía ya está cargada. Si no está, se carga en **Cirugías → Nueva Cirugía**.
3. **La lista de espera.** Al guardar, la cirugía queda **directamente en la Lista de Espera**.
4. **El turno.** Se asignan el quirófano, la fecha y la hora. En la práctica suele hacerse más adelante, después de los prequirúrgicos.
5. **Anestesiología:**
   - las evaluaciones prequirúrgicas;
   - el protocolo anestésico.
6. **Cirugía:**
   - diagnósticos;
   - procedimientos y quiénes participaron;
   - datos quirúrgicos;
   - protocolo quirúrgico.

   Después se **cierra**.
7. **Enfermería:**
   - tiempos en quirófano;
   - informe de enfermería.
8. **Finalización:** adónde va la persona después de la cirugía.

La ficha de la cirugía muestra esto en **pestañas en el mismo orden**: *Inicio · Turnos · Anestesiología · Cirugía · Enfermería · Finalización*.

En la lista de cirugías con turno, cada cirugía tiene una fila de **secciones** (una casilla por etapa). **Se «encienden» a medida que cada etapa queda completa.** De un vistazo se ve qué falta.

---

## 2. Nueva Cirugía (la carga)

Lo que se explicó, además de lo que ya está en el manual:

- **Fecha pedido**, más una **fecha y hora probables**. Son muy tentativas: lo que el médico le diría al coordinador de quirófanos como momento conveniente.
- **Procedencia**: sirve para saber si la persona viene de la guardia o no.
- **Tipo de cirugía**: urgencia o programada.
- **Oncológica**: se aclara aparte.
- **Área quirúrgica**: cada hospital tiene sus áreas configuradas.
  - **(HPR)** Allá agrupan tres: **Quirófanos Centrales** (la mayoría), **Oftalmología** y **Obstetricia** (por ejemplo, partos que terminan en cesárea).
  - La lista de espera y los turnos se agrupan con las mismas pestañas.
- **Requiere materiales especiales**: según la capacitación, **se conecta con el sistema de stock**. Se puede indicar qué más se va a necesitar en esa cirugía.
- **Asignación de prioridades**: un **score** y, después, guardar.

**Datos presuntivos y datos quirúrgicos.** En la carga se anota lo **previsto** (datos presuntivos). Al cerrar la cirugía se anota lo que **realmente se usó** (datos quirúrgicos). Queda registrado lo que no se pidió pero se usó, y se puede ver la diferencia entre lo previsto y lo real.

---

## 3. Lista de Espera y Cirugías con Turno

- Trae todas las cirugías de **todos los servicios**, con filtros arriba. Lo habitual es buscar por **apellido del paciente**.
- **Más filtros**: datos del paciente, de la cirugía, del procedimiento y del prequirúrgico. Se puede **ordenar el resultado por hasta 5 criterios**.
- La pantalla misma sugiere: si hay muchos resultados, usar **Ctrl+F y después Enter** para buscar entre las coincidencias.
- **Cirugías con turno** tiene dos vistas: **Lista** y **Calendario**.
- Desde cada fila se entra a la ficha con **«Continuar»**.
- En la ficha, el panel izquierdo resume al paciente y la cirugía, con botones para:
  - ver la ficha del paciente;
  - imprimir el **consentimiento**;
  - la **vista previa del informe**.

---

## 4. Pestaña Turnos

**Definir turno de la cirugía**:
- quirófano;
- fecha;
- hora;
- dónde está internado (el lugar en el que se encuentra el paciente en ese momento).

**(HPR)** Tienen cuatro quirófanos habilitados.

---

## 5. Pestaña Anestesiología

### Evaluaciones prequirúrgicas
Según el circuito, a la persona la ven distintos especialistas (cardiología, endocrinología, etc.). Cada evaluación se carga aparte con:
- **tipo**;
- **fecha**;
- **profesional**;
- **estado** (**apto / no apto**);
- **validez** (por ejemplo, 7 días);
- indicaciones y observaciones.

Cada evaluación queda en el **historial de evaluaciones prequirúrgicas**. **La de fecha más reciente es la que queda como aptitud vigente para la cirugía.**

**(no quedó claro)** En la demostración, una evaluación cargada con fecha anterior no reemplazó a la vigente, como era de esperar. Pero hubo dudas sobre qué pasa al borrar o modificar una. Conviene probarlo antes de enseñarlo en detalle.

**Si el desplegable «Tipo» aparece vacío** es un tema de configuración del sistema: en otro hospital faltaban esos datos en la base y se cargaron desde Informática. Hay que avisar a la Sectorial de Informática.

### Protocolo anestésico
Lo completa anestesia el día de la operación:
- profilaxis con antibiótico (sí/no), tipo y hora;
- repique de antibiótico durante la cirugía (sí/no) y hora;
- **ASA** (la clasificación del riesgo anestésico).

El contenido se puede **redactar** en el editor o **subir como archivo o foto**. Muchas veces sacan una foto con el celular de la hoja de anestesia en papel y la suben con ese botón. Con esto termina la parte de anestesia.

---

## 6. Pestaña Cirugía

1. **Diagnósticos**: el principal (codificado con CIE-10, más el texto que se imprime) y los secundarios.
2. **Procedimientos**: el principal y otros.
3. **Participantes**, **por cada procedimiento**: profesional y rol (cirujano, ayudante, anestesiólogo, instrumentador, enfermero, etc.).
   - Los roles que se pueden elegir dependen de **Configuración → Roles/Profesionales**, donde **un profesional puede tener más de un rol**.
4. **Datos quirúrgicos**: lo que realmente se usó, más el **inicio y el fin de la cirugía**.
5. **Protocolo quirúrgico**:
   - el **responsable**;
   - si **remite material** (si se marca que sí, genera el formulario para **Anatomía Patológica**);
   - el contenido, que como en anestesia puede ser **texto o foto**.
6. **Cerrar.** Con el **candado** se cierra la cirugía hasta ese punto y queda **congelada**.
   - **Para modificarla después hace falta el permiso de reabrir.**
   - Si falta algo, el sistema lo marca al intentar cerrar.

> El problema más común que se contó: la cirugía ya está finalizada y una semana después se dan cuenta de que faltaba cargar algo. Hay que **reabrirla**, y eso requiere el permiso.

---

## 7. Pestaña Enfermería

**Tiempos en quirófano**:
- ingreso al área quirúrgica;
- ingreso al quirófano;
- salida del quirófano;
- salida del área quirúrgica;
- fin de la limpieza del quirófano;
- fin de la preparación general del quirófano.

Son datos **para la coordinación del quirófano y las estadísticas**. Por ejemplo, cuánto tarda servicios generales en dejar listo el quirófano.

**Informe de enfermería**: texto o foto, igual que los protocolos.

---

## 8. Pestaña Finalización

Indica **adónde va la persona después de la cirugía**. El tipo puede ser:
- ambulatorio;
- pase a sala;
- pase a UTI;
- pase a UCO;
- suspendida;
- defunción.

---

## 9. Alertas (pantalla de inicio del módulo)

- **Personales**: las cirugías cargadas con tu usuario (por ejemplo, las que tenés pendientes o en espera). Sirven para saber por dónde arrancar.
- **Generales**: las mismas tarjetas, pero de todo el hospital (por ejemplo, cirugías sin protocolo anestésico).
- Cada tarjeta tiene **«Ver detalle»** con el listado.
- Según la capacitación, **las tarjetas son fijas**. En Configuración solo se ajustan los **días de anticipación** de cada alerta.

---

## 10. Informes

- **Parte Qx diario**, **Parte de enfermería** y **Cirugías con fecha probable**: son **fijos**, no se arman con plantilla.
  - **Cirugías con fecha probable**: lista las cirugías previstas para una fecha. Sirve para **llamar a cada paciente y confirmar** si puede venir ese día.
  - **(HPR)** El parte quirúrgico diario lo siguen haciendo a mano, aunque los datos estén cargados en el sistema.
- **Los protocolos (anestésico, quirúrgico y de enfermería)** sí van **por plantilla**. Ahí se puede subir una foto o escribir el texto.

---

## 11. Configuración (solo para quien administra)

- **Roles/Profesionales** es **lo que más atención requiere**: hay que dar de alta a los profesionales que ingresan y asignarles sus roles, porque si no, no aparecen para elegir como participantes.
- **Materiales/insumos**: (no quedó claro) «creo que hay que activarlos». Confirmar.
- El sistema se apoya en otros sistemas de la Provincia, así que algunos datos y comportamientos dependen de ellos.

---

## 12. Qué conviene sumar al Centro de Aprendizaje (propuesta)

Respetando la regla de **solo lo justo a la vista**:

1. **Lección nueva — «La ficha de la cirugía, paso a paso».** Los 6 pasos de las secciones 4 a 8, en una línea cada uno. Las listas de campos van plegadas en «Más información». Sin capturas de este video.
2. **Ajustar la lección «Lista de espera y cirugías con turno».**
   - Las pestañas del área quirúrgica las configura cada hospital: no son siempre «Centrales / Hosp Día».
   - Sumar el consejo de Ctrl+F y Enter, y la vista Calendario.
3. **Situación nueva en «Tengo un problema».** *«La cirugía ya está cerrada y me olvidé de cargar algo»* → hay que reabrirla, y eso solo lo puede hacer alguien con el permiso de reabrir.
4. **Términos para el glosario:**
   - ASA;
   - aptitud prequirúrgica (apto / no apto, con validez);
   - protocolo anestésico;
   - protocolo quirúrgico;
   - remite material (Anatomía Patológica);
   - datos presuntivos frente a datos quirúrgicos.
