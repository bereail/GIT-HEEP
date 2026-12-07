"""Revisión periódica de fuentes oficiales: ¿hay videos nuevos que nadie leyó?

Lista los videos del canal y de las listas oficiales de YouTube (con yt-dlp, sin
bajar nada) y avisa cuáles no aparecen ni en las lecciones (`content_*.json`)
ni en `timboDocumentacion/` (donde se anotan también los descartados, con el
motivo). Lo que aparezca como NUEVO hay que mirarlo y, si sirve para el
hospital, cotejarlo y cargarlo; si no, anotarlo en FAQ_SOPORTE_TIMBO.md 4.2.

    python scripts/revisar_fuentes.py

Conviene correrlo una vez por mes (y antes de cada tanda de contenido).
"""

import glob
import os
import re
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FUENTES = {
    "Canal Secretaría de Gestión Pública": "https://www.youtube.com/@SecretariadeGestionPublica/videos",
    "Lista Timbó Compras (proveedores)": "https://www.youtube.com/playlist?list=PLJKcMr5XTsSc5jJV-Uszw7OXCzG3LwG76",
    "Lista APP-TimboCompras (organismos)": "https://www.youtube.com/playlist?list=PLJKcMr5XTsSe33vph6nNpxnZpu8D3RsBE",
    # Las capacitaciones en vivo no aparecen en /videos (se encontraron 20 sin revisar el 06/12/2026).
    "Transmisiones en vivo del canal": "https://www.youtube.com/@SecretariadeGestionPublica/streams",
    "Cortos del canal": "https://www.youtube.com/@SecretariadeGestionPublica/shorts",
    "Lista Timboteca": "https://www.youtube.com/playlist?list=PLJKcMr5XTsSdd4pMVucLqmNkxroLsCOCc",
    "Lista Timbó para la Reforma": "https://www.youtube.com/playlist?list=PLJKcMr5XTsSfixVTVAyKaFSB-tU5tWo69",
    "Lista Gestión de Expedientes Electrónicos y Documentos Oficiales": "https://www.youtube.com/playlist?list=PLJKcMr5XTsSeas_KR19amw5rOqlBKD7__",
}


def ids_conocidos():
    """Ids de video que ya figuran en las lecciones o en la documentación."""
    textos = []
    for patron in ("scripts/content_*.json", "timboDocumentacion/**/*.md"):
        for ruta in glob.glob(os.path.join(RAIZ, patron), recursive=True):
            with open(ruta, encoding="utf-8", errors="ignore") as f:
                textos.append(f.read())
    return set(re.findall(r"[A-Za-z0-9_-]{11}", "\n".join(textos)))


def listar(url):
    r = subprocess.run(
        ["yt-dlp", "--flat-playlist", "--print", "%(id)s\t%(title)s", url],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if r.returncode:
        print(f"  (no se pudo leer: {r.stderr.strip().splitlines()[-1:]})")
    return [linea.split("\t", 1) for linea in r.stdout.splitlines() if "\t" in linea]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    conocidos = ids_conocidos()
    nuevos = 0
    for nombre, url in FUENTES.items():
        videos = listar(url)
        faltan = [(i, t) for i, t in videos if i not in conocidos]
        print(f"\n{nombre}: {len(videos)} videos, {len(faltan)} sin revisar")
        for i, t in faltan:
            print(f"  NUEVO  https://youtu.be/{i}  {t}")
        nuevos += len(faltan)
    print("\nTodo revisado." if not nuevos else f"\n{nuevos} video(s) para mirar.")


if __name__ == "__main__":
    main()
