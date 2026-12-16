"""Mejora las capturas de miHospital (static/img/mihospital) a partir de los
originales del manual (timboDocumentacion/manual_img), que no se tocan:

- saca el borde blanco de la derecha y de abajo;
- saca el espacio vacío entre el contenido y el pie de página (salvo en el
  login, donde el pie se explica en la lección);
- las agranda al doble y les da nitidez, para que el texto chico se lea mejor
  al ampliarlas;
- JPEG de calidad alta sin submuestreo de color (el texto no se ve borroso).

Uso: python scripts/capturas/mejorar_mihospital.py
"""
from pathlib import Path

from PIL import Image, ImageFilter

RAIZ = Path(__file__).resolve().parents[2]
ORIGEN = RAIZ / "timboDocumentacion" / "manual_img"
DESTINO = RAIZ / "app" / "static" / "img" / "mihospital"
CON_PIE = {"login.jpg"}  # el pie (Mesa de ayuda, versión) se menciona en la lección
TOL = 12


def _uniforme(valores):
    return max(valores) - min(valores) <= TOL


def recortar(im, nombre):
    g = im.convert("L")
    w, h = g.size
    px = g.load()
    fila = lambda y: _uniforme([px[x, y] for x in range(0, w, 2)])
    col = lambda x: _uniforme([px[x, y] for y in range(0, h, 2)])
    der = 0
    while der < w // 4 and col(w - 1 - der):
        der += 1
    abajo = h
    while abajo > h * 3 // 4 and fila(abajo - 1):
        abajo -= 1
    if nombre not in CON_PIE:
        # Pie de página: una franja con texto al final y, arriba, un espacio
        # vacío (filas iguales a la de arriba; la barra lateral oscura del
        # sistema no deja usar «fila de un solo color»).
        igual = lambda y: max(abs(px[x, y] - px[x, y - 1]) for x in range(0, w - der, 2)) <= TOL
        # Se busca, a menos de 60 px del final, el comienzo de una franja vacía
        # de al menos 30 px: lo que hay debajo es el pie.
        y = abajo - 1
        while y > abajo - 60:
            if igual(y):
                fin = y
                while y > h // 2 and igual(y):
                    y -= 1
                if fin - y >= 30:
                    abajo = min(h, y + 14)
                    break
            y -= 1
        # Y el fondo vacío que queda debajo del contenido: filas iguales a la
        # de arriba, hasta el borde inferior del último recuadro.
        antes = abajo
        while abajo > h // 8 and igual(abajo - 1):
            abajo -= 1
        if abajo < antes:
            abajo = min(antes, abajo + 14)
    return im.crop((0, 0, w - der, abajo))


def mejorar(im):
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=90, threshold=2))


def main():
    for origen in sorted(ORIGEN.glob("*.jpg")):
        destino = DESTINO / origen.name
        if not destino.exists():
            continue
        im = Image.open(origen).convert("RGB")
        nueva = mejorar(recortar(im, origen.name))
        nueva.save(destino, "JPEG", quality=92, subsampling=0, optimize=True, progressive=True)
        print(f"{origen.name}: {im.size} -> {nueva.size}")


if __name__ == "__main__":
    main()
