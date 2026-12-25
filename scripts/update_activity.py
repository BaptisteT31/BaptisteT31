"""Downloads the contribution calendar into scripts/activity-<year>.json.

    GITHUB_TOKEN=... python scripts/update_activity.py

Run every evening by .github/workflows/update-year.yml. The calendar holds what
visitors see on the profile, so private contributions are counted only while
"Include private contributions on my profile" is enabled.
"""
import datetime as dt
import json
import os
import urllib.request
from pathlib import Path

ICI = Path(__file__).parent
COMPTE = "BaptisteT31"
REQUETE = """query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) { contributionsCollection(from: $from, to: $to) {
    contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }"""


def periode(aujourdhui):
    """Année à dessiner et dernier jour connu. En janvier, on garde l'année écoulée :
    un soleil presque vide n'aurait pas d'intérêt."""
    if aujourdhui.month == 1:
        return aujourdhui.year - 1, dt.date(aujourdhui.year - 1, 12, 31)
    return aujourdhui.year, aujourdhui


def telecharger(annee, fin):
    corps = {"query": REQUETE, "variables": {"login": COMPTE, "from": f"{annee}-01-01T00:00:00Z", "to": f"{fin}T23:59:59Z"}}
    requete = urllib.request.Request("https://api.github.com/graphql", json.dumps(corps).encode(),
                                     {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"})
    with urllib.request.urlopen(requete, timeout=60) as r:
        reponse = json.load(r)
    if reponse.get("errors"):
        raise SystemExit(f"GitHub API error: {reponse['errors']}")
    semaines = reponse["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    jours = {j["date"]: j["contributionCount"] for s in semaines for j in s["contributionDays"]}
    return {j: n for j, n in sorted(jours.items()) if f"{annee}-01-01" <= j <= str(fin)}


def verifier(ancien, nouveau):
    """Un total en forte baisse signale des contributions privées masquées : mieux vaut
    échouer que publier un chiffre faux."""
    avant, apres = sum(ancien.values()), sum(nouveau.values())
    if apres < avant * .9:
        raise SystemExit(f"Total dropped from {avant} to {apres}: are private contributions still shown on the profile? Nothing was updated.")


if __name__ == "__main__":
    annee, fin = periode(dt.datetime.now(dt.timezone.utc).date())
    fichier = ICI / f"activity-{annee}.json"
    jours = telecharger(annee, fin)
    if fichier.exists():
        verifier(json.loads(fichier.read_text()), jours)
    fichier.write_text(json.dumps(jours, separators=(",", ":")), encoding="utf-8")
    print(f"::notice::{annee}: {sum(jours.values())} contributions up to {fin}")
