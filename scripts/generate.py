"""Generates the profile artwork (light and dark) into assets/.

The plan and the section share one terrain: section A-A' is sampled along the
line drawn on the plan.

    pip install numpy contourpy fonttools
    python scripts/generate.py         # everything
    python scripts/generate.py year    # only the year, and its text in README.md

Text is converted to outlines with Bahnschrift, which ships with Windows.
"""
import datetime as dt
import json
import math
import re
import sys
from pathlib import Path

import contourpy
import numpy as np
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ICI = Path(__file__).parent
SORTIE = ICI.parent / "assets"
POLICE = "C:/Windows/Fonts/bahnschrift.ttf"
W = 860

THEMES = {
    "light": dict(fond="#FBFCFA", bord="#D3DAD4", encre="#17262B", doux="#506168", courbe="#C48A56",
                  bois="#D3E6C8", arbre="#6E9C62", eau="#4F9CCB", panneau="#234E8F",
                  soleil="#F0A800", chaud="#D9541E", sol="#DDBE98", grille="#D9DFDA", pre="#D5E0B4", piste="#F3E9D3", module="#17305A", module2="#234478", cadre="#B9CBE2", toitposte="#F4F4F0", ombre="#1D2B33", relief="#E3C79C", eclat="#FFFFFF", force=.2,
                  arbre2="#8DB879", tronc="#6B4B32", toit="#C8502F", cellule="#7FA6DC", metal="#7D8B92", ciel="#DCECF4", lointain="#C9DCD3",
                  herbe="#7FAE68", strate1="#CFA97F", strate2="#BF9468", strate3="#AF8156"),
    "dark": dict(fond="#10191C", bord="#2B3A3F", encre="#EAF1EE", doux="#9DB0B3", courbe="#8F6B49",
                   bois="#1C3527", arbre="#3B6B47", eau="#4C97C4", panneau="#6FA4EA",
                   soleil="#FFC62E", chaud="#FF7A3D", sol="#4A3828", grille="#2A383C", pre="#24382A", piste="#5C5241", module="#2D5796", module2="#3B6DB4", cadre="#A9C6EE", toitposte="#D8DEDC", ombre="#000000", relief="#5A4A33", eclat="#C9D8D2", force=.03,
                   arbre2="#4F8558", tronc="#8A6A4E", toit="#E0704D", cellule="#2F5C99", metal="#8FA0A6", ciel="#17303B", lointain="#1D3A3C",
                   herbe="#4E7D4B", strate1="#403022", strate2="#36281D", strate3="#2C2118"),
}


# --- Texte vectorisé ---------------------------------------------------------
class Texte:
    def __init__(self):
        self.polices = {}

    def _police(self, graisse, chasse):
        cle = (graisse, chasse)
        if cle not in self.polices:
            f = instantiateVariableFont(TTFont(POLICE), {"wght": graisse, "wdth": chasse})
            self.polices[cle] = (f, f.getGlyphSet(), f.getBestCmap())
        return self.polices[cle]

    def __call__(self, x, y, texte, taille, couleur, graisse=400, chasse=100, ancre="debut", halo=None):
        f, glyphes, cmap = self._police(graisse, chasse)
        e = taille / f["head"].unitsPerEm
        noms = [cmap[ord(c)] for c in texte]
        largeur = sum(glyphes[n].width for n in noms) * e
        x -= {"debut": 0, "milieu": largeur / 2, "fin": largeur}[ancre]
        stylo = SVGPathPen(glyphes, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for n in noms:
            glyphes[n].draw(TransformPen(stylo, (e, 0, 0, -e, x, y)))
            x += glyphes[n].width * e
        contour = f' stroke="{halo}" stroke-width="5" stroke-linejoin="round" paint-order="stroke"' if halo else ""
        return f'<path fill="{couleur}"{contour} d="{stylo.getCommands()}"/>'


T = Texte()


def chemin(points, ferme=False):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + ("Z" if ferme else "")


def svg(hauteur, titre, c, corps):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {hauteur}" role="img"><title>{titre}</title>'
            f'<defs><clipPath id="cadre"><rect width="{W}" height="{hauteur}" rx="10"/></clipPath></defs>'
            f'<g clip-path="url(#cadre)"><rect width="{W}" height="{hauteur}" fill="{c["fond"]}"/>{"".join(corps)}</g>'
            f'<rect x=".5" y=".5" width="{W-1}" height="{hauteur-1}" rx="9.5" fill="none" stroke="{c["bord"]}"/></svg>')


# --- Terrain commun au plan et à la coupe ------------------------------------
H_PLAN = 340
A, B = (412, 302), (834, 60)
PARCELLE = [(508, 104), (676, 74), (728, 186), (702, 268), (540, 278), (486, 200)]


def altitude(x, y):
    def bosse(cx, cy, sx, sy, h, a=0):
        dx, dy = x - cx, y - cy
        u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        return h * np.exp(-(u / sx) ** 2 - (v / sy) ** 2)
    return (bosse(790, 40, 230, 170, 95, .3) + bosse(560, -30, 170, 120, 40) + bosse(250, 20, 190, 120, 46, -.3)
            + bosse(60, 330, 210, 130, 52, .2) + bosse(860, 330, 120, 90, 34)
            + 5 * np.sin(x / 47 + y / 70) + 4 * np.sin(y / 38 - x / 90) - bosse(400, 190, 60, 260, 22, -.35))


