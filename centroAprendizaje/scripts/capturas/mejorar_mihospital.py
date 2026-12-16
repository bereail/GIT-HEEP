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
ZONAS = {
    # Formulario de ingreso y, abajo, el pie (Mesa de ayuda y versión).
    "login.jpg": [[(330, 15, 740, 150)], [(395, 474, 670, 506)]],
    # Barra superior (logo y menú a la izquierda, íconos y efector a la derecha), las tarjetas de la
    # izquierda con el menú lateral y las de la derecha con Accesos externos (sin cortar el logo del centro).
    "home.jpg": [[(0, 0, 250, 30), (880, 0, 1046, 30)], [(0, 30, 478, 130)], [(532, 75, 1046, 170)]],
    # Los dos paneles: Buscador de Pacientes y Altas del Día.
    "pacientes-inicio.jpg": [[(18, 38, 532, 78)], [(532, 38, 1046, 78)]],
    # La tabla de resultados en dos mitades (Nombre…Sexo / Sexo…Obra Social).
    "pacientes-resultado.jpg": [[(18, 15, 540, 116)], [(500, 15, 1046, 116)]],
    # Panel fijo de la izquierda, las pestañas y el comienzo de Datos Personales.
    "pacientes-ficha.jpg": [[(18, 40, 525, 232)]],
    # Columnas Sala…Reservadas, la fórmula del pie y la columna Acciones («Ingresar»).
    "salas.jpg": [[(18, 40, 700, 218), (996, 40, 1046, 218)]],
    # Accesos y alertas (mitad izquierda) y la parte derecha de los accesos (Informes, Nomenclador).
    "quirofano-inicio.jpg": [[(18, 40, 535, 440)], [(530, 40, 1046, 125)]],
    # Columna izquierda de la Ficha de la Cirugía hasta Datos Presuntivos.
    "nueva-cirugia.jpg": [[(18, 15, 530, 515)]],
    # Nombres de los módulos y, a la derecha, «+ Nuevo» y «Desactivar Módulo».
    "modulos-habilitados.jpg": [[(18, 38, 300, 168), (900, 38, 1046, 168)]],
}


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
        im = Image.open(ORIGEN / nombre).convert("RGB")
        nueva = mejorar(armar(im, filas))
        nueva.save(DESTINO / nombre, "JPEG", quality=92, subsampling=0, optimize=True, progressive=True)
        print(f"{nombre}: {im.size} -> {nueva.size}")


if __name__ == "__main__":
    main()
