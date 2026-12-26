"""Builds the trial artwork of preview/README.md, in the style of scripts/generate.py.

    python preview/build.py                # everything
    python preview/build.py section park   # only these

section  section A-A', animated
terrain  the site of the plan as a 3D model, written into preview/README.md
plant    estimated output of a fictional solar plant today, from Open-Meteo
park     the year as a solar farm, one panel per day
game     the shared parcel of preview/game.py
"""
import datetime as dt
import json
import math
import re
import sys
import urllib.request
from pathlib import Path

import numpy as np

ICI = Path(__file__).parent
sys.path.insert(0, str(ICI.parent / "scripts"))
import game  # noqa: E402
import generate as g  # noqa: E402
from generate import T, W, chemin, svg  # noqa: E402

SORTIE = ICI / "assets"


# --- Terrain 3D ----------------------------------------------------------------
def terrain():
    """Le site du plan en STL ASCII : relief, tables, bois et hameau, en 1/10 d'unité du plan."""
    faces = []
    X0, X1, Y0, Y1 = 330, 860, 0, 340
    def z(x, y):   # relief adouci, posé sur un socle
        return float(g.altitude(np.float64(x), np.float64(y))) * 1.05 + 55
    def p(x, y, h):
        return (x - (X0 + X1) / 2, (Y0 + Y1) / 2 - y, h)
    def quad(a, b, c, d):
        faces.extend(((a, b, c), (a, c, d)))
    xs, ys = np.linspace(X0, X1, 40), np.linspace(Y0, Y1, 26)
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            quad(p(x0, y1, z(x0, y1)), p(x1, y1, z(x1, y1)), p(x1, y0, z(x1, y0)), p(x0, y0, z(x0, y0)))
    for (y, sens) in ((Y1, 1), (Y0, -1)):
        for a, b in zip(xs, xs[1:]) if sens > 0 else zip(xs[1:], xs):
            quad(p(a, y, 0), p(b, y, 0), p(b, y, z(b, y)), p(a, y, z(a, y)))
    for (x, sens) in ((X1, 1), (X0, -1)):
        for a, b in zip(ys[1:], ys) if sens > 0 else zip(ys, ys[1:]):
            quad(p(x, a, 0), p(x, b, 0), p(x, b, z(x, b)), p(x, a, z(x, a)))
    quad(p(X0, Y0, 0), p(X1, Y0, 0), p(X1, Y1, 0), p(X0, Y1, 0))
    # Tables inclinées vers le sud, par rangées d'un seul tenant
    rangees = {}
    for x, y, n in g.tables():
        l = rangees.setdefault(float(y), [])
        if l and x - l[-1][1] < 4:
            l[-1][1] = x + n * g.MODULE
        else:
            l.append([x, x + n * g.MODULE])
    for y, blocs in rangees.items():
        for a, b in blocs:
            coupes = np.linspace(a, b, max(2, round((b - a) / 45) + 1))
            for x0, x1 in zip(coupes, coupes[1:]):
                bas, haut = y + 6, y   # plus raides que sur le plan, pour rester lisibles sans couleur
                zb = [z(x, bas) + 3 for x in (x0, x1)]
                zh = [z(x, haut) + 10 for x in (x0, x1)]
                s = [p(x0, bas, zb[0]), p(x1, bas, zb[1]), p(x1, haut, zh[1]), p(x0, haut, zh[0])]
                i = [p(x0, bas, zb[0] - 2), p(x1, bas, zb[1] - 2), p(x1, haut, zh[1] - 2), p(x0, haut, zh[0] - 2)]
                quad(*s)
                quad(*i[::-1])
                for k in range(4):
                    q = (k + 1) % 4
                    quad(i[k], i[q], s[q], s[k])
    # Bois : cônes à cinq pans, sur la lisière du plan
    alea, pris = np.random.default_rng(31), []
    bois = [(712, 6), (704, 34), (736, 74), (748, 116), (744, 158), (772, 184), (808, 192), (838, 180), (852, 180), (852, 6)]
    for _ in range(4000):
        x, y = alea.uniform(700, 852), alea.uniform(8, 192)
        if g.dans((x, y), bois) and all(math.hypot(x - a, y - b) > 15 for a, b, _ in pris):
            pris.append((x, y, alea.uniform(20, 30)))
    pris += [(x, y, 18) for x, y in ((470, 34), (456, 62), (412, 128), (446, 150), (440, 176), (404, 226), (388, 246), (740, 262), (754, 272), (766, 262))]
    for x, y, h in pris:
        tour = [p(x + 7 * math.cos(k * 2 * math.pi / 5), y - 7 * math.sin(k * 2 * math.pi / 5), z(x, y) - 1) for k in range(5)]
        faces.extend((tour[k], tour[(k + 1) % 5], p(x, y, z(x, y) + h)) for k in range(5))
    # Hameau et postes : murs et toit à deux pans
    for x, y, l, h, m in ((676, 296, 24, 13, 13), (708, 312, 16, 12, 11), (672, 320, 14, 11, 11), (595, 169, 10, 7, 7), (555, 259, 10, 7, 7)):
        sol = z(x + l / 2, y + h / 2)
        b = [p(x, y + h, sol - 4), p(x + l, y + h, sol - 4), p(x + l, y, sol - 4), p(x, y, sol - 4)]
        t = [(a, o, sol + m) for a, o, _ in b]
        for k in range(4):
            q = (k + 1) % 4
            quad(b[k], b[q], t[q], t[k])
        f0, f1 = p(x, y + h / 2, sol + m * 1.7), p(x + l, y + h / 2, sol + m * 1.7)
        quad(t[0], t[1], f1, f0)
        quad(t[2], t[3], f0, f1)
        faces.extend(((t[1], t[2], f1), (t[3], t[0], f0)))
    nb = lambda v: f"{v:.0f}" if abs(v - round(v)) < .05 else f"{v:.1f}"
    lignes = ["solid site"]
    for f in faces:
        n = np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0]))
        n = n / (np.linalg.norm(n) or 1)
        lignes.append("facet normal " + " ".join(f"{v:.2f}" for v in n) + "\nouter loop\n"
                      + "\n".join("vertex " + " ".join(map(nb, s)) for s in f) + "\nendloop\nendfacet")
    lignes.append("endsolid site")
    print("terrain", len(faces), "faces")
    return "\n".join(lignes)


