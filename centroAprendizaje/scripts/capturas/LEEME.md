# Capturas de los videos oficiales (28/11/2026)

Cómo se sacaron las capturas anotadas de las lecciones (`app/static/img/timbo-*/`), sin bajar el video
(yt-dlp no puede: YouTube pide un componente que no se instala solo).

1. `python -u receptor.py <carpeta_de_cuadros>`: escucha en 127.0.0.1:8765 y guarda los PNG que le mandan.
   Chrome pide permitir el «acceso a la red local» la primera vez.
2. Abrir el video en Chrome (extensión de Claude) y **silenciarlo enseguida** (`video.muted = true; video.pause()`):
   regla fija de la usuaria. Si hay publicidad (`.ad-showing`), dejarla correr silenciada o tocar «Saltar».
3. Desde la página: ir a cada segundo (`video.currentTime = t`), dibujar el cuadro en un `<canvas>` y mandar
   `{"nombre", "data": canvas.toDataURL()}` por POST al receptor. Conviene uno cada 3–6 s en la ventana del video
   donde se ve el procedimiento (se ubica con los subtítulos: `scripts/vtt_a_texto.py`).
4. `python hoja.py <prefijo> <inicio> <paso> hoja.png`: hoja de miniaturas para elegir los cuadros.
5. `anotar.py`: `anotar(origen, destino, recorte, marcas, tapar=[...])` recorta, dibuja recuadros rojos numerados y
   tapa en gris los rectángulos de `tapar`.

**Antes de usar un cuadro:** revisar que no muestre nombres, correos, CUIL/CUIT ni listas de usuarios reales
(pasó con el nombre del capacitador, buscadores de firmantes y listas de evaluadores): recortar o tapar. Los
subtítulos quemados en el video se dejan fuera del recorte o se tapan en blanco.
