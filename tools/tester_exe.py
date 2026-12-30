#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste signatures_greype.exe sous Windows (lance par Actions > Outil signatures) :
liste lue sur GitHub, copie de chaque prenom, copie sans acces a GitHub, prenom
inconnu, dossier gabarits_30 a cote de l'exe, ouverture de la fenetre,
mise a jour du programme pendant qu'il tourne.

    python tools/tester_exe.py dist/signatures_greype.exe gabarits_30 build/sans_secours.exe [U:\\ V:\\ ...]

Les lecteurs indiques servent aux essais de mise a jour (formats de cle USB).
sans_secours.exe est le meme outil compile sans gabarits integres : s'il copie
une signature, elle vient forcement de GitHub.

ATTENTION : remplace le contenu du presse-papiers.
"""

import ctypes
import functools
import hashlib
import http.server
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time

from copier_gabarits_gui import construire_cf_html, fragment_html, lire_dossier, lire_github, mettre_a_jour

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


def fermer(p):
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
    p.wait(timeout=20)


def tester_maj(exe, dossier, url, publie, prenom, html):
    """Met a jour une copie de l'exe qui tourne dans dossier, puis verifie la version installee."""
    cible = os.path.join(dossier, "signatures_greype.exe")
    with open(exe, "rb") as fh:
        origine = fh.read()
    with open(cible, "wb") as fh:
        fh.write(origine)
    p = subprocess.Popen([cible], env=SANS_GITHUB)   # sa propre mise a jour ne doit pas interferer
    time.sleep(8)
    assert p.poll() is None, "l'outil ne tourne pas"

    with open(publie + ".sha256", "w", encoding="ascii") as fh:
        fh.write("0" * 64)
    assert mettre_a_jour(cible, url) == "", "un fichier altere a ete accepte"
    with open(cible, "rb") as fh:
        assert fh.read() == origine, "un fichier altere a ete installe"

    with open(publie, "rb") as fh:
        attendu = fh.read()
    with open(publie + ".sha256", "w", encoding="ascii") as fh:
        fh.write(hashlib.sha256(attendu).hexdigest())
    message = mettre_a_jour(cible, url)
    assert message.startswith("Nouvelle version install"), message or "pas de mise a jour"
    fermer(p)
    with open(cible, "rb") as fh:
        assert fh.read() == attendu, "la nouvelle version n'est pas en place"
    verifier(cible, prenom, html, env=SANS_GITHUB)
    assert mettre_a_jour(cible, url) == "", "mise a jour en boucle"
    assert os.listdir(dossier).count("signatures_greype.exe.old") == 0, "ancienne version non effacee"


def main():
    exe, attendus = os.path.abspath(sys.argv[1]), lire_dossier(sys.argv[2])
    assert attendus, "aucun gabarit attendu"
    with open(exe, "rb") as fh:
        compile_ici = fh.read()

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
    fermer(p)
    assert not ctypes.windll.user32.CountClipboardFormats(), "un prenom inconnu a ete copie"
    print("OK : prenom inconnu refuse")

    # sans GitHub : sinon l'exe a tester se remplace lui-meme par la version deja publiee
    p = subprocess.Popen([exe], env=SANS_GITHUB)
    time.sleep(10)
    ouverte = ctypes.windll.user32.FindWindowW(None, "Signatures GREYPE")
    fermer(p)
    assert ouverte, "la fenetre ne s'est pas ouverte"
    print("OK : fenetre ouverte")

    with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as local:
        # "nouvelle version" servie en local : le meme exe, avec un octet de plus a la fin
        publie = os.path.join(tmp, "signatures_greype.exe")
        with open(exe, "rb") as src, open(publie, "wb") as dst:
            dst.write(src.read() + b"\0")
        service = functools.partial(http.server.SimpleHTTPRequestHandler, directory=tmp)
        serveur = http.server.ThreadingHTTPServer(("127.0.0.1", 0), service)
        threading.Thread(target=serveur.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{serveur.server_port}/signatures_greype.exe"
        for dossier in [local, *sys.argv[4:]]:
            tester_maj(exe, dossier, url, publie, *next(iter(attendus.items())))
            print(f"OK : mise a jour pendant l'execution dans {dossier}")
        serveur.shutdown()

    with open(exe, "rb") as fh:
        assert fh.read() == compile_ici, "l'exe a publier a ete remplace pendant les essais"
    print("OK : l'exe a publier est bien celui qui vient d'etre compile")


if __name__ == "__main__":
    main()
