"""python hoja.py <prefijo> <inicio> <paso> <salida.png>: hoja de miniaturas de cuadros/<prefijo>_tNNN.png"""
import sys, os, glob
from PIL import Image, ImageDraw, ImageFont
pre, ini, paso, sal = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
fs = [p for p in sorted(glob.glob(f"cuadros/{pre}_t*.png")) if (int(p[-7:-4]) - ini) % paso == 0]
w, h, cols = 427, 240, 6
hoja = Image.new("RGB", (cols * w, ((len(fs) + cols - 1) // cols) * h), "white"); d = ImageDraw.Draw(hoja)
f = ImageFont.truetype("arialbd.ttf", 26)
for i, p in enumerate(fs):
    x, y = (i % cols) * w, (i // cols) * h
    hoja.paste(Image.open(p).convert("RGB").resize((w, h)), (x, y))
    d.rectangle([x, y, x + 70, y + 32], fill="yellow"); d.text((x + 4, y + 2), p[-7:-4] + "s", fill="red", font=f)
hoja.save(sal); print(len(fs), hoja.size)