# --- Centrale en direct ----------------------------------------------------------
LIEU, LAT, LON = "Toulouse", 43.60, 1.44
CRETE, ONDULEUR = 5.0, 4.2   # MWc installés, MW en sortie d'onduleurs
METEO = ("https://api.open-meteo.com/v1/forecast?latitude={}&longitude={}&minutely_15=global_tilted_irradiance,temperature_2m"
         "&current=temperature_2m,cloud_cover&tilt=25&azimuth=0&timezone=Europe%2FParis&forecast_days=1")


def puissance(eclairement, air):
    """MW : échauffement des modules, -0,35 %/°C au-delà de 25 °C, 12 % de pertes, écrêtage onduleur."""
    cellule = air + .028 * eclairement
    return min(ONDULEUR, max(0, CRETE * eclairement / 1000 * (1 - .0035 * (cellule - 25)) * .88))


def meteo():
    with urllib.request.urlopen(METEO.format(LAT, LON), timeout=60) as r:
        return json.load(r)


def centrale(c, m):
    H, gx, gy, l, h = 300, 330, 238, 490, 150
    q = m["minutely_15"]
    heure = lambda t: int(t[11:13]) + int(t[14:16]) / 60
    pts = [(heure(t), puissance(e or 0, a)) for t, e, a in zip(q["time"], q["global_tilted_irradiance"], q["temperature_2m"])]
    maintenant = heure(m["current"]["time"])
    actuel = float(np.interp(maintenant, *zip(*pts)))
    total, deja = sum(v for _, v in pts) / 4, sum(v for t, v in pts if t < maintenant) / 4
    X = lambda t: gx + l * (t - 5) / 17
    Y = lambda v: gy - h * v / 4.5
    aire = lambda s: f"M{X(s[0][0]):.1f} {gy}L{chemin([(X(t), Y(v)) for t, v in s])[1:]}L{X(s[-1][0]):.1f} {gy}Z"
    vus = [x for x in pts if 5 <= x[0] <= 22]
    passe = [x for x in vus if x[0] <= maintenant]
    o = [f'<defs><linearGradient id="or" x1="0" x2="0" y1="{gy-h}" y2="{gy}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{c["chaud"]}"/><stop offset=".45" stop-color="{c["soleil"]}"/></linearGradient>'
         f'<radialGradient id="halo"><stop offset=".2" stop-color="{c["soleil"]}" stop-opacity=".55"/><stop offset="1" stop-color="{c["soleil"]}" stop-opacity="0"/></radialGradient></defs>']
    for v in range(0, 5):
        o.append(f'<path d="M{gx} {Y(v):.1f}H{gx+l}" stroke="{c["grille"] if v else c["encre"]}"/>' + T(gx - 9, Y(v) + 5, str(v), 13.5, c["doux"], ancre="fin"))
    for t in range(6, 22, 3):
        o.append(T(X(t), gy + 21, f"{t}:00", 13.5, c["doux"], ancre="milieu"))
    o.append(T(gx, 52, "Output in MW, every 15 minutes", 14.5, c["doux"]))
    o.append(f'<path d="{aire(vus)}" fill="{c["soleil"]}" opacity=".22"/>'
             f'<path d="{chemin([(X(t), Y(v)) for t, v in vus if v > 0] or [(X(12), gy)])}" fill="none" stroke="{c["soleil"]}" stroke-width="1.6" stroke-dasharray="4 4"/>')
    if len(passe) > 1:
        o.append(f'<path d="{aire(passe)}" fill="url(#or)"/>')
    produit = actuel > .005
    if 5 <= maintenant <= 22:
        x, y = X(maintenant), Y(actuel)
        o.append(f'<path d="M{x:.1f} {gy}V{Y(4.5):.1f}" stroke="{c["encre"]}" stroke-dasharray="3 4"/>')
        if produit:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="24" fill="url(#halo)"><animate attributeName="r" values="18;28;18" dur="3s" repeatCount="indefinite"/></circle>')
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.5" fill="{c["soleil"] if produit else c["doux"]}" stroke="{c["fond"]}" stroke-width="2"/>')
    ciel = m["current"]["cloud_cover"]
    ciel = "clear sky" if ciel < 25 else "some clouds" if ciel < 60 else "cloudy" if ciel < 90 else "overcast"
    o.append(T(40, 96, f"{actuel:.1f} MW" if produit else "Night" if maintenant < 9 or maintenant > 16 else "0 MW", 54, c["encre"], 700))
    o.append(T(42, 124, f"at {m['current']['time'][11:16]}, {ciel}, {m['current']['temperature_2m']:.0f} °C", 16.5, c["doux"]))
    o.append(T(40, 186, f"{deja:.1f} MWh", 34, c["encre"], 700))
    o.append(T(42, 210, "produced today" + (f", {total:.1f} expected" if total - deja > .05 else ""), 16.5, c["doux"]))
    o.append(T(42, 256, f"Fictional {CRETE:.0f} MWp plant near {LIEU}.", 14.5, c["doux"]))
    o.append(T(42, 276, "Weather data by Open-Meteo.com", 14.5, c["doux"]))
    return svg(H, f"Estimated output of a fictional {CRETE:.0f} MWp solar plant near {LIEU}: {deja:.1f} MWh produced today at {m['current']['time'][11:16]}", c, o)


