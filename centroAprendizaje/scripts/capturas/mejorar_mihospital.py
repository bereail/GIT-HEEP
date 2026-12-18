"""Capturas de miHospital (static/img/mihospital) armadas desde los originales
del manual (timboDocumentacion/manual_img), que no se tocan.

Las pantallas originales son anchas y chicas (≈1064 px de un monitor grande):
mostradas enteras, la letra queda diminuta. Por eso cada captura es un
RECORTE de lo que explica la lección (pedido de la usuaria, 16/12): una o más
zonas, apiladas (filas) o pegadas de costado (zonas de una misma fila), con
una franja gris entre zona y zona. Después se agranda al doble con nitidez.

Si cambia lo que dice la lección, revisar acá qué zonas se muestran.
Uso: python scripts/capturas/mejorar_mihospital.py
"""
from pathlib import Path

from PIL import Image, ImageFilter

RAIZ = Path(__file__).resolve().parents[2]
ORIGEN = RAIZ / "timboDocumentacion" / "manual_img"
DESTINO = RAIZ / "app" / "static" / "img" / "mihospital"
SEPARADOR = (200, 207, 218)
GAP = 6

# Cada captura: lista de filas; cada fila, lista de zonas (x1, y1, x2, y2).
# 18/12/2026: login.jpg, home.jpg, pacientes-inicio.jpg, salas.jpg y nueva-cirugia.jpg
# se sacaron de acá — se reemplazaron por capturas nuevas de mucha mejor resolución
# (ya no hace falta agrandarlas con pérdida de nitidez) y se procesaron aparte
# (solo un recorte del sobrante vacío, sin el pipeline de esta función). Si hace
# falta repetirlo, ver timboDocumentacion/manual_img/ (mismos nombres, ya recortados).
ZONAS = {
    # Sin pegar pedazos (la usuaria lo vio «horrible»): un solo recorte por
    # captura, de la zona que explica la lección.
    "pacientes-resultado.jpg": [[(18, 15, 760, 118)]],  # la tabla (Nombre … Nro. H.C.)
    "pacientes-ficha.jpg": [[(18, 40, 525, 232)]],  # panel fijo, pestañas y Datos Personales
    "quirofano-inicio.jpg": [[(18, 40, 535, 440)]],  # accesos y alertas
    "modulos-habilitados.jpg": [[(18, 38, 1046, 168)]],
}


# Datos de pacientes: NUNCA se ven (pedido de la usuaria, 16/12). Se borronean
# en el original antes de recortar: nombre, H.C., DNI, fecha de nacimiento,
# sexo y domicilio. Si se agrega una captura con datos de personas, sumarla acá.
TAPAR = {
    "pacientes-ficha.jpg": [
        (100, 43, 185, 73),   # nombre, H.C. y DNI (panel fijo)
        (24, 77, 132, 88),    # nacimiento y edad
        (34, 86, 82, 95),     # sexo
        (20, 154, 130, 166),  # domicilio y localidad
        (322, 92, 368, 105),  # nombre (Datos Personales)
        (294, 107, 324, 119), # H.C.
        (290, 119, 366, 132), # fecha de nacimiento y edad
        (296, 138, 380, 151), # domicilio y localidad
        (500, 92, 1046, 151), # columna derecha de Datos Personales (documento, sexo)
    ],
    "pacientes-resultado.jpg": [
        (26, 98, 62, 110), (184, 98, 216, 110), (384, 98, 416, 110), (696, 98, 726, 110),
    ],
}


def tapar(im, nombre):
    for caja in TAPAR.get(nombre, []):
        zona = im.crop(caja)
        chico = zona.resize((max(1, zona.width // 8), max(1, zona.height // 8)), Image.BILINEAR)
        im.paste(chico.resize(zona.size, Image.NEAREST).filter(ImageFilter.GaussianBlur(3)), caja[:2])
    return im


def armar(im, filas):
    piezas = []
    for fila in filas:
        zonas = [im.crop(z) for z in fila]
        alto = max(z.height for z in zonas)
        ancho = sum(z.width for z in zonas) + GAP * (len(zonas) - 1)
        lienzo = Image.new("RGB", (ancho, alto), SEPARADOR)
        x = 0
        for z in zonas:
            lienzo.paste(z, (x, 0))
            x += z.width + GAP
        piezas.append(lienzo)
    ancho = max(p.width for p in piezas)
    # Cada fila al mismo ancho (todas salen de la misma escala de pantalla).
    piezas = [p if p.width == ancho else p.resize((ancho, round(p.height * ancho / p.width)), Image.LANCZOS) for p in piezas]
    alto = sum(p.height for p in piezas) + GAP * (len(piezas) - 1)
    final = Image.new("RGB", (ancho, alto), SEPARADOR)
    y = 0
    for p in piezas:
        final.paste(p, (0, y))
        y += p.height + GAP
    return final


def mejorar(im):
    factor = max(2, round(1600 / im.width))
    im = im.resize((im.width * factor, im.height * factor), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=90, threshold=2))


def main():
    for nombre, filas in ZONAS.items():
        im = tapar(Image.open(ORIGEN / nombre).convert("RGB"), nombre)
        nueva = mejorar(armar(im, filas))
        nueva.save(DESTINO / nombre, "JPEG", quality=92, subsampling=0, optimize=True, progressive=True)
        print(f"{nombre}: {im.size} -> {nueva.size}")


if __name__ == "__main__":
    main()
