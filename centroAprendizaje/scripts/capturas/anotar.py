"""Recorta un cuadro de video y le dibuja recuadros numerados. Uso desde Python: anotar(origen, destino, recorte, marcas)
marcas = [(x0,y0,x1,y1,"1"), ...] en coordenadas del cuadro original."""
from PIL import Image, ImageDraw, ImageFont
ROJO = (220, 38, 38)
def _fuente(t):
    try: return ImageFont.truetype("arialbd.ttf", t)
    except OSError: return ImageFont.load_default()
def anotar(origen, destino, recorte, marcas, ancho_max=1000, tapar=()):
    """tapar: rectángulos (coordenadas del cuadro) con datos personales: se cubren con gris antes de recortar."""
    im = Image.open(origen).convert("RGB")
    dt = ImageDraw.Draw(im)
    for caja in tapar:
        dt.rectangle(caja, fill=(203, 213, 225))
    im = im.crop(recorte)
    ox, oy = recorte[0], recorte[1]
    esc = 2  # dibujo a doble resolución para que los bordes queden suaves
    grande = im.resize((im.width * esc, im.height * esc), Image.LANCZOS)
    d = ImageDraw.Draw(grande)
    for x0, y0, x1, y1, num in marcas:
        caja = [(x0 - ox) * esc, (y0 - oy) * esc, (x1 - ox) * esc, (y1 - oy) * esc]
        d.rounded_rectangle(caja, radius=10 * esc, outline=ROJO, width=4 * esc)
        if num:
            r = 15 * esc
            cx, cy = caja[0] - r // 2, caja[1] - r // 2
            cx, cy = max(cx, r + 2), max(cy, r + 2)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ROJO, outline="white", width=2 * esc)
            d.text((cx, cy), num, fill="white", font=_fuente(20 * esc), anchor="mm")
    final = grande.resize((im.width, im.height), Image.LANCZOS)
    if final.width > ancho_max:
        final = final.resize((ancho_max, round(final.height * ancho_max / final.width)), Image.LANCZOS)
    final.save(destino, "JPEG", quality=88, optimize=True)
    return final.size