# --- L'année en parc solaire ------------------------------------------------------
def parc(c):
    H, ux, uy, ox, oy = 500, 12.4, 6.2, 104, 100
    jours, total, actifs, record = g.activite()
    an = max(jours).year
    debut = dt.date(an, 1, 1)
    decal = debut.weekday()
    iso = lambda s, j, z=0: (ox + (s - j) * ux * .98 + 6 * ux * .5, oy + (s * .92 + j * 1.15) * uy - z)
    haut = max(1, *jours.values())
    fin = (dt.date(an, 12, 31) - debut).days + decal
    semaines = fin // 7 + 1
    # Parcelle
    coins = [iso(-1.2, -1.2), iso(semaines + .7, -1.2), iso(semaines + .7, 7.7), iso(-1.2, 7.7)]
    o = [f'<path d="{chemin([(x, y + 7) for x, y in coins], True)}" fill="{c["strate1"]}"/><path d="{chemin(coins, True)}" fill="{c["pre"]}"/>'
         f'<path d="{chemin(coins, True)}" fill="none" stroke="{c["encre"]}" stroke-width="1.3" stroke-dasharray="7 3 1.5 3"/>']
    for m in range(1, 13):
        k = (dt.date(an, m, 1) - debut).days + decal
        x, y = iso(k / 7 + .6, 9.6)
        o.append(T(x, y + 6, dt.date(an, m, 1).strftime("%b"), 14.5, c["doux"], ancre="milieu"))
    ombres, sol, tables, reflets = [], [], {}, {}
    for n in range(semaines * 7):
        s, j = divmod(n, 7)
        jour = debut + dt.timedelta(n - decal)
        if jour.year != an:
            continue
        v = jours.get(jour, 0)
        a, b, d, e = iso(s + .1, j + .1), iso(s + .9, j + .1), iso(s + .9, j + .9), iso(s + .1, j + .9)
        if not v:
            x, y = iso(s + .5, j + .5)
            sol.append(f"M{x-1.6:.1f} {y:.1f}h3.2")
            continue
        z = 5 + 74 * math.sqrt(v / haut)
        ombres.append(chemin([a, b, d, e], True))
        cx, cy = iso(s + .5, j + .5)
        # Bord sud (vers l'avant) plus bas que le bord nord
        pan = [(a[0], a[1] - z - 4), (b[0], b[1] - z - 4), (d[0], d[1] - z + 2), (e[0], e[1] - z + 2)]
        milieu = [((pan[0][0] + pan[3][0]) / 2, (pan[0][1] + pan[3][1]) / 2), ((pan[1][0] + pan[2][0]) / 2, (pan[1][1] + pan[2][1]) / 2)]
        fort = v >= haut * .45
        tables.setdefault((s + j * 1.25, s), []).append(
            f'<path d="M{cx:.1f} {cy:.1f}V{cy-z:.1f}" stroke="{c["metal"]}" stroke-width="2"/>'
            f'<path d="{chemin(pan, True)}" fill="{c["soleil"] if fort else c["module2"] if v > haut * .08 else c["module"]}" stroke="{c["cadre"]}" stroke-width=".6"/>'
            f'<path d="{chemin(milieu)}" stroke="{c["cadre"]}" stroke-width=".5"/>')
        reflets.setdefault(s, []).append(chemin(pan, True))
    o.append(f'<path d="{"".join(sol)}" stroke="{c["herbe"]}" stroke-width="1.6"/><path d="{"".join(ombres)}" fill="{c["ombre"]}" opacity=".2"/>')
    # Les semaines se peignent d'arrière en avant ; un reflet parcourt le parc
    for _, t in sorted(tables.items()):
        o += t
    for s, r in reflets.items():
        t = .05 + .5 * s / semaines
        o.append(f'<path d="{"".join(r)}" fill="#fff" opacity="0"><animate attributeName="opacity" dur="9s" repeatCount="indefinite" values="0;0;.55;0;0" keyTimes="0;{t:.3f};{t+.03:.3f};{t+.08:.3f};1"/></path>')
    dernier = max(jours)
    o.append(T(W - 36, 82, total, 54, c["encre"], 700, ancre="fin") + T(W - 37, 109, f"contributions on GitHub in {an}", 17, c["doux"], ancre="fin"))
    o.append(T(36, H - 122, str(actifs), 38, c["encre"], 700) + T(37, H - 101, "active days", 16, c["doux"]))
    o.append(T(166, H - 122, str(record), 38, c["encre"], 700) + T(167, H - 101, "days in a row", 16, c["doux"]))
    o.append(T(37, H - 48, "One panel per day, taller on busy days.", 14.5, c["doux"]))
    o.append(T(37, H - 28, f"Data as of {dernier:%B} {dernier.day}, {an}.", 14.5, c["doux"]))
    return svg(H, f"{an} as a solar farm: {total} contributions, {actifs} active days, longest streak {record} days", c, o)


if __name__ == "__main__":
    choix = sys.argv[1:] or ["section", "terrain", "plant", "park", "game"]
    SORTIE.mkdir(exist_ok=True)
    if "terrain" in choix:
        f = ICI / "README.md"
        texte, n = re.subn(r"```stl\n.*?```", lambda _: f"```stl\n{terrain()}\n```", f.read_text(encoding="utf-8"), flags=re.S)
        if n != 1:
            raise SystemExit("3D block not found in preview/README.md")
        f.write_text(texte, encoding="utf-8", newline="\n")
    m = meteo() if "plant" in choix else None
    dessins = {"section": lambda c: g.coupe(c, anime=True), "plant": lambda c: centrale(c, m), "park": parc, "game": game.plateau}
    for nom in choix:
        for theme, c in g.THEMES.items() if nom in dessins else ():
            f = SORTIE / f"{nom}-{theme}.svg"
            f.write_text(dessins[nom](c), encoding="utf-8")
            print(f.name, f.stat().st_size // 1024, "Ko")