def dans(p, poly):
    x, y, r = *p, False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            r = not r
    return r


def retrait(p, poly):
    d = 1e9
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        t = max(0, min(1, ((p[0] - x1) * (x2 - x1) + (p[1] - y1) * (y2 - y1)) / ((x2 - x1) ** 2 + (y2 - y1) ** 2)))
        d = min(d, math.hypot(p[0] - x1 - t * (x2 - x1), p[1] - y1 - t * (y2 - y1)))
    return d


MODULE, HAUT = 3, 10.4   # largeur d'un module, profondeur au sol d'une table (2 modules en portrait)
POSTES = [(600, 172), (560, 262)]


def tables():
    """Tables fixes orientées sud : 2 x 9 modules, demi-tables en bout de rangée."""
    for y in np.arange(92, 272, 17.0):
        for x in np.arange(486, 726, 9 * MODULE + 2.2):
            for debut, n in ((0, 9), (0, 5), (4, 5)):
                g, d = x + debut * MODULE, x + (debut + n) * MODULE
                coins = [(g, y), (d, y), (d, y + HAUT), (g, y + HAUT)]
                libre = all(d < px - 7 or g > px + 7 or y + HAUT < py - 5 or y > py + 5 for px, py in POSTES)
                if libre and abs((y + HAUT / 2) - 172) > 9 and all(dans(q, PARCELLE) and retrait(q, PARCELLE) > 13 for q in coins):
                    yield g, y, n
                    break


def region(gen, bas, haut=1e9):
    """Surface comprise entre deux niveaux, en un seul chemin SVG."""
    points, decalages = gen.filled(bas, haut)
    return "".join(chemin(p[a:b], True) for p, d in zip(points, decalages) for a, b in zip(d[:-1], d[1:]) if b - a > 5)


def arbre(x, y, r, c):
    return (f'<circle cx="{x+r*.35:.1f}" cy="{y-r*.6:.1f}" r="{r:.1f}" fill="{c["ombre"]}" opacity=".28"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{c["arbre"]}"/>'
            f'<circle cx="{x-r*.22:.1f}" cy="{y+r*.28:.1f}" r="{r*.55:.1f}" fill="{c["arbre2"]}"/>')


