#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
normalise_banniere.py
---------------------
Normalise n'importe quel visuel (GIF, PNG, JPG, MP4, WEBP...) en un GIF
de 1108 px de large pour les signatures Outlook. La hauteur suit le format
du visuel (rien n'est rogne) ; --hauteur 277 force l'ancien format plat.

En temps normal, inutile de lancer ce script a la main :
"python tools/bandeau.py nouveau visuel.png" l'appelle tout seul.

Usage :
    python normalise_banniere.py visuel_noel.mp4
    python normalise_banniere.py visuel.png --hauteur 277 --fit cover
    python normalise_banniere.py visuel.gif --out banniere.gif --max-mo 1.5

Le fichier produit doit ensuite etre pousse sur GitHub SOUS LE MEME NOM
que le precedent : les signatures Outlook ne sont jamais retouchees.
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile

# ============================================================
#  REGLAGES — a modifier seulement si tes signatures changent
# ============================================================
TARGET_W = 1108          # doit correspondre a width="..." dans la signature
BG_COLOR = "white"       # fond des bandes de remplissage en mode "contain"
DEFAULT_FPS = 20
DEFAULT_MAX_MO = 2.5
# ============================================================


def a_outil(nom):
    return shutil.which(nom) is not None


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def taille_source(src):
    """Largeur et hauteur du visuel fourni."""
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", src])
    try:
        w, h = r.stdout.strip().splitlines()[0].strip("x").split("x")[:2]
        return int(w), int(h)
    except (IndexError, ValueError):
        sys.exit(f"Visuel illisible : {src}\n{r.stderr.strip()}")


def filtre_cadrage(fit, hauteur):
    """Construit le filtre ffmpeg qui force TARGET_W x hauteur."""
    if fit == "cover":
        # remplit tout le cadre, rogne ce qui depasse
        return (f"scale={TARGET_W}:{hauteur}:force_original_aspect_ratio=increase:flags=lanczos,"
                f"crop={TARGET_W}:{hauteur}")
    if fit == "stretch":
        # deforme pour remplir — a eviter
        return f"scale={TARGET_W}:{hauteur}:flags=lanczos"
    # contain (defaut) : visuel entier, bandes de remplissage
    return (f"scale={TARGET_W}:{hauteur}:force_original_aspect_ratio=decrease:flags=lanczos,"
            f"pad={TARGET_W}:{hauteur}:(ow-iw)/2:(oh-ih)/2:color={BG_COLOR}")


def construire_gif_fixe(src, dst, fit, hauteur):
    """Visuel sans animation : palette complete et tramage fin, sans perte ajoutee."""
    vf = (f"{filtre_cadrage(fit, hauteur)},split[s0][s1];"
          f"[s0]palettegen=max_colors=255:reserve_transparent=0:stats_mode=full[p];"
          f"[s1][p]paletteuse=dither=sierra2_4a")
    r = run(["ffmpeg", "-v", "error", "-i", src, "-vf", vf, "-frames:v", "1", "-y", dst])
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg a echoue :\n{r.stderr}")


def construire_gif(src, dst, fps, couleurs, fit, hauteur):
    vf = (f"fps={fps},{filtre_cadrage(fit, hauteur)},split[s0][s1];"
          f"[s0]palettegen=max_colors={couleurs}:stats_mode=diff[p];"
          f"[s1][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle")
    r = run(["ffmpeg", "-v", "error", "-i", src, "-vf", vf, "-loop", "0", "-y", dst])
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg a echoue :\n{r.stderr}")


def poster_et_compresser(src, dst, lossy, tmp):
    """
    Place la derniere image en tete (Outlook classique n'affiche que la 1re),
    puis optimise. Retourne la taille du fichier produit.
    """
    from PIL import Image

    propre = os.path.join(tmp, "propre.gif")
    run(["gifsicle", "--colors=255", src, "-o", propre])
    if not os.path.exists(propre):
        propre = src

    n = Image.open(propre).n_frames
    if n <= 1:
        run(["gifsicle", "-O3", f"--lossy={lossy}", "--careful", propre, "-o", dst])
        return os.path.getsize(dst)

    tete = os.path.join(tmp, "tete.gif")
    corps = os.path.join(tmp, "corps.gif")
    run(["gifsicle", "-U", propre, f"#{n-1}", "-o", tete])
    run(["gifsicle", "-U", propre, "-o", corps])

    im = Image.open(propre)
    im.seek(1)
    delai = max(2, round((im.info.get("duration") or 50) / 10))

    run(["gifsicle", "-d2", tete, f"-d{delai}", corps,
         "-O3", f"--lossy={lossy}", "--careful", "--loopcount=forever", "-o", dst])
    return os.path.getsize(dst)


def verifier(chemin):
    from PIL import Image
    im = Image.open(chemin)
    return im.size, getattr(im, "n_frames", 1)


def est_fixe(src):
    """True si le visuel est une image sans animation."""
    from PIL import Image
    try:
        with Image.open(src) as im:
            return getattr(im, "n_frames", 1) == 1
    except OSError:          # video : Pillow ne sait pas la lire
        return False


def normaliser(source, sortie, fit="contain", hauteur=None, fps=DEFAULT_FPS,
               max_mo=DEFAULT_MAX_MO):
    """Produit le GIF `sortie`. hauteur=None : celle du visuel, sans rognage."""
    if not os.path.exists(source):
        sys.exit(f"Introuvable : {source}")
    manquants = [o for o in ("ffmpeg", "ffprobe", "gifsicle") if not a_outil(o)]
    if manquants:
        sys.exit("Outil(s) manquant(s) : " + ", ".join(manquants) +
                 "\nWindows : winget install ffmpeg  /  choco install gifsicle")

    if hauteur is None:
        w, h = taille_source(source)
        hauteur = max(1, round(h * TARGET_W / w))
    plafond = max_mo * 1024 * 1024
    print(f"Cible : {TARGET_W}x{hauteur}  |  cadrage {fit}  |  max {max_mo} Mo\n")

    with tempfile.TemporaryDirectory() as tmp:
        brut = os.path.join(tmp, "brut.gif")
        retenu = False

        if est_fixe(source):
            construire_gif_fixe(source, brut, fit, hauteur)
            if os.path.getsize(brut) <= plafond:
                shutil.copyfile(brut, sortie)
                retenu = True

        # animation (ou image fixe trop lourde) : on desserre progressivement
        # jusqu'a tenir dans le budget
        essais = [(200, 25), (160, 40), (128, 60), (96, 90), (64, 120), (48, 160)]
        for couleurs, lossy in essais:
            if retenu:
                break
            construire_gif(source, brut, fps, couleurs, fit, hauteur)
            taille = poster_et_compresser(brut, sortie, lossy, tmp)
            retenu = taille <= plafond
            print(f"  {couleurs:>3} couleurs / lossy {lossy:>3}  ->  "
                  f"{taille / 1048576:5.2f} Mo   {'OK' if retenu else 'trop lourd'}")

        if not retenu:
            sys.exit("\nBudget non atteint meme au reglage minimal.\n"
                     "Baisse --fps (12 ou 15) ou augmente --max-mo.")

    dims, frames = verifier(sortie)
    if dims != (TARGET_W, hauteur):
        sys.exit(f"\nALERTE : dimensions {dims} != cible attendue. Ne pas publier.")
    print(f"\n{sortie}\n  {dims[0]}x{dims[1]}  |  {frames} image(s)  |  "
          f"{os.path.getsize(sortie) / 1048576:.2f} Mo")


def main():
    p = argparse.ArgumentParser(description="Normalise un visuel en GIF de signature")
    p.add_argument("source", help="fichier d'entree (gif, png, jpg, mp4, webp...)")
    p.add_argument("--out", default="banniere_signature.gif", help="fichier de sortie")
    p.add_argument("--hauteur", type=int, default=None,
                   help="hauteur imposee en px (defaut : celle du visuel, sans rognage)")
    p.add_argument("--fit", choices=["contain", "cover", "stretch"], default="contain",
                   help="avec --hauteur : contain = visuel entier + bandes (defaut) | "
                        "cover = remplit et rogne | stretch = deforme")
    p.add_argument("--fps", type=int, default=DEFAULT_FPS)
    p.add_argument("--max-mo", type=float, default=DEFAULT_MAX_MO,
                   help="poids maximum vise en Mo")
    args = p.parse_args()
    normaliser(args.source, args.out, args.fit, args.hauteur, args.fps, args.max_mo)


if __name__ == "__main__":
    main()
