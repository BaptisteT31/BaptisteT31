"""Shared solar parcel, played through GitHub issues.

    python preview/game.py          # applies the move of the issue described by the environment
    python preview/build.py game    # draws the board

A move is an issue titled "solar: B4". It puts one panel on a free cell. A tree
halves the output of the cell just north of it. When the parcel is full, a new
one starts and the finished one counts in the total.
"""
import json
import os
import random
import re
import sys
from pathlib import Path
from urllib.parse import urlencode

ICI = Path(__file__).parent
ETAT, PAGE = ICI / "game.json", ICI / "README.md"
DEPOT = "BaptisteT31/BaptisteT31"
COLONNES, LIGNES, ARBRES = "ABCDEFGHIJ", 5, 7


def nouvelle(numero):
    """Parcelle suivante ; les arbres sont tirés du numéro, donc reproductibles."""
    cases = [f"{x}{y}" for y in range(1, LIGNES + 1) for x in COLONNES]
    return {"parcel": numero, "trees": sorted(random.Random(numero).sample(cases, ARBRES)), "panels": {}}


def ombragee(etat, case):
    return f"{case[0]}{int(case[1:]) + 1}" in etat["trees"]   # l'arbre est au sud, une ligne plus bas


def rendement(etat):
    """Production posée, en panneaux équivalents plein soleil."""
    return sum(.5 if ombragee(etat, k) else 1 for k in etat["panels"])


def jouer(etat, titre, joueur):
    """Applique un coup et renvoie la réponse à afficher. Le titre vient d'un inconnu : format strict."""
    coup = re.fullmatch(r"solar: ([A-J])([1-5])", titre.strip(), re.I)
    if not coup:
        return False, "This is not a move. Pick a free cell from the board on the profile."
    case = coup[1].upper() + coup[2]
    if case in etat["trees"]:
        return False, f"There is a tree on {case}. Pick a free cell."
    if case in etat["panels"]:
        return False, f"{case} already has a panel. The board moved on, pick another cell."
    etat["panels"][case] = joueur
    etat["players"][joueur] = etat["players"].get(joueur, 0) + 1
    etat["last"] = [[case, joueur], *etat["last"]][:5]
    message = f"Panel installed on {case}" + (", in the shade of a tree: half output." if ombragee(etat, case) else ", in full sun.")
    if len(etat["panels"]) == len(COLONNES) * LIGNES - ARBRES:
        etat["finished"] += 1
        etat.update(nouvelle(etat["parcel"] + 1))
        message += f" That was the last free cell: parcel {etat['parcel']} is open."
    return True, message


def grille(etat):
    """Tableau cliquable : un lien par case libre, qui ouvre une issue déjà remplie."""
    lignes = ["| |" + "".join(f" {x} |" for x in COLONNES), "|---" * (len(COLONNES) + 1) + "|"]
    for y in range(1, LIGNES + 1):
        cellules = []
        for x in COLONNES:
            k = f"{x}{y}"
            lien = f"https://github.com/{DEPOT}/issues/new?" + urlencode({"title": f"solar: {k}", "body": "Press Create to install your panel. The board updates in about a minute."})
            cellules.append("🌳" if k in etat["trees"] else "🟦" if k in etat["panels"] else f"[🟩]({lien})")
        lignes.append(f"| **{y}** | " + " | ".join(cellules) + " |")
    return "\n".join(lignes)


def lisezmoi(etat):
    texte = PAGE.read_text(encoding="utf-8")
    bloc = "<!-- game -->\n" + grille(etat) + "\n<!-- /game -->"
    texte, n = re.subn(r"<!-- game -->.*?<!-- /game -->", lambda _: bloc, texte, flags=re.S)
    if n != 1:
        raise SystemExit("Game block not found in README.md")
    PAGE.write_text(texte, encoding="utf-8", newline="\n")


def lire():
    return json.loads(ETAT.read_text(encoding="utf-8"))


