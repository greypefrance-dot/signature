#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bandeau.py — interrupteur du bandeau evenement
----------------------------------------------
Les signatures Outlook pointent toutes vers la meme URL :
    .../main/banniere_evenement_1108x277.gif
Allumer / eteindre le bandeau = changer le CONTENU de ce fichier sur GitHub.
Rien a modifier sur les postes (ni dans Outlook, ni dans les signatures).

  eteint : le fichier servi est bandeau/veille_1108x1.gif (GIF transparent
           1108 x 1 px) -> le bandeau disparait, sans trou
  allume : le fichier servi est bandeau/evenement_courant.gif

Usage (depuis la racine du depot) :
    python tools/bandeau.py status
    python tools/bandeau.py off   [--push]
    python tools/bandeau.py on    [--push]
    python tools/bandeau.py nouveau visuel.png [--push]   # remplace le bandeau
                                                           # courant ET l'allume
"nouveau" accepte GIF, PNG, JPG, WEBP ou MP4 de n'importe quelle taille : le
visuel est mis a 1108 px de large (tools/normalise_banniere.py), sans rognage.
--hauteur 277 impose l'ancien format plat.

Extinction automatique : ajouter --eteindre-le 10/01/2027 a "on" ou "nouveau".
La date est notee dans bandeau/extinction.txt ; chaque matin, GitHub
(.github/workflows/bandeau.yml) lance "bandeau.py echeance", qui eteint le
bandeau une fois la date atteinte. Sans l'option, aucune extinction prevue.

--push : git add + commit + push. Uniquement depuis la branche main, la seule
que lisent les signatures.
Sans --push : le fichier est mis a jour en local, a toi de pousser.

Delai de prise en compte : ~5 min (cache raw.githubusercontent.com), plus
longtemps dans les mails deja ouverts (cache du proxy Gmail).
"""

import argparse
import datetime
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile

LARGEUR = 1108
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVI = os.path.join(RACINE, "banniere_evenement_1108x277.gif")   # NE JAMAIS RENOMMER
ACTIF = os.path.join(RACINE, "bandeau", "evenement_courant.gif")
VEILLE = os.path.join(RACINE, "bandeau", "veille_1108x1.gif")
EXTINCTION = os.path.join(RACINE, "bandeau", "extinction.txt")     # JJ/MM/AAAA, ou absent


def empreinte(chemin):
    if not os.path.exists(chemin):
        return None
    with open(chemin, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def etat():
    h = empreinte(SERVI)
    if h is None:
        return "absent"
    if h == empreinte(VEILLE):
        return "eteint"
    if h == empreinte(ACTIF):
        return "allume"
    return "inconnu"      # fichier servi different des deux sources


def lire_date(texte):
    return datetime.datetime.strptime(texte.strip(), "%d/%m/%Y").date()


def date_option(texte):
    try:
        d = lire_date(texte)
    except ValueError:
        raise argparse.ArgumentTypeError(f"date attendue au format JJ/MM/AAAA, recu : {texte}")
    if d <= datetime.date.today():
        raise argparse.ArgumentTypeError(f"{texte} n'est pas dans le futur")
    return d


def date_extinction():
    """Date d'extinction prevue, ou None."""
    if not os.path.exists(EXTINCTION):
        return None
    with open(EXTINCTION, encoding="utf-8-sig") as f:
        texte = f.read().strip()
    if not texte:
        return None
    try:
        return lire_date(texte)
    except ValueError:
        sys.exit(f"bandeau/extinction.txt : date illisible ({texte}). Format : JJ/MM/AAAA")