def plan(c):
    xs, ys = np.linspace(-4, W + 4, 218), np.linspace(-4, H_PLAN + 4, 88)
    gx, gy = np.meshgrid(xs, ys)
    z = altitude(gx, gy)
    gen = contourpy.contour_generator(xs, ys, z, fill_type="OuterOffset")
    zy, zx = np.gradient(z, ys, xs)
    # Éclairage du relief depuis le nord-ouest, comme sur une carte
    lumiere = (zx * .7 + zy * .7) * 1.6 / np.sqrt(1 + 2.5 * (zx ** 2 + zy ** 2))
    gl = contourpy.contour_generator(xs, ys, lumiere, fill_type="OuterOffset")
    go = contourpy.contour_generator(xs, ys, -lumiere, fill_type="OuterOffset")
    o = [f'<defs><linearGradient id="f" x1="0" x2="1"><stop offset=".25" stop-color="#fff" stop-opacity=".2"/>'
         f'<stop offset=".5" stop-color="#fff"/></linearGradient><mask id="m"><rect width="{W}" height="{H_PLAN}" fill="url(#f)"/></mask></defs>',
         '<g mask="url(#m)">']
    for n in range(0, 110, 18):
        o.append(f'<path d="{region(gen, n)}" fill="{c["relief"]}" opacity=".16"/>')
    for n in (.12, .3, .5, .75):
        o.append(f'<path d="{region(go, n)}" fill="{c["ombre"]}" opacity=".055"/>')
        o.append(f'<path d="{region(gl, n)}" fill="{c["eclat"]}" opacity="{c["force"]}"/>')
    o.append('<g fill="none" stroke-linejoin="round">')
    for i, niveau in enumerate(np.arange(-24, 130, 6)):
        d = "".join(chemin(l) for l in gen.lines(niveau) if len(l) > 6)
        if d:
            o.append(f'<path d="{d}" stroke="{c["courbe"]}" stroke-width="{1.5 if i % 5 == 0 else .65}"/>')
    o.append("</g></g>")
    eau = "M462 -5C436 50 452 90 428 140S432 220 400 254S362 306 346 350"
    o.append(f'<path d="{eau}" fill="none" stroke="{c["eau"]}" stroke-width="5"/>')
    # Chemin d'accès, hameau
    route = "M597 276C600 296 640 300 652 350"
    o.append(f'<path d="{route}" fill="none" stroke="{c["encre"]}" stroke-width="7" opacity=".55"/><path d="{route}" fill="none" stroke="{c["fond"]}" stroke-width="5"/>')
    for x, y, l, h, a in ((676, 296, 24, 13, 14), (708, 312, 16, 12, 14), (672, 320, 14, 11, 14)):
        o.append(f'<g transform="rotate({a} {x} {y})"><path d="M{x+2} {y-4}h{l}v{h}h-{l}Z" fill="{c["ombre"]}" opacity=".3"/><path d="M{x} {y}h{l}v{h}h-{l}Z" fill="{c["toit"]}"/><path d="M{x} {y+h/2}h{l}" stroke="{c["fond"]}" stroke-width=".8"/></g>')
    # Bois et ripisylve
    alea = np.random.default_rng(31)
    bois = [(712, -12), (704, 34), (736, 74), (748, 116), (744, 158), (772, 184), (808, 192), (838, 180), (880, 196), (880, -12)]
    pris = []
    for _ in range(9000):
        p = (alea.uniform(700, 872), alea.uniform(-8, 200))
        d = 7.5 + 4 * alea.random()
        if dans(p, bois) and math.hypot(p[0] - B[0], p[1] - B[1]) > 24 and all(math.hypot(p[0] - q[0], p[1] - q[1]) > (d + q[2]) * .78 for q in pris):
            pris.append((*p, d))
    for x, y, d in ((470, 34, 8), (456, 62, 7), (412, 128, 8), (446, 150, 7), (440, 176, 8), (404, 226, 7), (388, 246, 8), (740, 262, 7), (754, 272, 8), (766, 262, 6)):
        pris.append((x, y, d))
    o += [arbre(x, y, d, c) for x, y, d in sorted(pris, key=lambda q: q[1])]
    # Parc : prairie, piste périphérique, clôture, tables et postes de transformation
    mx, my = (sum(q[k] for q in PARCELLE) / len(PARCELLE) for k in (0, 1))
    piste = [(mx + (x - mx) * .925, my + (y - my) * .925) for x, y in PARCELLE]
    o.append(f'<path d="{chemin(PARCELLE, True)}" fill="{c["pre"]}" opacity=".82"/>'
             f'<path d="{chemin(piste, True)}M501 172H712" fill="none" stroke="{c["piste"]}" stroke-width="5" stroke-linejoin="round"/>'
             f'<path d="M597 266V277" stroke="{c["piste"]}" stroke-width="5"/>'
             f'<path d="{chemin(PARCELLE, True)}" fill="none" stroke="{c["encre"]}" stroke-width="1.3" stroke-dasharray="7 3 1.5 3"/>')
    ombres, faces, bas, joints, cadres = [], [], [], [], []
    for x, y, n in tables():
        l = n * MODULE
        # Soleil au sud-ouest : l'ombre part vers le nord, derrière le bord haut
        ombres.append(f"M{x:.1f} {y+2:.1f}l2.2 -5.4h{l}l-1 {HAUT-1}Z")
        faces.append(f"M{x:.1f} {y:.1f}h{l}v{HAUT}h-{l}Z")
        bas.append(f"M{x:.1f} {y+HAUT/2:.1f}h{l}v{HAUT/2}h-{l}Z")
        joints += [f"M{x+k*MODULE:.1f} {y:.1f}v{HAUT}" for k in range(1, n)]
        cadres.append(f"M{x:.1f} {y+HAUT/2:.1f}h{l}M{x:.1f} {y:.1f}h{l}")
    o.append(f'<path d="{"".join(ombres)}" fill="{c["ombre"]}" opacity=".38"/><path d="{"".join(faces)}" fill="{c["module"]}"/>'
             f'<path d="{"".join(bas)}" fill="{c["module2"]}"/><path d="{"".join(joints)}" stroke="{c["cadre"]}" stroke-width=".35" opacity=".75"/>'
             f'<path d="{"".join(cadres)}" stroke="{c["cadre"]}" stroke-width=".7"/>')
    for x, y in POSTES:
        o.append(f'<path d="M{x-5} {y-1}l2.5 -5.5h10v6.500l-2.500 3Z" fill="{c["ombre"]}" opacity=".38"/><path d="M{x-5} {y-3.5}h10v7h-10Z" fill="{c["toitposte"]}" stroke="{c["encre"]}" stroke-width=".6"/>')
    o.append(f'<path d="M{A[0]} {A[1]}L{B[0]} {B[1]}" stroke="{c["fond"]}" stroke-width="4" opacity=".55"/><path d="M{A[0]} {A[1]}L{B[0]} {B[1]}" stroke="{c["encre"]}" stroke-width="1.6" stroke-dasharray="14 4 2 4"/>')
    for (x, y), nom in ((A, "A"), (B, "A'")):
        o.append(f'<circle cx="{x}" cy="{y}" r="14" fill="{c["fond"]}" stroke="{c["encre"]}" stroke-width="1.6"/>')
        o.append(T(x, y + 5, nom, 15, c["encre"], 700, ancre="milieu"))
    o.append(f'<path d="M826 264l-9 28l9 -7Z" fill="{c["encre"]}"/><path d="M826 264l9 28l-9 -7Z" fill="{c["fond"]}" stroke="{c["encre"]}" stroke-linejoin="round"/>' + T(826, 312, "N", 15, c["encre"], 700, ancre="milieu"))
    o.append(T(40, 128, "Baptiste", 68, c["encre"], 700))
    o.append(T(44, 192, "Teulier", 68, c["encre"], 700))
    o.append(T(42, 238, "I build software to survey, design", 19, c["doux"], 400))
    o.append(T(42, 263, "and cost solar farms.", 19, c["doux"], 400))
    return svg(H_PLAN, "Baptiste Teulier: I build software to survey, design and cost solar farms", c, o)


