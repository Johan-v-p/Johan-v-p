"""Piezas comunes para dibujar el perfil en SVG, estilo manga en blanco y negro.

El texto se convierte en trazos con JetBrains Mono (assets/fuentes), así el SVG se ve
igual en cualquier navegador sin cargar fuentes.
"""
import math
import random
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

RAIZ = Path(__file__).resolve().parent.parent
FUENTES = RAIZ / "assets" / "fuentes"

TONOS = {
    "tinta": {"bg": "#000000", "ink": "#ffffff", "muted": "#a6a6a6", "soft": "#3d3d3d"},
    "papel": {"bg": "#ffffff", "ink": "#000000", "muted": "#595959", "soft": "#c4c4c4"},
}


class Fuente:
    def __init__(self, archivo):
        self.font = TTFont(FUENTES / archivo)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm
        self.hmtx = self.font["hmtx"]

    def ancho(self, texto, size):
        total = 0
        for ch in texto:
            name = self.cmap.get(ord(ch), ".notdef")
            total += self.hmtx[name][0]
        return total * size / self.upm

    def trazo(self, texto, x, y, size, fill, anchor="start", extra=""):
        w = self.ancho(texto, size)
        if anchor == "middle":
            x -= w / 2
        elif anchor == "end":
            x -= w
        esc = size / self.upm
        pen = SVGPathPen(self.glyphs)
        cx = x
        for ch in texto:
            name = self.cmap.get(ord(ch), ".notdef")
            tp = TransformPen(pen, (esc, 0, 0, -esc, cx, y))
            self.glyphs[name].draw(tp)
            cx += self.hmtx[name][0] * esc
        d = pen.getCommands()
        return f'<path d="{d}" fill="{fill}"{extra}/>' if d else ""


REG = None
BOLD = None


def fuentes():
    global REG, BOLD
    if REG is None:
        REG = Fuente("JetBrainsMono-Regular.ttf")
        BOLD = Fuente("JetBrainsMono-ExtraBold.ttf")
    return REG, BOLD


def lineas_velocidad(cx, cy, r0, r1, color, semilla=7, n=150, ancho_max=2.6):
    """Cuñas finas que salen de (cx, cy), como las líneas de velocidad del manga."""
    rnd = random.Random(semilla)
    partes = []
    for i in range(n):
        a = (i + rnd.uniform(-0.35, 0.35)) * 2 * math.pi / n
        if rnd.random() < 0.18:
            continue
        w = rnd.uniform(0.004, 0.011) * ancho_max
        ri = r0 + rnd.uniform(0, r0 * 0.45)
        p1 = (cx + ri * math.cos(a), cy + ri * math.sin(a))
        p2 = (cx + r1 * math.cos(a - w), cy + r1 * math.sin(a - w))
        p3 = (cx + r1 * math.cos(a + w), cy + r1 * math.sin(a + w))
        partes.append(f"M{p1[0]:.1f} {p1[1]:.1f}L{p2[0]:.1f} {p2[1]:.1f}L{p3[0]:.1f} {p3[1]:.1f}Z")
    return f'<path d="{"".join(partes)}" fill="{color}"/>'


def explosion(cx, cy, r, fill, puntas=18, semilla=7, giro=-6):
    """Estrella de onomatopeya (la misma forma de la racha en Reto Diario)."""
    rnd = random.Random(semilla)
    pts = []
    for i in range(2 * puntas):
        a = math.pi * 2 * i / (2 * puntas) - math.pi / 2 + math.radians(giro)
        rr = r * (1 - rnd.uniform(0, 0.06)) if i % 2 == 0 else r * (0.78 + rnd.uniform(-0.04, 0.04))
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


def tramas(t, pre=""):
    """Patrones de screentone para barras y fondos."""
    ink = t["ink"]
    return f"""<defs>
  <pattern id="{pre}puntos" width="7" height="7" patternUnits="userSpaceOnUse"><circle cx="3.5" cy="3.5" r="1.5" fill="{ink}"/></pattern>
  <pattern id="{pre}puntos-suaves" width="8" height="8" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="1" fill="{t['muted']}"/></pattern>
  <pattern id="{pre}diagonal" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="3" height="8" fill="{ink}"/></pattern>
  <pattern id="{pre}horizontal" width="8" height="7" patternUnits="userSpaceOnUse"><rect width="8" height="2.5" fill="{ink}"/></pattern>
  <pattern id="{pre}cruzada" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="2" height="9" fill="{ink}"/><rect width="9" height="2" fill="{ink}"/></pattern>
</defs>"""


def caja_narracion(x, y, texto, size, t, fuente, pad=14):
    """Caja de narración: rectángulo de tinta con el texto en el color del papel."""
    w = fuente.ancho(texto, size) + pad * 2
    h = size * 1.55
    return (f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h:.1f}" fill="{t["ink"]}"/>'
            + fuente.trazo(texto, x + pad, y + h * 0.7, size, t["bg"])), w, h


def svg(ancho, alto, cuerpo, titulo):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho} {alto}" width="{ancho}" height="{alto}" role="img">'
            f'<title>{titulo}</title>{cuerpo}</svg>\n')
