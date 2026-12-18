"""Dibuja el tablero de estadísticas del perfil (racha, números del año y lenguajes).

En GitHub Actions lee los datos con la API GraphQL usando GITHUB_TOKEN.
Uso:
  python scripts/tarjetas.py --usuario Johan-v-p --salida dist
  python scripts/tarjetas.py --demo --salida dist      # datos de ejemplo, sin red
"""
import argparse
import datetime as dt
import json
import os
import urllib.request
from pathlib import Path

from svg import TONOS, caja_narracion, explosion, fuentes, lineas_velocidad, svg, tramas

API = "https://api.github.com/graphql"
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]

Q_PERFIL = """
query($login: String!) {
  user(login: $login) {
    createdAt
    contributionsCollection { contributionYears }
    pullRequests { totalCount }
    issues { totalCount }
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } }
      }
    }
  }
}"""

Q_ANIO = """
query($login: String!, $desde: DateTime!, $hasta: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $desde, to: $hasta) {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      restrictedContributionsCount
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
  }
}"""


def gql(query, variables, token):
    req = urllib.request.Request(API, data=json.dumps({"query": query, "variables": variables}).encode(),
                                 headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                                          "User-Agent": "perfil-johan"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(f"Error de la API: {data['errors']}")
    return data["data"]


def rachas(dias, hoy):
    """dias: {fecha ISO: contribuciones}. La racha actual sigue viva si hoy aún no hay commits."""
    fechas = sorted(dias)
    mejor = cur = 0
    previo = None
    for f in fechas:
        d = dt.date.fromisoformat(f)
        if d > hoy:
            break
        if dias[f] > 0:
            cur = cur + 1 if previo and (d - previo).days == 1 else 1
            previo = d
            mejor = max(mejor, cur)
        else:
            cur = 0
            previo = None
    actual = 0
    d = hoy if dias.get(hoy.isoformat(), 0) > 0 else hoy - dt.timedelta(days=1)
    while dias.get(d.isoformat(), 0) > 0:
        actual += 1
        d -= dt.timedelta(days=1)
    return actual, mejor


def datos_reales(usuario, token):
    hoy = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).date()  # hora de Colombia
    p = gql(Q_PERFIL, {"login": usuario}, token)["user"]
    dias, anio = {}, {}
    for y in sorted(p["contributionsCollection"]["contributionYears"]):
        desde = f"{y}-01-01T00:00:00Z"
        hasta = f"{y}-12-31T23:59:59Z"
        c = gql(Q_ANIO, {"login": usuario, "desde": desde, "hasta": hasta}, token)["user"]["contributionsCollection"]
        for w in c["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                dias[d["date"]] = d["contributionCount"]
        if y == hoy.year:
            anio = c
    actual, mejor = rachas(dias, hoy)
    langs = {}
    for r in p["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    return {
        "hoy": hoy.isoformat(),
        "anio": hoy.year,
        "racha": actual,
        "mejor": mejor,
        "total": sum(dias.values()),
        "contrib_anio": anio.get("contributionCalendar", {}).get("totalContributions", 0),
        "commits": anio.get("totalCommitContributions", 0) + anio.get("restrictedContributionsCount", 0),
        "prs": anio.get("totalPullRequestContributions", 0),
        "issues": anio.get("totalIssueContributions", 0),
        "repos": p["repositories"]["totalCount"],
        "estrellas": sum(r["stargazerCount"] for r in p["repositories"]["nodes"]),
        "lenguajes": langs,
    }


def datos_demo():
    return {"hoy": dt.date.today().isoformat(), "anio": dt.date.today().year, "racha": 13, "mejor": 21, "total": 418,
            "contrib_anio": 362, "commits": 291, "prs": 14, "issues": 5, "repos": 9, "estrellas": 3,
            "lenguajes": {"Python": 52000, "HTML": 21000, "JavaScript": 13000, "CSS": 9000, "Shell": 4000, "Dockerfile": 900}}


def num(n):
    return f"{n:,}".replace(",", ".")


def tablero(d, tono):
    t = TONOS[tono]
    reg, bold = fuentes()
    W, H = 1280, 420
    g, borde = 18, 5
    partes = [tramas(t)]
    # ── panel 1: la racha en una explosión ──
    x1, w1 = 0, 400
    cx, cy = x1 + w1 / 2, 196
    partes.append(f'<clipPath id="p1"><rect x="{x1 + borde}" y="{borde}" width="{w1 - 2 * borde}" height="{H - 2 * borde}"/></clipPath>')
    partes.append(f'<rect x="{x1}" y="0" width="{w1}" height="{H}" fill="{t["bg"]}"/>')
    partes.append(f'<g clip-path="url(#p1)">{lineas_velocidad(cx, cy, 120, 700, t["ink"], semilla=3, n=120, ancho_max=1.1)}</g>')
    partes.append(explosion(cx, cy, 118, t["ink"], semilla=9))
    partes.append(f'<g transform="rotate(-6 {cx} {cy})">'
                  + bold.trazo(str(d["racha"]), cx, cy + 22, 88 if d["racha"] < 100 else 66, t["bg"], anchor="middle")
                  + bold.trazo("día" if d["racha"] == 1 else "días", cx, cy + 58, 24, t["bg"], anchor="middle") + "</g>")
    caja, _, _ = caja_narracion(x1, 0, "Racha actual", 24, t, bold)
    partes.append(caja)
    partes.append(f'<rect x="{x1 + 22}" y="{H - 76}" width="{w1 - 44}" height="52" fill="{t["bg"]}" stroke="{t["ink"]}" stroke-width="3"/>')
    partes.append(bold.trazo(f"Mejor racha: {d['mejor']} día" + ("" if d["mejor"] == 1 else "s"), cx, H - 42, 22, t["ink"], anchor="middle"))
    partes.append(f'<rect x="{x1 + borde / 2}" y="{borde / 2}" width="{w1 - borde}" height="{H - borde}" fill="none" stroke="{t["ink"]}" stroke-width="{borde}"/>')

    # ── panel 2: números del año ──
    x2, w2 = w1 + g, 400
    partes.append(f'<rect x="{x2 + borde / 2}" y="{borde / 2}" width="{w2 - borde}" height="{H - borde}" fill="{t["bg"]}" stroke="{t["ink"]}" stroke-width="{borde}"/>')
    caja, _, _ = caja_narracion(x2, 0, f"Este año · {d['anio']}", 24, t, bold)
    partes.append(caja)
    filas = [("Contribuciones", d["contrib_anio"]), ("Commits", d["commits"]), ("Pull requests", d["prs"]),
             ("Issues", d["issues"]), ("Repos públicos", d["repos"]), ("Estrellas", d["estrellas"])]
    y = 92
    for i, (k, v) in enumerate(filas):
        partes.append(reg.trazo(k, x2 + 28, y, 22, t["ink"]))
        partes.append(bold.trazo(num(v), x2 + w2 - 28, y + 1, 28, t["ink"], anchor="end"))
        if i < len(filas) - 1:
            partes.append(f'<line x1="{x2 + 28}" y1="{y + 18}" x2="{x2 + w2 - 28}" y2="{y + 18}" stroke="{t["soft"]}" stroke-width="2" stroke-dasharray="4 5"/>')
        y += 52
    partes.append(reg.trazo(f"{num(d['total'])} contribuciones desde el inicio", x2 + w2 / 2, H - 22, 17, t["muted"], anchor="middle"))

    # ── panel 3: lenguajes con tramas ──
    x3 = x2 + w2 + g
    w3 = W - x3
    partes.append(f'<rect x="{x3 + borde / 2}" y="{borde / 2}" width="{w3 - borde}" height="{H - borde}" fill="{t["bg"]}" stroke="{t["ink"]}" stroke-width="{borde}"/>')
    caja, _, _ = caja_narracion(x3, 0, "Lenguajes", 24, t, bold)
    partes.append(caja)
    total = sum(d["lenguajes"].values()) or 1
    top = sorted(d["lenguajes"].items(), key=lambda kv: -kv[1])[:5]
    rellenos = [t["ink"], "url(#diagonal)", "url(#puntos)", "url(#cruzada)", "url(#horizontal)"]
    y = 96
    bw = w3 - 56
    for i, (nombre, size) in enumerate(top):
        pct = size * 100 / total
        partes.append(bold.trazo(nombre, x3 + 28, y, 21, t["ink"]))
        partes.append(reg.trazo(f"{pct:.1f} %".replace(".", ","), x3 + w3 - 28, y, 19, t["ink"], anchor="end"))
        partes.append(f'<rect x="{x3 + 28}" y="{y + 11}" width="{bw}" height="22" fill="none" stroke="{t["ink"]}" stroke-width="2.5"/>')
        partes.append(f'<rect x="{x3 + 28}" y="{y + 11}" width="{max(3, bw * pct / 100):.1f}" height="22" fill="{rellenos[i]}" stroke="{t["ink"]}" stroke-width="2.5"/>')
        y += 62
    if not top:
        partes.append(reg.trazo("Todavía sin código público", x3 + w3 / 2, 200, 20, t["muted"], anchor="middle"))
    f = dt.date.fromisoformat(d["hoy"])
    partes.append(reg.trazo(f"actualizado {f.day} {MESES[f.month - 1]} {f.year}", x3 + w3 / 2, H - 22, 17, t["muted"], anchor="middle"))

    dias = lambda n: f"{n} día" if n == 1 else f"{n} días"
    resumen = (f"Racha actual de {dias(d['racha'])} (mejor: {dias(d['mejor'])}). En {d['anio']}: {d['contrib_anio']} contribuciones, "
               f"{d['commits']} commits, {d['prs']} pull requests, {d['issues']} issues. Lenguajes: "
               + ", ".join(f"{n} {s * 100 / total:.0f} %" for n, s in top) + ".")
    return svg(W, H, "".join(partes), resumen)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--usuario", default=os.environ.get("GITHUB_REPOSITORY_OWNER", "Johan-v-p"))
    ap.add_argument("--salida", default="dist")
    ap.add_argument("--demo", action="store_true")
    a = ap.parse_args()
    if a.demo:
        d = datos_demo()
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise SystemExit("Falta GITHUB_TOKEN (o usa --demo).")
        d = datos_reales(a.usuario, token)
    out = Path(a.salida)
    out.mkdir(parents=True, exist_ok=True)
    for tono in TONOS:
        (out / f"tablero-{tono}.svg").write_text(tablero(d, tono))
    print(json.dumps({k: v for k, v in d.items() if k != "lenguajes"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