def programmer(date):
    """Note la date d'extinction ; None = efface celle qui etait prevue."""
    if date is None:
        if os.path.exists(EXTINCTION):
            os.remove(EXTINCTION)
        return
    with open(EXTINCTION, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{date:%d/%m/%Y}\n")
    print(f"Extinction automatique prevue le {date:%d/%m/%Y}")


def dimensions(chemin):
    from PIL import Image
    with Image.open(chemin) as im:
        return im.size


def est_pret(chemin):
    """True si le fichier est deja un GIF a la bonne largeur : publie tel quel."""
    from PIL import Image
    try:
        with Image.open(chemin) as im:
            return im.format == "GIF" and im.size[0] == LARGEUR
    except OSError:          # video
        return False


def git(*args):
    r = subprocess.run(["git", "-C", RACINE, *args], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"git {' '.join(args)} a echoue :\n{r.stderr.strip()}")
    return r.stdout.strip()


def publier(message):
    git("add", "--all", "--", SERVI, os.path.dirname(ACTIF))
    if not git("status", "--porcelain", "--", SERVI, os.path.dirname(ACTIF)):
        print("Rien a publier (deja dans cet etat).")
        return
    git("commit", "-m", message)
    git("push")
    print("Pousse sur GitHub. Attendre ~5 min (cache raw), verifier en navigation privee.")


def main():
    p = argparse.ArgumentParser(description="Interrupteur du bandeau evenement")
    p.add_argument("action", choices=["status", "on", "off", "nouveau", "echeance"])
    p.add_argument("fichier", nargs="?", help="pour 'nouveau' : le visuel (gif, png, jpg, webp, mp4)")
    p.add_argument("--hauteur", type=int,
                   help="pour 'nouveau' : hauteur imposee (defaut : celle du visuel)")
    p.add_argument("--eteindre-le", type=date_option, metavar="JJ/MM/AAAA",
                   help="pour 'on' et 'nouveau' : date d'extinction automatique")
    p.add_argument("--push", action="store_true", help="commit + push apres modification")
    a = p.parse_args()

    if a.eteindre_le and a.action not in ("on", "nouveau"):
        p.error("--eteindre-le ne s'utilise qu'avec 'on' ou 'nouveau'")

    if a.push and git("branch", "--show-current") != "main":
        sys.exit("--push : passer d'abord sur main (git switch main). Les signatures "
                 "ne lisent que cette branche.")

    if a.action == "status":
        e = etat()
        print({"allume": "ALLUME — le bandeau evenement est affiche",
               "eteint": "ETEINT — le bandeau est en veille (GIF transparent 1 px)",
               "absent": "ABSENT — banniere_evenement_1108x277.gif n'existe pas !",
               "inconnu": "INCONNU — le fichier servi ne correspond ni a la veille ni au "
                          "bandeau courant (modifie a la main ?)"}[e])
        if e == "allume":
            d = date_extinction()
            print(f"Extinction automatique : {d:%d/%m/%Y}" if d
                  else "Aucune extinction automatique prevue")
        return

    if a.action == "echeance":
        d = date_extinction()
        if d is None or datetime.date.today() < d:
            print("Rien a faire :", f"extinction prevue le {d:%d/%m/%Y}" if d
                  else "aucune date d'extinction")
            return
        if etat() != "allume":       # deja eteint, ou visuel depose a la main
            print("Date atteinte, mais le bandeau servi n'est pas celui prevu : rien n'est change.")
            return
        a.action = "off"

    if a.action == "nouveau":
        if not a.fichier or not os.path.isfile(a.fichier):
            sys.exit("Indique le visuel du nouveau bandeau : bandeau.py nouveau visuel.png")
        if est_pret(a.fichier) and a.hauteur is None:
            shutil.copyfile(a.fichier, ACTIF)
        else:
            from normalise_banniere import normaliser
            with tempfile.TemporaryDirectory() as tmp:
                sortie = os.path.join(tmp, "bandeau.gif")
                normaliser(a.fichier, sortie, hauteur=a.hauteur)
                shutil.copyfile(sortie, ACTIF)
        w, h = dimensions(ACTIF)
        shutil.copyfile(ACTIF, SERVI)
        programmer(a.eteindre_le)
        print(f"Nouveau bandeau {w}x{h} ({os.path.getsize(ACTIF)/1024/1024:.2f} Mo) : ALLUME")
        if a.push:
            publier("Bandeau evenement : nouveau visuel (allume)")
        return

    cible = {"on": ACTIF, "off": VEILLE}[a.action]
    if not os.path.exists(cible):
        sys.exit(f"Source manquante : {os.path.relpath(cible, RACINE)}")
    shutil.copyfile(cible, SERVI)
    programmer(a.eteindre_le)
    print("Bandeau", "ALLUME" if a.action == "on" else "ETEINT (veille)")
    if a.push:
        publier(f"Bandeau evenement : {'allume' if a.action == 'on' else 'eteint (veille)'}")
    else:
        print("Fichier mis a jour en local. Pousser :  git add -A && git commit -m ... && git push")


if __name__ == "__main__":
    main()