# --- Coupe A-A' --------------------------------------------------------------
def feuillu(x, y, h, c):
    r = h * .25
    return (f'<path d="M{x} {y+2:.1f}V{y-h*.6:.1f}M{x} {y-h*.3:.1f}l{h*.13:.1f} -{h*.16:.1f}" stroke="{c["tronc"]}" stroke-width="{h*.06:.1f}" fill="none"/>'
            + "".join(f'<circle cx="{x+dx*r:.1f}" cy="{y-h*.66+dy*r:.1f}" r="{r*k:.1f}" fill="{c["arbre"]}"/>' for dx, dy, k in ((-.65, .25, .8), (.65, .2, .85), (0, -.45, .95)))
            + "".join(f'<circle cx="{x+dx*r:.1f}" cy="{y-h*.66+dy*r:.1f}" r="{r*k:.1f}" fill="{c["arbre2"]}"/>' for dx, dy, k in ((-.6, .05, .45), (.15, -.7, .5))))


def ombre_fixe(c, a, cime, s, sol):
    o = []
    pente = (cime[1] - s[1]) / (cime[0] - s[0])
    xo = cime[0]
    while cime[1] + pente * (xo - cime[0]) < sol(xo) and xo < 690:
        xo += .5
    bande = [(x, sol(x)) for x in np.linspace(a, xo, 24)]
    o.append(f'<path d="{chemin(bande)}L{cime[0]} {cime[1]:.1f}Z" fill="{c["ombre"]}" opacity=".22"/>')
    o.append(f'<path d="{chemin(bande)}" stroke="{c["ombre"]}" stroke-width="5" opacity=".6" fill="none"/>')
    o.append(f'<path d="M{s[0]} {s[1]}L{xo:.1f} {sol(xo):.1f}" stroke="{c["soleil"]}" stroke-width="2" stroke-dasharray="7 4"/>')
    o.append(f'<circle cx="{s[0]}" cy="{s[1]}" r="42" fill="url(#halo)"/><circle cx="{s[0]}" cy="{s[1]}" r="15" fill="{c["soleil"]}"/>')
    o.append("<g>" + "".join(f'<path d="M{s[0]+20*math.cos(k*math.pi/6):.1f} {s[1]+20*math.sin(k*math.pi/6):.1f}L{s[0]+26*math.cos(k*math.pi/6):.1f} {s[1]+26*math.sin(k*math.pi/6):.1f}" stroke="{c["soleil"]}" stroke-width="2.4" stroke-linecap="round"/>' for k in range(12)) + "</g>")
    return "".join(o)


JOUR = (1, 13)   # lever et coucher du soleil dans la boucle


def journee(c, a, cime, sol):
    """Le soleil passe d'un côté à l'autre de l'arbre ; l'ombre au sol suit la même géométrie que la version fixe."""
    pas = np.linspace(0, 1, 25)
    soleils = [(526 + 150 * u, 108 + 44 * (2 * u - 1) ** 2) for u in pas]
    volumes, traces, rayons = [], [], []
    for sx, sy in soleils:
        dx = cime[0] - sx
        dx = dx if abs(dx) > 1 else 1
        sens, pente, xo = (1 if dx > 0 else -1), (cime[1] - sy) / dx, cime[0]
        while cime[1] + pente * (xo - cime[0]) < sol(xo) and 535 < xo < 690:
            xo += .5 * sens
        bande = [(x, sol(x)) for x in np.linspace(a, xo, 16)]
        volumes.append(f"{chemin(bande)}L{cime[0]} {cime[1]:.1f}Z")
        traces.append(chemin(bande))
        rayons.append(f"M{sx:.1f} {sy:.1f}L{xo:.1f} {sol(xo):.1f}")
    lever, coucher = JOUR
    temps = [0, *(lever + (coucher - lever) * pas), CYCLE]
    boucle = lambda v: [v[0], *v, v[-1]]
    fondu = anim("opacity", (0, 0, 1, 1, 0, 0), (0, lever, lever + .8, coucher - .8, coucher, CYCLE))
    astre = (f'<circle r="42" fill="url(#halo)"/><circle r="15" fill="{c["soleil"]}"/>'
             + "".join(f'<path d="M{20*math.cos(k*math.pi/6):.1f} {20*math.sin(k*math.pi/6):.1f}L{26*math.cos(k*math.pi/6):.1f} {26*math.sin(k*math.pi/6):.1f}" stroke="{c["soleil"]}" stroke-width="2.4" stroke-linecap="round"/>' for k in range(12)))
    course = (f'<animateTransform attributeName="transform" type="translate" dur="{CYCLE}s" repeatCount="indefinite" '
              f'values="{";".join(f"{x:.1f} {y:.1f}" for x, y in boucle(soleils))}" keyTimes="{";".join(f"{t/CYCLE:.4f}" for t in temps)}"/>')
    return (f'<g>{fondu}<path fill="{c["ombre"]}" opacity=".22" d="{volumes[6]}">{anim("d", boucle(volumes), temps)}</path>'
            f'<path stroke="{c["ombre"]}" stroke-width="5" opacity=".6" fill="none" d="{traces[6]}">{anim("d", boucle(traces), temps)}</path>'
            f'<path stroke="{c["soleil"]}" stroke-width="2" stroke-dasharray="7 4" d="{rayons[6]}">{anim("d", boucle(rayons), temps)}</path>'
            f'<g transform="translate({soleils[6][0]:.1f} {soleils[6][1]:.1f})">{course}{astre}</g></g>')


