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


def avatar(tono):
    """Foto de perfil: iniciales en una explosión, centrada para el recorte circular de GitHub."""
    t = TONOS[tono]
    _, bold = fuentes()
    W = 1000
    c = W / 2
    cuerpo = (f'<rect width="{W}" height="{W}" fill="{t["bg"]}"/>'
              + lineas_velocidad(c, c, 330, 900, t["ink"], semilla=21, n=150, ancho_max=1.3)
              + explosion(c, c, 360, t["ink"], semilla=13, puntas=16)
              + f'<g transform="rotate(-6 {c} {c})">' + bold.trazo("JV", c, c + 118, 330, t["bg"], anchor="middle") + "</g>")
    return svg(W, W, cuerpo, "JV")


PROYECTOS = {
    "vigia": {"nombre": "Vigía", "lema": "Monitor de salud de servicios web",
              "stack": "FastAPI · PostgreSQL · httpx · Docker", "boom": ("UP", None), "repo": "vigia-api"},
    "devlog": {"nombre": "devlog", "lema": "Registro diario de estudio: sesiones, rachas y metas",
               "stack": "FastAPI · PostgreSQL · SQLAlchemy · Alembic · Docker", "boom": ("+1", "día"), "repo": "devlog-api"},
}


def banner_proyecto(slug, tono, social=False):
    """Banner del README de un repo (1280x320) o su imagen para compartir (1280x640)."""
    p = PROYECTOS[slug]
    t = TONOS[tono]
    reg, bold = fuentes()
    W, H = 1280, 640 if social else 320
    # tamaños: nombre, lema, stack, radio de la explosión, centro x de la explosión
    nz, lz, sz, rb, fx = (150, 26, 22, 150, 1095) if social else (110, 24, 21, 120, 1060)
    fy = H / 2
    alto = nz * 0.86 + lz * 1.6 + sz * 1.8 + 21 * 1.55 + (70 if social else 0) + 40
    y0 = (H - alto) / 2
    partes = [f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>',
              f'<clipPath id="marco"><rect x="6" y="6" width="{W - 12}" height="{H - 12}"/></clipPath>',
              f'<g clip-path="url(#marco)">{lineas_velocidad(fx, fy, rb + 20, 1500, t["ink"], semilla=17, n=200, ancho_max=1.05)}</g>']
    url = f"github.com/Johan-v-p/{p['repo']}"
    ancho_txt = max(bold.ancho(p["nombre"], nz), reg.ancho(p["lema"], lz), reg.ancho(p["stack"], sz), reg.ancho(url, 22)) + 80
    partes.append(f'<rect x="6" y="{y0 - 14:.0f}" width="{ancho_txt:.0f}" height="{alto + 28:.0f}" fill="{t["bg"]}"/>')
    caja, _, h = caja_narracion(44, y0, "Proyecto de Johan Vallecilla", 21, t, bold)
    partes.append(caja)
    yn = y0 + h + nz * 0.86
    partes.append(bold.trazo(p["nombre"], 38, yn, nz, t["ink"]))
    yl = yn + lz * 1.7
    partes.append(reg.trazo(p["lema"], 44, yl, lz, t["ink"]))
    partes.append(reg.trazo(p["stack"], 44, yl + sz * 1.75, sz, t["muted"]))
    if social:
        yu = yl + sz * 1.75 + 36
        partes.append(f'<rect x="44" y="{yu:.0f}" width="{reg.ancho(url, 22) + 28:.0f}" height="40" fill="none" stroke="{t["ink"]}" stroke-width="2.5"/>')
        partes.append(reg.trazo(url, 58, yu + 27, 22, t["ink"]))
    partes.append(explosion(fx, fy, rb, t["ink"], semilla=5))
    big, small = p["boom"]
    g = f'<g transform="rotate(-6 {fx} {fy})">'
    if small:
        g += bold.trazo(big, fx, fy + rb * 0.12, rb * 0.65, t["bg"], anchor="middle") + bold.trazo(small, fx, fy + rb * 0.43, rb * 0.25, t["bg"], anchor="middle")
    else:
        g += bold.trazo(big, fx, fy + rb * 0.25, rb * 0.77, t["bg"], anchor="middle")
    partes.append(g + "</g>")
    partes.append(f'<rect x="3" y="3" width="{W - 6}" height="{H - 6}" fill="none" stroke="{t["ink"]}" stroke-width="6"/>')
    return svg(W, H, "".join(partes), f"{p['nombre']}: {p['lema']}. {p['stack']}.")


def extras(destino):
    """Avatar y arte de los repos de proyectos, fuera de este repo."""
    destino = Path(destino)
    for tono in TONOS:
        (destino / "avatar").mkdir(parents=True, exist_ok=True)
        (destino / "avatar" / f"avatar-{tono}.svg").write_text(avatar(tono))
        for slug, p in PROYECTOS.items():
            d = destino / p["repo"]
            d.mkdir(parents=True, exist_ok=True)
            (d / f"banner-{tono}.svg").write_text(banner_proyecto(slug, tono))
            (d / f"social-{tono}.svg").write_text(banner_proyecto(slug, tono, social=True))
    print("extras listos en", destino)


def main():
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "--extras":
        return extras(sys.argv[2])
    ASSETS.mkdir(exist_ok=True)
    for tono in TONOS:
        (ASSETS / f"banner-{tono}.svg").write_text(banner(tono))
        (ASSETS / f"stack-{tono}.svg").write_text(stack(tono))
        for slug, texto in SECCIONES.items():
            (ASSETS / f"titulo-{slug}-{tono}.svg").write_text(encabezado(texto, tono))
    print("arte listo en", ASSETS)


if __name__ == "__main__":
    main()
