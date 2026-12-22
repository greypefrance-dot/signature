#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste signatures_greype.exe sous Windows (lance par Actions > Outil signatures) :
liste lue sur GitHub, copie de chaque prenom, copie sans acces a GitHub, prenom
inconnu, dossier gabarits_30 a cote de l'exe, ouverture de la fenetre.

    python tools/tester_exe.py dist/signatures_greype.exe gabarits_30 build/sans_secours.exe

sans_secours.exe est le meme outil compile sans gabarits integres : s'il copie
une signature, elle vient forcement de GitHub.

ATTENTION : remplace le contenu du presse-papiers.
"""

import ctypes
import os
import shutil
import subprocess
import sys
import tempfile
import time

from copier_gabarits_gui import construire_cf_html, fragment_html, lire_dossier, lire_github

SANS_GITHUB = {**os.environ, "HTTPS_PROXY": "http://127.0.0.1:9"}


def presse_papiers_html():
    user32, kernel32 = ctypes.windll.user32, ctypes.windll.kernel32
    user32.OpenClipboard.argtypes = [ctypes.c_void_p]
    user32.GetClipboardData.restype = ctypes.c_void_p
    kernel32.GlobalLock.restype = ctypes.c_void_p
    kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
    kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
    assert user32.OpenClipboard(None), "presse-papiers occupe"
    try:
        h = user32.GetClipboardData(user32.RegisterClipboardFormatW("HTML Format"))
        assert h, "pas de HTML dans le presse-papiers"
        donnees = ctypes.string_at(kernel32.GlobalLock(h))
        kernel32.GlobalUnlock(h)
        return donnees
    finally:
        user32.CloseClipboard()


def vider():
    ctypes.windll.user32.OpenClipboard(None)
    ctypes.windll.user32.EmptyClipboard()
    ctypes.windll.user32.CloseClipboard()


def verifier(exe, prenom, html, env=None):
    vider()
    subprocess.run([exe, prenom], check=True, timeout=60, env=env)
    assert presse_papiers_html() == construire_cf_html(fragment_html(html)), f"copie differente : {prenom}"


def main():
    exe, attendus = os.path.abspath(sys.argv[1]), lire_dossier(sys.argv[2])
    assert attendus, "aucun gabarit attendu"

    try:
        en_ligne = lire_github()
    except Exception as e:                           # noqa: BLE001 — quota GitHub par adresse IP
        print(f"NON TESTE : liste lue sur GitHub, qui ne repond pas ici ({e})")
    else:
        prenom, html = next(iter(en_ligne.items()))
        verifier(os.path.abspath(sys.argv[3]), prenom, html)
        print(f"OK : liste lue sur GitHub ({len(en_ligne)} prenoms)")

    for prenom, html in attendus.items():
        verifier(exe, prenom, html)
    print(f"OK : {len(attendus)} signatures copiees")

    verifier(exe, next(iter(attendus)), next(iter(attendus.values())), env=SANS_GITHUB)
    print("OK : copie sans acces a GitHub")

    with tempfile.TemporaryDirectory() as tmp:
        copie = shutil.copy(exe, tmp)
        os.mkdir(os.path.join(tmp, "gabarits_30"))
        page = "<html><body><p>essai</p></body></html>"
        with open(os.path.join(tmp, "gabarits_30", "signature_essai.html"), "w", encoding="utf-8") as fh:
            fh.write(page)
        verifier(copie, "essai", page)
    print("OK : dossier gabarits_30 a cote de l'exe prioritaire")

    # sans console, l'erreur s'affiche dans une boite de dialogue : on verifie
    # seulement que rien n'est copie
    vider()
    p = subprocess.Popen([exe, "inconnu"])
    time.sleep(10)
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
    assert not ctypes.windll.user32.CountClipboardFormats(), "un prenom inconnu a ete copie"
    print("OK : prenom inconnu refuse")

    p = subprocess.Popen([exe])
    time.sleep(10)
    ouverte = ctypes.windll.user32.FindWindowW(None, "Signatures GREYPE")
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
    assert ouverte, "la fenetre ne s'est pas ouverte"
    print("OK : fenetre ouverte")


if __name__ == "__main__":
    main()