CYCLE = 16   # durée de la boucle animée, en secondes


def anim(attr, valeurs, temps, mode="linear"):
    """Animation SMIL en boucle ; temps en secondes, de 0 à CYCLE."""
    return (f'<animate attributeName="{attr}" dur="{CYCLE}s" repeatCount="indefinite" calcMode="{mode}" '
            f'values="{";".join(map(str, valeurs))}" keyTimes="{";".join(f"{t/CYCLE:.4f}" for t in temps)}"/>')


def apparait(t):
    """Visible de l'instant t jusqu'à la fin de la boucle, puis fondu."""
    return anim("opacity", (0, 0, 1, 1, 0), (0, t, t + .25, CYCLE - .8, CYCLE))


def apparait_entre(t0, t1):
    return anim("opacity", (0, 0, 1, 1, 0, 0), (0, t0, t0 + .25, t1, t1 + .25, CYCLE))


def coupe(c, anime=False):
    """anime=True : l'avion passe, le soleil fait sa journée, les batteries se chargent puis se vident."""
    H = 400
    t = np.linspace(0, 1, 173)
    z = altitude(A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1]))
    X, Y = t * W, 336 - (z - z.min()) / (z.max() - z.min()) * 92
    # Plateforme des batteries, taillée dans la pente
    p0, p1 = 696, 802
    yp = float(np.interp((p0 + p1) / 2, X, Y))
    Y = np.where((X >= p0) & (X <= p1), yp, Y)
    sol = lambda x: float(np.interp(x, X, Y))
    ligne = list(zip(X, Y))
    enc, fond = c["encre"], c["fond"]
    o = [f'<defs><linearGradient id="ciel" x1="0" x2="0" y1="0" y2="1"><stop offset=".25" stop-color="{fond}"/><stop offset=".85" stop-color="{c["ciel"]}"/></linearGradient>'
         f'<radialGradient id="halo"><stop offset=".3" stop-color="{c["soleil"]}" stop-opacity=".45"/><stop offset="1" stop-color="{c["soleil"]}" stop-opacity="0"/></radialGradient>'
         f'<clipPath id="terre"><path d="{chemin(ligne)}V{H}H0Z"/></clipPath></defs><rect width="{W}" height="{H}" fill="url(#ciel)"/>']
    for base, amp, ph, op in ((236, 20, .4, .45), (262, 17, 2.3, .8)):
        crete = [(x, base - amp * math.sin(x / 118 + ph) - amp * .45 * math.sin(x / 47 + ph * 2) - x * .035) for x in range(0, W + 1, 10)]
        o.append(f'<path d="{chemin(crete)}V{H}H0Z" fill="{c["lointain"]}" opacity="{op}"/>')
    o.append(f'<path d="{chemin(ligne)}V{H}H0Z" fill="{c["sol"]}"/><g clip-path="url(#terre)" fill="none">')
    for k, (dy, coul) in enumerate(((26, c["strate1"]), (54, c["strate2"]), (88, c["strate3"]))):
        bas = [(x, y * .8 + 66 + dy - 4 * math.sin(x / 60 + k)) for x, y in ligne]
        o.append(f'<path d="{chemin(bas)}V{H}H0Z" fill="{coul}"/>')
    o.append(f'<path d="{chemin(ligne)}" stroke="{c["herbe"]}" stroke-width="13"/></g>')

    etapes = [("Prospect", "parcels, grid access"), ("Survey", "LiDAR, GIS layers"), ("Design", "layout, access roads"),
              ("Simulate", "shading, glare"), ("Cost", "energy, storage")]
    for i, (nom, detail) in enumerate(etapes):
        x = 30 + 166 * i
        o.append(f'<circle cx="{x+11}" cy="38" r="11" fill="{enc}"/>' + T(x + 11, 43, str(i + 1), 14, fond, 700, ancre="milieu"))
        o.append(T(x + 29, 45, nom, 21, enc, 700) + T(x, 71, detail, 15, c["doux"], 400))

    # 1. parcelle bornée et repère de carte
    g, d = 34, 138
    o.append(f'<path d="M{g} {sol(g)-20:.1f}L{d} {sol(d)-20:.1f}" stroke="{enc}" stroke-width="1.5" stroke-dasharray="6 4"/>')
    for x in (g, d):
        o.append(f'<path d="M{x} {sol(x)+3:.1f}v-31" stroke="{enc}" stroke-width="3.5"/><path d="M{x} {sol(x)-28:.1f}v-7" stroke="{c["toit"]}" stroke-width="3.5"/>')
    x, y = 86, sol(86) - 27
    o.append(f'<path d="M{x} {y+26:.1f}C{x-5} {y+4:.1f} {x-25} {y-8:.1f} {x-25} {y-28:.1f}A25 25 0 0 1 {x+25} {y-28:.1f}C{x+25} {y-8:.1f} {x+5} {y+4:.1f} {x} {y+26:.1f}Z" fill="{c["toit"]}"/>'
             f'<circle cx="{x}" cy="{y-28:.1f}" r="15" fill="{fond}"/><path d="M{x+3} {y-39:.1f}l-10 13h6l-3 10l10 -13h-6Z" fill="{c["soleil"]}"/>')
    # 2. avion et nuage de points LiDAR
    sx, sy = 254, 124
    larg = [(sx + k, sol(sx + k)) for k in range(-62, 63, 4)]
    # Animation : l'avion ralentit au-dessus de la zone relevée, chaque colonne de points apparaît à son passage
    vol = ((W + 60, 0), (sx + 85, 3), (sx - 85, 7), (-60, 9.5), (-60, CYCLE))
    passage = lambda x: float(np.interp(-x, [-v[0] for v in vol[:4]], [v[1] for v in vol[:4]]))
    if anime:
        faisceau = [(sx + k, sol(sx) + 3) for k in (-24, 24)]
        rayons = "".join(f"M{sx} {sy+6}L{sx+k} {sol(sx)+3:.1f}" for k in range(-24, 25, 12))
        t0, t1 = passage(sx + 62), passage(sx - 62)
        translation = (f'<animateTransform attributeName="transform" type="translate" dur="{CYCLE}s" repeatCount="indefinite" '
                       f'calcMode="spline" keySplines=".2 .3 .6 1;0 0 1 1;.4 0 .8 .7;0 0 1 1" '
                       f'values="{";".join(f"{x-sx} 0" for x, _ in vol)}" keyTimes="{";".join(f"{t/CYCLE:.4f}" for _, t in vol)}"/>')
        o.append(f'<g>{translation}<g>{anim("opacity", (0, 0, 1, 1, 0, 0), (0, t0 - .4, t0, t1, t1 + .4, CYCLE))}'
                 f'<path d="{chemin([(sx, sy + 6)] + faisceau, True)}" fill="{c["eau"]}" opacity=".2"/>'
                 f'<path d="{rayons}" stroke="{c["eau"]}"/></g></g>')
    else:
        o.append(f'<path d="{chemin([(sx, sy + 6)] + larg, True)}" fill="{c["eau"]}" opacity=".16"/>')
    points = {}
    def point(x, y, r):
        points.setdefault(round((x - sx) / 6), []).append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c["eau"]}"/>')
    for k, (x, y) in enumerate(larg):
        if k % 5 == 0 and not anime:
            o.append(f'<path d="M{sx} {sy+6}L{x} {y:.1f}" stroke="{c["eau"]}" stroke-width="1"/>')
    alea = np.random.default_rng(7)
    for x, y in larg:
        if anime:
            point(x, y, 2.3)
        else:
            o.append(f'<circle cx="{x}" cy="{y:.1f}" r="2.3" fill="{c["eau"]}"/>')
    for bx, bh in ((sx - 34, 30), (sx + 32, 38)):
        for _ in range(34):
            a, q = alea.uniform(0, 6.28), math.sqrt(alea.random())
            if anime:
                point(bx + q * bh * .36 * math.cos(a), sol(bx) - bh * .72 + q * bh * .42 * math.sin(a), 1.7)
            else:
                o.append(f'<circle cx="{bx+q*bh*.36*math.cos(a):.1f}" cy="{sol(bx)-bh*.72+q*bh*.42*math.sin(a):.1f}" r="1.7" fill="{c["eau"]}"/>')
        for k in range(4, int(bh * .35), 4):
            if anime:
                point(bx, sol(bx) - k, 1.7)
            else:
                o.append(f'<circle cx="{bx}" cy="{sol(bx)-k:.1f}" r="1.7" fill="{c["eau"]}"/>')
    if anime:
        o += [f'<g>{apparait(passage(sx + 6 * k))}{"".join(p)}</g>' for k, p in sorted(points.items())]
        o.append(f"<g>{translation}")
    o.append(f'<path d="M{sx-38} {sy}C{sx-34} {sy-7} {sx-25} {sy-9} {sx-15} {sy-9}H{sx+26}L{sx+37} {sy-25}H{sx+45}L{sx+41} {sy-4}C{sx+25} {sy+3} {sx-25} {sy+8} {sx-38} {sy}Z" fill="{enc}"/>'
             f'<path d="M{sx-9} {sy-2}h20l13 9h-10Z" fill="{c["doux"]}"/><path d="M{sx-28} {sy-5}l6 -2.5h5v3Z" fill="{fond}"/>'
             + "".join(f'<circle cx="{sx-8+7*k}" cy="{sy-5.5}" r="1.4" fill="{fond}"/>' for k in range(5)) + ("</g>" if anime else ""))
    # 3. tables sur pieux, cotes d'espacement
    rangs = [374, 415, 456, 497]
    for x in rangs:
        y = sol(x)
        o.append(f'<path d="M{x-9} {sol(x-9)+4:.1f}V{y-15:.1f}M{x+10} {sol(x+10)+4:.1f}V{y-25:.1f}" stroke="{c["metal"]}" stroke-width="2.4"/>'
                 f'<path d="M{x-17} {y-10:.1f}L{x+17} {y-30:.1f}" stroke="{c["panneau"]}" stroke-width="6"/><path d="M{x-17.8} {y-12.8:.1f}L{x+15.5} {y-32.4:.1f}" stroke="{c["cellule"]}" stroke-width="1.5"/>')
    y = min(sol(x) for x in rangs[1:3]) - 54
    o.append(f'<path d="M{rangs[1]} {y+20:.1f}V{y-5:.1f}M{rangs[2]} {y+14:.1f}V{y-5:.1f}M{rangs[1]} {y:.1f}H{rangs[2]}m-6 -3.5l6 3.5l-6 3.5M{rangs[1]+6} {y-3.5:.1f}l-6 3.5l6 3.5" stroke="{enc}" stroke-width="1.3" fill="none"/>')
    # 4. soleil au sud (côté A, face aux tables), ombre portée vers le nord
    a, h = 606, 78
    cime, s = (a + 8, sol(a) - h * .84), (566, 122)
    if anime:
        o.append(journee(c, a, cime, sol))
    else:
        o.append(ombre_fixe(c, a, cime, s, sol))
    o.append(feuillu(a - 32, sol(a - 32), 52, c) + feuillu(a, sol(a), h, c))
    # 5. batteries, pylône, production et stockage
    for k in range(2):
        x = p0 + 6 + k * 50
        o.append(f'<path d="M{x} {yp-32:.1f}h45v31h-45Z" fill="{c["panneau"]}"/><path d="M{x} {yp-32:.1f}h45v5h-45Z" fill="{c["cellule"]}"/><path d="M{x+4} {yp-1:.1f}h7M{x+34} {yp-1:.1f}h7" stroke="{enc}" stroke-width="3"/>')
        for q in range(4):
            if anime:   # charge pendant le surplus de midi, décharge le soir
                n, t = k * 4 + q, lambda u: JOUR[0] + (JOUR[1] - JOUR[0]) * u
                plein = apparait_entre(t(.36) + n * .33, 15.2 - n * .33)
                o.append(f'<path d="M{x+6+q*9} {yp-22:.1f}h6v15h-6Z" fill="{fond}" opacity=".35"/>'
                         f'<path d="M{x+6+q*9} {yp-22:.1f}h6v15h-6Z" fill="{c["soleil"]}">{plein}</path>')
                continue
            o.append(f'<path d="M{x+6+q*9} {yp-22:.1f}h6v15h-6Z" fill="{c["soleil"] if q < 3 - k else fond}" opacity="{1 if q < 3 - k else .35}"/>')
    x, y = 830, sol(830)
    if anime:   # le courant part vers le réseau pendant la décharge
        cable = f"M{p1-7} {yp-26:.1f}C{p1+4} {yp-28:.1f} {x-22} {y-70:.1f} {x-15} {y-84:.1f}Q{x+12} {y-72:.1f} {W} {y-82:.1f}"
        o.append(f'<g>{apparait_entre(12.6, 15.2)}' + "".join(
            f'<circle r="3.2" fill="{c["soleil"]}"><animateMotion path="{cable}" dur="1.2s" begin="{-.4*k:.1f}s" repeatCount="indefinite"/></circle>' for k in range(3)) + "</g>")
    o.append(f'<path d="M{p1-7} {yp-26:.1f}C{p1+4} {yp-28:.1f} {x-22} {y-70:.1f} {x-15} {y-84:.1f}M{x-15} {y-84:.1f}Q{x+12} {y-72:.1f} {W} {y-82:.1f}M{x+15} {y-84:.1f}Q{x+24} {y-79:.1f} {W} {y-86:.1f}" stroke="{enc}" stroke-width="1" fill="none"/>')
    o.append(f'<path d="M{x-11} {y+3:.1f}L{x-3} {y-104:.1f}H{x+3}L{x+11} {y+3:.1f}M{x-15} {y-88:.1f}H{x+15}M{x-10} {y-12:.1f}L{x+7} {y-42:.1f}L{x-5.5} {y-68:.1f}L{x+4} {y-88:.1f}M{x+10} {y-12:.1f}L{x-7} {y-42:.1f}L{x+5.5} {y-68:.1f}L{x-4} {y-88:.1f}" stroke="{enc}" stroke-width="1.6" fill="none" stroke-linejoin="round"/>')
    gx, base, l = 706, yp - 52, 88
    prod = lambda u: 48 * math.exp(-((u - .46) / .17) ** 2)
    pts = [(u, prod(u)) for u in np.linspace(0, 1, 61)]
    if anime:   # la courbe se trace au rythme du soleil
        o.append(f'<clipPath id="jour"><rect x="{gx}" y="{base-60:.1f}" height="62" width="{l}">'
                 f'{anim("width", (0, 0, l, l, 0), (0, JOUR[0], JOUR[1], CYCLE - .5, CYCLE))}</rect></clipPath><g clip-path="url(#jour)">')
    o.append(f'<path d="M{gx} {base:.1f}L{chemin([(gx+l*u, base-v) for u, v in pts])[1:]}L{gx+l} {base:.1f}Z" fill="{c["soleil"]}"/>')
    haut = [(gx + l * u, base - v) for u, v in pts if v > 26]
    o.append(f'<path d="{chemin(haut, True)}" fill="{c["panneau"]}"/>' + ("</g>" if anime else ""))
    o.append(f'<path d="M{gx} {base-56:.1f}V{base:.1f}H{gx+l+4}" stroke="{enc}" stroke-width="1.5" fill="none"/>')
    for x, nom, an in ((14, "A", "debut"), (W - 14, "A'", "fin")):
        o.append(T(x, H - 14, nom, 17, c["encre"], 700, ancre=an))
    o.append(T(W / 2, H - 14, "Section A-A' of the plan above", 14.5, enc, 400, ancre="milieu"))
    return svg(H, "Cross-section of the site: prospect, survey, design, simulate, cost", c, o)


