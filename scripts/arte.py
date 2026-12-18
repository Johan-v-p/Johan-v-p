"""Dibuja el arte fijo del perfil (banner, encabezados y stack) en Tinta y Papel.

Uso: python scripts/arte.py   → escribe los SVG en assets/
"""
import json
from pathlib import Path

from svg import RAIZ, TONOS, caja_narracion, explosion, fuentes, lineas_velocidad, svg

ASSETS = RAIZ / "assets"

NOMBRE = "Johan Vallecilla"
ROL = "Backend + DevOps · Colombia"
STACK_LINEA = "Python · FastAPI · PostgreSQL · Docker · Linux"
PROMPT = "johan@valle-homelab:~$ docker compose up -d"

SECCIONES = {
    "sobre-mi": "Sobre mí",
    "stack": "Stack",
    "proyectos": "Proyectos",
    "estadisticas": "Estadísticas",
    "contribuciones": "Contribuciones",
}


def banner(tono):
    t = TONOS[tono]
    reg, bold = fuentes()
    W, H = 1280, 400
    fx, fy = 1050, 205
    partes = [f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>',
              '<clipPath id="marco"><rect x="6" y="6" width="1268" height="388"/></clipPath>',
              f'<g clip-path="url(#marco)">{lineas_velocidad(fx, fy, 150, 1500, t["ink"], semilla=11, n=210, ancho_max=1.05)}</g>']
    # zona del texto: tapa las líneas como en una viñeta de narración
    partes.append(f'<rect x="6" y="52" width="{bold.ancho(NOMBRE, 86) + 76:.0f}" height="292" fill="{t["bg"]}"/>')
    caja, _, _ = caja_narracion(44, 74, ROL, 24, t, bold)
    partes.append(caja)
    partes.append(bold.trazo(NOMBRE, 40, 206, 86, t["ink"]))
    partes.append(reg.trazo(STACK_LINEA, 44, 256, 25, t["ink"]))
    partes.append(f'<rect x="44" y="282" width="{reg.ancho(PROMPT, 21) + 64:.0f}" height="40" fill="none" stroke="{t["ink"]}" stroke-width="2.5"/>')
    partes.append(reg.trazo(PROMPT, 58, 309, 21, t["ink"]))
    cx = 58 + reg.ancho(PROMPT, 21) + 8
    partes.append(f'<rect x="{cx:.1f}" y="292" width="13" height="22" fill="{t["ink"]}"><animate attributeName="opacity" values="1;0;1" keyTimes="0;0.5;1" dur="1.1s" calcMode="discrete" repeatCount="indefinite"/></rect>')
    # la explosión: el /health de Vigía responde
    partes.append(explosion(fx, fy, 132, t["ink"], semilla=5))
    partes.append(f'<g transform="rotate(-6 {fx} {fy})">'
                  + bold.trazo("200", fx, fy + 12, 74, t["bg"], anchor="middle")
                  + bold.trazo("OK", fx, fy + 56, 38, t["bg"], anchor="middle") + "</g>")
    partes.append(f'<rect x="3" y="3" width="{W - 6}" height="{H - 6}" fill="none" stroke="{t["ink"]}" stroke-width="6"/>')
    return svg(W, H, "".join(partes), f"{NOMBRE}. {ROL}. {STACK_LINEA}.")


def encabezado(texto, tono):
    t = TONOS[tono]
    _, bold = fuentes()
    W, H = 1280, 76
    caja, w, h = caja_narracion(0, 8, texto, 30, t, bold, pad=18)
    cuerpo = caja + f'<rect x="0" y="{8 + h - 5:.1f}" width="{W}" height="5" fill="{t["ink"]}"/>'
    return svg(W, H, cuerpo, texto)


def stack(tono):
    t = TONOS[tono]
    _, bold = fuentes()
    data = json.loads((RAIZ / "scripts" / "iconos.json").read_text())["iconos"]
    cols, gap, tw, th = 6, 16, 200, 164
    filas = (len(data) + cols - 1) // cols
    W, H = cols * tw + (cols - 1) * gap, filas * th + (filas - 1) * gap + 8
    partes = []
    for i, ic in enumerate(data):
        x = (i % cols) * (tw + gap)
        y = (i // cols) * (th + gap)
        partes.append(f'<rect x="{x + 2}" y="{y + 2}" width="{tw - 4}" height="{th - 4}" fill="{t["bg"]}" stroke="{t["ink"]}" stroke-width="4"/>')
        s = 64 / 24
        partes.append(f'<path transform="translate({x + tw / 2 - 32:.1f} {y + 26}) scale({s:.4f})" d="{ic["d"]}" fill="{t["ink"]}"/>')
        partes.append(bold.trazo(ic["nombre"], x + tw / 2, y + 134, 22, t["ink"], anchor="middle"))
    nombres = ", ".join(ic["nombre"] for ic in data)
    return svg(W, H, "".join(partes), f"Stack: {nombres}.")


def main():
    ASSETS.mkdir(exist_ok=True)
    for tono in TONOS:
        (ASSETS / f"banner-{tono}.svg").write_text(banner(tono))
        (ASSETS / f"stack-{tono}.svg").write_text(stack(tono))
        for slug, texto in SECCIONES.items():
            (ASSETS / f"titulo-{slug}-{tono}.svg").write_text(encabezado(texto, tono))
    print("arte listo en", ASSETS)


if __name__ == "__main__":
    main()
