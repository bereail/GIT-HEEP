"""Arma los videos cortos de la reunión del 01/12/2026 (SCyGB + Sectorial de
Informática: cómo se pide el alta de un bien en el Nomenclador) para
Recursos → Videos de capacitación.

La grabación es la pantalla completa de una PC en Google Meet: se ven caras,
nombres de los participantes, pestañas y la barra de tareas. Para no mostrar
a nadie (regla: nunca datos de personas):
- cuando se comparte pantalla (catálogo web, formulario CAByS) se recorta SOLO
  la pantalla compartida;
- cuando solo se habla, va el audio sobre una placa con los puntos clave.
Los tramos donde se dicen nombres o se escribe un correo quedan afuera.

Uso: python scripts/capturas/recortar_reunion_nomenclador.py "D:/Bere/Downloads/2026-12-01 09-05-31.mp4"
(necesita ffmpeg: el de imageio-ffmpeg o uno en el PATH)
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parents[2]
SALIDA = RAIZ / "app" / "static" / "video" / "capacitacion"
# Pantalla compartida dentro del cuadro de 1092x614 de la grabación.
RECORTE = "crop=558:290:14:171"
FUENTE = "Reunión SCyGB + Sectorial de Informática (Ministerio de Salud) · 01/12/2026"


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def seg(texto):
    h, m, s = (int(x) for x in texto.split(":"))
    return h * 3600 + m * 60 + s


# Zonas a borronear en el video ya recortado (1280 de ancho), desde el segundo
# indicado: en el formulario CAByS se ven el correo escrito en «Email de
# contacto» y, al pie, el nombre y el CUIL de la destinataria.
TAPAR = {
    "nomenclador-3-formulario-cabys-paso-a-paso.mp4": [
        (55, 218, 195, 102, 100),   # Email de contacto (x, y, ancho, alto, desde)
        (40, 528, 480, 138, 100),   # «Atención»: nombre y CUIL de la destinataria
    ],
}

# (archivo, tipo, tramos [(desde, hasta)], placa: (título, puntos) o None)
VIDEOS = [
    ("nomenclador-1-buscar-en-el-catalogo-web.mp4", "pantalla",
     [("0:08:25", "0:09:56"), ("0:10:48", "0:11:40"), ("0:12:35", "0:12:45")], None),
    ("nomenclador-2-farmacia-o-formulario.mp4", "placa",
     [("0:14:19", "0:14:46"), ("0:14:56", "0:16:24")],
     ("¿Por Farmacia o por formulario?", [
         "Medicamentos y productos de Farmacia: el Servicio de Farmacia del hospital los pide a la "
         "Dirección de Farmacia, como siempre.",
         "La Dirección de Farmacia los crea en SUFYD y la Sectorial los manda a la SCyGB para el alta.",
         "Todo lo demás (una computadora, una mesa, un servicio): primero buscarlo en el Catálogo WEB "
         "y, si no está, pedirlo con el formulario CAByS en TIMBÓ.",
     ])),
    ("nomenclador-3-formulario-cabys-paso-a-paso.mp4", "pantalla",
     [("0:23:43", "0:25:58"), ("0:26:08", "0:31:20"), ("0:31:47", "0:32:06"), ("0:32:41", "0:32:56"),
      ("0:33:13", "0:33:21")], None),
    ("nomenclador-4-que-pasa-despues.mp4", "placa",
     [("0:46:19", "0:47:15"), ("0:41:00", "0:41:40")],
     ("¿Qué pasa después de enviarlo?", [
         "Cuando firma la última persona, el formulario le llega a la SCyGB por Comunicaciones oficiales.",
         "La SCyGB lo revisa, da de alta el bien y responde por mail al correo del formulario con el código.",
         "«Aprobado» en TIMBÓ solo quiere decir que el documento se firmó: el alta es el mail con el código.",
         "Si el formulario está completo, tarda de uno a tres días. Si está incompleto, se devuelve.",
     ])),
    ("nomenclador-5-consejos-antes-de-pedir.mp4", "placa",
     [("0:51:51", "0:52:16"), ("0:52:27", "0:52:36"), ("1:11:17", "1:11:38"), ("1:13:33", "1:14:00")],
     ("Consejos antes de pedir un alta", [
         "Buscar con sinónimos («mueble» / «mobiliario»): no pedir algo que ya existe.",
         "Si hay un genérico, usarlo y agregar el detalle en las especificaciones.",
         "El ítem específico va en MAYÚSCULAS, sin tildes ni ñ.",
         "No esperar a la urgencia: si ya se sabe que se va a licitar, revisar los artículos antes.",
     ])),
]


def placa(titulo, puntos, ruta):
    """Placa 1280x720 con el título y los puntos clave (va con el audio)."""
    ancho, alto = 1280, 720
    im = Image.new("RGB", (ancho, alto), (14, 77, 92))
    d = ImageDraw.Draw(im)
    fuentes = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    negrita = ImageFont.truetype(str(fuentes / "segoeuib.ttf"), 46)
    normal = ImageFont.truetype(str(fuentes / "segoeui.ttf"), 30)
    chica = ImageFont.truetype(str(fuentes / "segoeui.ttf"), 22)
    d.text((80, 70), titulo, font=negrita, fill="white")
    d.line((80, 140, 300, 140), fill=(232, 163, 61), width=5)
    y = 180
    for p in puntos:
        palabras, linea, lineas = p.split(), "", []
        for w in palabras:
            prueba = (linea + " " + w).strip()
            if d.textlength(prueba, font=normal) > ancho - 220:
                lineas.append(linea)
                linea = w
            else:
                linea = prueba
        lineas.append(linea)
        d.ellipse((84, y + 14, 98, y + 28), fill=(232, 163, 61))
        for ln in lineas:
            d.text((120, y), ln, font=normal, fill="white")
            y += 42
        y += 18
    d.text((80, alto - 70), "Solo audio de la reunión · " + FUENTE, font=chica, fill=(190, 222, 226))
    im.save(ruta)


def armar(video, nombre, tipo, tramos, datos_placa, tmp):
    ff = ffmpeg()
    entradas, filtros, partes = [], [], []
    for i, (desde, hasta) in enumerate(tramos):
        dur = seg(hasta) - seg(desde)
        entradas += ["-ss", str(seg(desde)), "-t", str(dur), "-i", video]
        filtros.append(f"[{i}:a]afade=t=in:d=0.25,afade=t=out:st={dur - 0.3}:d=0.3,aresample=48000[a{i}]")
        if tipo == "pantalla":
            filtros.append(f"[{i}:v]{RECORTE},scale=1280:-2:flags=lanczos,unsharp=5:5:0.6,setsar=1,fps=30[v{i}]")
            partes.append(f"[v{i}][a{i}]")
        else:
            partes.append(f"[a{i}]")
    n = len(tramos)
    if tipo == "pantalla":
        tapar = TAPAR.get(nombre, [])
        filtros.append("".join(partes) + f"concat=n={n}:v=1:a=1[{'v0' if tapar else 'v'}][a0c]")
        for k, (x, y, w, h, desde) in enumerate(tapar):
            final = "v" if k == len(tapar) - 1 else f"v{k + 1}"
            filtros.append(f"[v{k}]split[b{k}][z{k}];[z{k}]crop={w}:{h}:{x}:{y},boxblur=12:3[t{k}];"
                           f"[b{k}][t{k}]overlay={x}:{y}:enable='gte(t,{desde})'[{final}]")
        filtros.append("[a0c]loudnorm=I=-18:TP=-2,aformat=channel_layouts=mono[a]")
        mapeo = ["-map", "[v]", "-map", "[a]"]
        extra = []
    else:
        imagen = os.path.join(tmp, nombre + ".png")
        placa(*datos_placa, imagen)
        entradas += ["-loop", "1", "-framerate", "2", "-i", imagen]
        filtros.append("".join(partes) + f"concat=n={n}:v=0:a=1[a0c]")
        filtros.append("[a0c]loudnorm=I=-18:TP=-2,aformat=channel_layouts=mono[a]")
        filtros.append(f"[{n}:v]format=yuv420p[v]")
        mapeo = ["-map", "[v]", "-map", "[a]"]
        extra = ["-shortest", "-tune", "stillimage"]
    destino = SALIDA / nombre
    cmd = [ff, "-v", "error", "-y", *entradas, "-filter_complex", ";".join(filtros), *mapeo,
           "-c:v", "libx264", "-preset", "slow", "-crf", "24" if tipo == "pantalla" else "30", "-pix_fmt", "yuv420p",
           *extra, "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(destino)]
    subprocess.run(cmd, check=True)
    print(f"{nombre}: {destino.stat().st_size / 1e6:.1f} MB")


def main(video):
    SALIDA.mkdir(parents=True, exist_ok=True)
    solo = sys.argv[2:]  # opcional: armar solo algunos (por nombre)
    with tempfile.TemporaryDirectory() as tmp:
        for nombre, tipo, tramos, datos_placa in VIDEOS:
            if solo and nombre not in solo:
                continue
            armar(video, nombre, tipo, tramos, datos_placa, tmp)


if __name__ == "__main__":
    main(sys.argv[1])