# --- Activité : une année autour du soleil -----------------------------------
def activite():
    """Dernière année téléchargée par update_activity.py, avec ses totaux."""
    fichier = max(ICI.glob("activity-*.json"))
    jours = {dt.date.fromisoformat(k): v for k, v in json.loads(fichier.read_text()).items()}
    serie = record = 0
    for j in sorted(jours):
        serie = serie + 1 if jours[j] else 0
        record = max(record, serie)
    return jours, f"{sum(jours.values()):,}", sum(v > 0 for v in jours.values()), record


def lisezmoi():
    """Met à jour le titre et le texte alternatif de l'année dans README.md."""
    f = ICI.parent / "README.md"
    jours, total, actifs, record = activite()
    d = max(jours)
    alt = (f"{d.year}, as of {d:%B} {d.day}: {total} contributions on GitHub, {actifs} days with at least one contribution, "
           f"longest streak of {record} days. One ray per day around a sun.")
    texte, n = re.subn(r'## \d{4}(\n\n<picture>\n.*year-dark\.svg.*\n  <img alt=")[^"]*', lambda m: f"## {d.year}{m[1]}{alt}", f.read_text(encoding="utf-8"))
    if n != 1:
        raise SystemExit("Year section not found in README.md")
    f.write_text(texte, encoding="utf-8", newline="\n")


