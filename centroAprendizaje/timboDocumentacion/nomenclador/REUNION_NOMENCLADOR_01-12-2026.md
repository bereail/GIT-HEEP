# Reunión del 01/12/2026: incorporación de bienes al Nomenclador único

Reunión virtual (75 min) de la Subsecretaría de Contrataciones y Gestión de Bienes (SCyGB, referente del alta de
bienes) con la Sectorial de Informática del Ministerio de Salud y compras de varios hospitales, entre ellos el HEEP.
Grabación en el Drive de la usuaria; transcripta el 06/12/2026 con faster-whisper (la transcripción tiene nombres:
queda fuera del repo, en `timboDocumentacion/transcripciones/`). Lo que sigue es lo que dijeron la SCyGB y la
Sectorial; se volcó a la lección `pedir-alta-articulo` y a 4 situaciones de TIMBÓ Compras.

## Lo confirmado

**El catálogo web.** Está en el portal de compras, pestaña «Catálogo web». Es exactamente lo que está cargado en el
nomenclador de SIPAF: se armó porque los hospitales no tienen acceso a SIPAF. Se busca por descripción o nombre del
bien, por objeto del gasto, por rubro (especie) o por subrubro (familia).

**Cómo está ordenado.** Rubro (especie) → subrubro (familia) → elemento (el bien o servicio, por ejemplo
«ibuprofeno») → ítem específico (la característica: 400 mg, 600 mg…). El código que se da de alta es el del ítem
específico. El pliego de TIMBÓ Compras se arma a nivel de ítem específico, por eso hace falta el específico: con un
genérico después es muy difícil comparar las ofertas.

**Objeto del gasto.** Es el clasificador presupuestario (qué tipo de gasto se imputa). Inciso 2 bienes de consumo,
3 servicios, 4 bienes de uso (una computadora), 5 transferencias (los ítems «para ayuda social» son de Desarrollo
Social: el hospital nunca los pide). En el formulario va en 4 campos: inciso, partida principal, parcial y
subparcial.

**Dos caminos.**
- Medicamentos (rubro 37) y productos médicos (rubro 38): por Excel, carga masiva. Los de Farmacia siguen como
  siempre: el Servicio de Farmacia del hospital los pide a la Dirección de Farmacia, que los crea en SUFYD; la
  Sectorial toma el artículo de SUFYD y se lo manda a la SCyGB para el alta en SIPAF. El «código externo» es el de
  SUFYD y lo pone la Sectorial, no el hospital. Motivo: hay un catálogo único provincial de farmacia y productos
  médicos, y el código tiene que viajar desde la compra hasta el stock (interoperabilidad con los sistemas de stock
  de los hospitales). El Excel no lo manda el hospital directamente sino el Ministerio de Salud.
- Todo lo demás (bienes que no son 37/38, servicios, lugares de entrega: informática, mantenimiento, etc.): Documento
  oficial «Timbó Compras: Alta de bienes y servicios CAByS», para hasta 10 o 15 artículos. Con más, un Excel con el
  modelo de la Sectorial, a coordinar.
- Modelo del Excel (mostrado por la Sectorial): especie, familia, elemento, ítem específico (en blanco: es lo que se
  pide crear), artículo (la descripción puntual) y clasificador del gasto. La columna «código externo» (id de SUFYD)
  solo va en los de Farmacia, que manda la Sectorial. El Excel se pide porque la SCyGB necesita que quien conoce el
  producto indique el rubro y el subrubro correctos.
- La Sectorial armó una guía y una infografía (buscar en el catálogo web → si es de Farmacia, por la Dirección de
  Farmacia → si no, formulario CAByS); el centro ya tiene la guía oficial de 4 pasos en la lección. Todo nace de la
  Resolución SCyGB 292/2026.

**El formulario CAByS, campo por campo.** Productor «Yo mismo»; en el mensaje, algo que identifique el trámite
(«Adquisición de computadoras para el Hospital…»). Guardar → queda con número → ⋮ → Documento oficial. Fecha,
jurisdicción solicitante, **correo (crítico: ahí llega el código de alta; si está mal escrito no llega nunca)**,
teléfono. «Bienes y servicios» → «Nueva línea»: rubro, subrubro, elemento, ítem específico (solo características,
**sin la unidad de medida**), objeto del gasto, unidad de medida (cómo se comercializa), marca (opcional), adjuntos
(ficha técnica, imagen; opcional). «Lugares de entrega» → «Nueva línea»: denominación, dirección, departamento,
teléfono (para un lugar que no está en el catálogo). Referencia, destinatario (la SCyGB), firma conjunta con un
superior que controle → Acciones → «Enviar a firma» con un comentario («para su firma y control»).

**Qué pasa después.** Cuando firma la última persona, el documento le llega a la SCyGB por Comunicaciones oficiales.
Revisan, cargan en SIPAF y responden por mail al correo del formulario, citando su número, con los códigos de alta.
Ahí termina el trámite y el bien aparece en el catálogo web. «Aprobado» en la bandeja del hospital solo indica que el
documento se firmó. Si está completo, tarda uno a tres días; si el rubro no está elegido o no está chequeado, se
devuelve.

**Cómo se escribe.** El ítem específico va en MAYÚSCULAS, sin tildes ni ñ (SIPAF no los distingue).

**Obras públicas.** El catálogo es de bienes y servicios; por ahora TIMBÓ Compras no se usa para obras públicas.

**No esperar a la urgencia.** Si ya se sabe que se va a licitar algo (por ejemplo, en febrero), revisar antes que los artículos estén cargados.

**Buscar bien antes de pedir.** Probar sinónimos («mueble» / «mobiliario»), usar el genérico que existe y agregar el
detalle en el ítem específico; no duplicar bienes. No copiar tal cual las bases de los sistemas viejos: arrastran
errores.

## Lo que quedó abierto (al 01/12/2026)

- «Punto 3»: productos médicos y reactivos que **no** pasan por Farmacia (laboratorio, microbiología, hemoterapia, biología
  molecular, prótesis, marcapasos): no hay catálogo único. El Ministerio y la Sectorial iban a definir un circuito
  previo de validación y normalización (probablemente con Bioquímica para laboratorio) antes de mandar el Excel a la
  SCyGB. Mientras tanto: consultarlo con la Sectorial.
- Licitaciones frenadas por artículos sin catalogar: la SCyGB y la Sectorial se iban a reunir enseguida para
  destrabarlas.
- Se evaluaba crear un rubro nuevo para el 38 (productos médicos).
- El HEEP ya había mandado las planillas de Laboratorio (271), Biología Molecular (79) y Microbiología (75) en el
  formato de la planilla modelo (ver CLAUDE.md, 03/12).