def plateau(c):
    """Parcelle vue de dessus, avec les tables, les arbres et les ombres du plan."""
    from generate import MODULE, T, W, arbre, svg
    etat = lire()
    H, gx, gy, l, h = 330, 58, 46, 50, 50
    fin_x, fin_y = gx + l * len(COLONNES), gy + h * LIGNES
    o = [f'<path d="M{gx-8} {gy-8}H{fin_x+8}V{fin_y+8}H{gx-8}Z" fill="{c["pre"]}" stroke="{c["encre"]}" stroke-width="1.3" stroke-dasharray="7 3 1.5 3"/>']
    for i, x in enumerate(COLONNES):
        o.append(T(gx + l * (i + .5), gy - 17, x, 15, c["doux"], 600, ancre="milieu"))
    for j in range(LIGNES):
        o.append(T(gx - 25, gy + h * (j + .5) + 5, str(j + 1), 15, c["doux"], 600, ancre="milieu"))
    dernier = etat["last"][0][0] if etat["last"] else None
    for j in range(LIGNES):
        for i, col in enumerate(COLONNES):
            k, x, y = f"{col}{j+1}", gx + l * i, gy + h * j
            if k in etat["panels"]:
                x0, y0, larg = x + 4.500, y + 10, 41
                o.append(f'<path d="M{x0} {y0+4}l4 -10h{larg}l-3 34Z" fill="{c["ombre"]}" opacity=".3"/>'
                         f'<path d="M{x0} {y0}h{larg}v32h-{larg}Z" fill="{c["module"]}"/><path d="M{x0} {y0+16}h{larg}v16h-{larg}Z" fill="{c["module2"]}"/>'
                         f'<path d="{"".join(f"M{x0+larg*q/5:.1f} {y0}v32" for q in range(1, 5))}M{x0} {y0+16}h{larg}" stroke="{c["cadre"]}" stroke-width=".7"/>'
                         f'<path d="M{x0} {y0}h{larg}v32h-{larg}Z" fill="none" stroke="{c["cadre"]}"/>')
                if k == dernier:
                    o.append(f'<path d="M{x0-2} {y0-2}h{larg+4}v36h-{larg+4}Z" fill="none" stroke="{c["soleil"]}" stroke-width="3"><animate attributeName="opacity" values="1;.25;1" dur="2s" repeatCount="indefinite"/></path>')
            elif k not in etat["trees"]:
                o.append(f'<path d="M{x+6} {y+6}h38v38h-38Z" fill="none" stroke="{c["herbe"]}" stroke-dasharray="4 4"/>')
    for k in etat["trees"]:   # le soleil est au sud : l'ombre couvre la case du nord
        x, y = gx + l * (COLONNES.index(k[0]) + .5), gy + h * (int(k[1:]) - .5)
        if k[1:] != "1":
            o.append(f'<path d="M{x-15} {y}L{x-11} {y-h-14}Q{x} {y-h-24} {x+11} {y-h-14}L{x+15} {y}Z" fill="{c["ombre"]}" opacity=".32"/>')
        o.append(arbre(x, y, 17, c))
    x = fin_x + 38
    places = len(COLONNES) * LIGNES - ARBRES
    o.append(T(x, 80, f"{len(etat['panels'])}/{places}", 46, c["encre"], 700) + T(x + 1, 104, f"panels on parcel {etat['parcel']}", 16.5, c["doux"]))
    o.append(T(x, 152, f"{rendement(etat):g}", 32, c["encre"], 700) + T(x + 1, 174, "output, in full-sun panels", 16.5, c["doux"]))
    o.append(T(x + 1, 216, "Top builders", 16.5, c["encre"], 700))
    meilleurs = sorted(etat["players"].items(), key=lambda p: -p[1])[:4]
    for i, (nom, n) in enumerate(meilleurs):
        o.append(T(x + 1, 239 + 21 * i, nom if len(nom) <= 18 else nom[:17] + "...", 15.5, c["doux"]) + T(W - 34, 239 + 21 * i, str(n), 15.5, c["encre"], 600, ancre="fin"))
    return svg(H, f"Shared solar parcel {etat['parcel']}: {len(etat['panels'])} panels installed out of {places}", c, o)


if __name__ == "__main__":
    etat = lire()
    ok, message = jouer(etat, os.environ["ISSUE_TITLE"], os.environ["ISSUE_AUTHOR"])
    if ok:
        ETAT.write_text(json.dumps(etat, indent=1), encoding="utf-8", newline="\n")
        lisezmoi(etat)
    print(message)
    if sortie := os.environ.get("GITHUB_OUTPUT"):
        with open(sortie, "a", encoding="utf-8") as f:
            f.write(f"message={message}\nplayed={str(ok).lower()}\n")