def annee(c):
    H, cx, cy, r0, r1 = 440, 236, 220, 56, 178
    jours, total, actifs, record = activite()
    an = max(jours).year
    duree = dt.date(an, 12, 31).timetuple().tm_yday
    haut = max(1, *jours.values())
    ray = lambda v: r0 + (r1 - r0) * math.sqrt(v / haut)
    pol = lambda r, a: (cx + r * math.sin(a), cy - r * math.cos(a))
    angle = lambda j: 2 * math.pi * (j.timetuple().tm_yday - 1) / duree
    reperes = [v for v in (10, 50, 100, 200) if v < haut * .9]
    o = [f'<circle cx="{cx}" cy="{cy}" r="{ray(v):.1f}" fill="none" stroke="{c["grille"]}"/>' for v in reperes]
    for m, nom in enumerate(("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")):
        a = angle(dt.date(an, m + 1, 1))
        p, q = pol(r0, a), pol(r1 + 6, a)
        o.append(f'<path d="{chemin([p, q])}" stroke="{c["grille"]}"/>')
        x, y = pol(r1 + 21, angle(dt.date(an, m + 1, 15)))
        o.append(T(x, y + 5, nom, 14.5, c["doux"], 400, ancre="milieu"))
    # Du jaune au rouge vers l'extrémité : les journées chargées ressortent
    o.append(f'<defs><radialGradient id="feu" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{r1}"><stop offset="{r0/r1:.2f}" stop-color="{c["soleil"]}"/>'
             f'<stop offset=".6" stop-color="{c["soleil"]}"/><stop offset="1" stop-color="{c["chaud"]}"/></radialGradient>'
             f'<radialGradient id="halo"><stop offset=".35" stop-color="{c["soleil"]}" stop-opacity=".3"/><stop offset="1" stop-color="{c["soleil"]}" stop-opacity="0"/></radialGradient></defs>'
             f'<circle cx="{cx}" cy="{cy}" r="{r1-20}" fill="url(#halo)"/>')
    d = "".join(chemin([pol(r0 + 1, angle(j)), pol(ray(v), angle(j))]) for j, v in jours.items() if v)
    o.append(f'<path d="{d}" stroke="url(#feu)" stroke-width="2.5" stroke-linecap="round"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r0-5}" fill="{c["soleil"]}"/>')
    o.append(T(cx, cy + 9, str(an), 27, "#17262B", 700, ancre="milieu"))
    for v in reperes:
        o.append(T(cx + 4, cy - ray(v) + 5, str(v), 13, c["encre"], 600, halo=c["fond"]))
    for y, n, l1 in ((112, total, "contributions on GitHub"), (212, str(actifs), "days with at least one contribution"),
                     (312, str(record), "days in a row, longest streak")):
        o.append(T(500, y, n, 54, c["encre"], 700) + T(502, y + 27, l1, 18, c["doux"], 400))
    dernier = max(jours)
    o.append(T(502, 398, "One ray per day, square-root scale.", 14.5, c["doux"]))
    o.append(T(502, 418, f"Data as of {dernier:%B} {dernier.day}, {dernier.year}.", 14.5, c["doux"]))
    return svg(H, f"{an}: {total} contributions, {actifs} active days, longest streak {record} days", c, o)


if __name__ == "__main__":
    dessins = {"plan": plan, "section": coupe, "section-animated": lambda c: coupe(c, anime=True), "year": annee}
    choix = sys.argv[1:] or list(dessins)
    SORTIE.mkdir(exist_ok=True)
    for theme, c in THEMES.items():
        for nom in choix:
            f = SORTIE / f"{nom}-{theme}.svg"
            f.write_text(dessins[nom](c), encoding="utf-8")
            print(f.name, f.stat().st_size // 1024, "Ko")
    if "year" in choix:
        lisezmoi()
