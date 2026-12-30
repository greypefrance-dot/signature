#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Signatures GREYPE — copie un gabarit de signature dans le presse-papiers
(HTML riche), pret a coller dans Outlook (Ctrl+V dans l'editeur de signature).

  - sans argument : fenetre avec la liste des prenoms
  - avec un prenom : copie directement et quitte  (ex: signatures_greype.exe alex)

D'ou viennent les signatures, dans l'ordre :
  1. un dossier "gabarits_30" a cote de l'exe, s'il existe (il impose sa liste) ;
  2. la liste des images de nominatives/ sur GitHub : le gabarit est construit
     par generer_gabarits.py. Ajouter ou retirer une image suffit, sans recompiler ;
  3. si GitHub ne repond pas : les gabarits EMBARQUES a la compilation.

Le programme aussi se met a jour : a l'ouverture de la fenetre, il compare son
empreinte a celle de l'exe publie (Releases du depot), telecharge le nouveau si
besoin, le verifie et prend sa place. La nouvelle version sert au lancement
suivant. Sans internet ou sur une cle protegee, il garde la version presente.

Compilation : faite par GitHub (Actions > Outil signatures). A la main, sous
Windows, depuis la racine du depot :
    python tools/generer_gabarits.py --worker https://greype-sig.greype.workers.dev -o gabarits_30
    python -m PyInstaller --onefile --noconsole --name signatures_greype ^
        --add-data "%CD%\\gabarits_30;gabarits_30" tools/copier_gabarits_gui.py
"""

import ctypes
import hashlib
import json
import os
import re
import ssl
import sys
import threading
import time
import urllib.request

from generer_gabarits import EXT_OK, gabarit_html

RELAIS = "https://greype-sig.greype.workers.dev"
LISTE_GITHUB = "https://api.github.com/repos/greypefrance-dot/signature/contents/nominatives?ref=main"
EXE_PUBLIE = "https://github.com/greypefrance-dot/signature/releases/latest/download/signatures_greype.exe"
DELAI_GITHUB = 5                                 # secondes avant de passer aux gabarits embarques

CF_UNICODETEXT = 13
GMEM_MOVEABLE = 0x0002
GMEM_ZEROINIT = 0x0040


def dossier_exe():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def lire_dossier(dossier):
    """{prenom: html} des fichiers signature_<prenom>.html ; vide si le dossier manque."""
    gabarits = {}
    if os.path.isdir(dossier):
        for f in os.listdir(dossier):
            if f.startswith("signature_") and f.endswith(".html"):
                with open(os.path.join(dossier, f), encoding="utf-8") as fh:
                    gabarits[f[len("signature_"):-len(".html")]] = fh.read()
    return gabarits


def contexte_https():
    """Contexte HTTPS verifie, sans les certificats perimes restes dans Windows.

    Python charge aussi les perimes : un vieil "ISRG Root X2" (fin le 15/09/2025) suffit
    a faire refuser GitHub ("certificate has expired"), alors que les navigateurs l'ignorent.
    Le certificat du site et son nom restent controles.
    """
    valides = []
    for magasin in ("CA", "ROOT"):
        for der, codage, usages in ssl.enum_certificates(magasin):
            if codage != "x509_asn" or not (usages is True or ssl.Purpose.SERVER_AUTH.oid in usages):
                continue
            lecteur = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            try:
                lecteur.load_verify_locations(cadata=der)
            except ssl.SSLError:                 # certificat illisible
                continue
            infos = lecteur.get_ca_certs()
            if infos and ssl.cert_time_to_seconds(infos[0]["notAfter"]) > time.time():
                valides.append(der)
    return ssl.create_default_context(cadata=b"".join(valides) or None)


def ouvrir(url):
    return urllib.request.urlopen(url, timeout=DELAI_GITHUB, context=contexte_https())


def lire_github():
    """{prenom: html} d'apres les images de nominatives/ sur GitHub. Leve une exception si echec."""
    with ouvrir(LISTE_GITHUB) as r:
        fichiers = json.load(r)
    gabarits = {}
    for f in fichiers:
        prenom, ext = os.path.splitext(f["name"])
        # memes noms que ceux acceptes par le relais (worker.js)
        if ext.lower() in EXT_OK and re.fullmatch(r"[a-z0-9]{1,40}", prenom):
            gabarits[prenom] = gabarit_html(f"{RELAIS}/bandeau", f"{RELAIS}/n/{prenom}")
    if not gabarits:
        raise ValueError("aucune image dans nominatives/")
    return gabarits


def charger_gabarits():
    """Renvoie ({prenom: html}, origine affichable). Voir l'ordre en tete de fichier."""
    externe = lire_dossier(os.path.join(dossier_exe(), "gabarits_30"))
    if externe:
        return externe, "liste du dossier gabarits_30"
    try:
        return lire_github(), "liste à jour"
    except Exception:                                # noqa: BLE001 — toute panne reseau ou GitHub
        embarques = lire_dossier(os.path.join(getattr(sys, "_MEIPASS", dossier_exe()), "gabarits_30"))
        return embarques, "GitHub injoignable, liste intégrée à l'outil"


def telecharger(url):
    with ouvrir(url) as r:
        return r.read()


def installer(exe, contenu):
    """Remplace exe, meme en cours d'execution : Windows interdit de l'ecraser, pas de le renommer."""
    nouveau, ancien = exe + ".new", exe + ".old"
    with open(nouveau, "wb") as fh:
        fh.write(contenu)
        fh.flush()
        os.fsync(fh.fileno())                    # cle USB : tout est ecrit avant l'echange
    if os.path.exists(ancien):
        os.remove(ancien)
    os.rename(exe, ancien)
    try:
        os.rename(nouveau, exe)
    except OSError:
        os.rename(ancien, exe)
        raise


def mettre_a_jour(exe, url=EXE_PUBLIE):
    """Installe la version publiee si elle differe. Renvoie un message a afficher, ou ''."""
    try:
        os.remove(exe + ".old")                  # reste de la mise a jour precedente
    except OSError:
        pass
    try:
        attendue = telecharger(url + ".sha256").decode("ascii").split()[0].lower()
        with open(exe, "rb") as fh:
            if hashlib.sha256(fh.read()).hexdigest() == attendue:
                return ""
        contenu = telecharger(url)
    except Exception:                                # noqa: BLE001 — pas d'internet : on garde la version presente
        return ""
    if hashlib.sha256(contenu).hexdigest() != attendue:
        return ""                                # fichier incomplet ou altere : jamais installe
    try:
        installer(exe, contenu)
    except OSError as e:
        return f"Nouvelle version disponible, mais impossible de l'enregistrer ici ({e.strerror})."
    return "Nouvelle version installée : elle servira au prochain lancement."


def fragment_html(html):
    m = re.search(r"<body[^>]*>(.*)</body>", html, re.S)
    frag = m.group(1) if m else html
    return re.sub(r"<!--.*?-->", "", frag, flags=re.S).strip()


def construire_cf_html(fragment):
    """Format 'HTML Format' du presse-papiers Windows (offsets en octets UTF-8)."""
    debut = "<html><body>\r\n<!--StartFragment-->"
    fin = "<!--EndFragment-->\r\n</body></html>"
    entete = ("Version:0.9\r\nStartHTML:{:010d}\r\nEndHTML:{:010d}\r\n"
              "StartFragment:{:010d}\r\nEndFragment:{:010d}\r\n")
    n = len(entete.format(0, 0, 0, 0).encode("utf-8"))
    b = lambda s: len(s.encode("utf-8"))
    start_frag = n + b(debut)
    end_frag = start_frag + b(fragment)
    end_html = end_frag + b(fin)
    return (entete.format(n, end_html, start_frag, end_frag) + debut + fragment + fin).encode("utf-8")


def copier(html):
    """Met le gabarit dans le presse-papiers (HTML + texte). Leve OSError si echec."""
    user32, kernel32 = ctypes.windll.user32, ctypes.windll.kernel32
    kernel32.GlobalAlloc.restype = ctypes.c_void_p
    kernel32.GlobalAlloc.argtypes = [ctypes.c_uint, ctypes.c_size_t]
    kernel32.GlobalLock.restype = ctypes.c_void_p
    kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
    kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
    user32.OpenClipboard.argtypes = [ctypes.c_void_p]
    user32.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]
    user32.SetClipboardData.restype = ctypes.c_void_p
    user32.RegisterClipboardFormatW.argtypes = [ctypes.c_wchar_p]

    cf_html = user32.RegisterClipboardFormatW("HTML Format")
    donnees_html = construire_cf_html(fragment_html(html)) + b"\x00"
    donnees_txt = "Cordialement,".encode("utf-16-le") + b"\x00\x00"

    for _ in range(20):                      # le presse-papiers peut etre occupe un instant
        if user32.OpenClipboard(None):
            break
        time.sleep(0.1)
    else:
        raise OSError("presse-papiers occupe")
    try:
        user32.EmptyClipboard()
        for fmt, data in ((cf_html, donnees_html), (CF_UNICODETEXT, donnees_txt)):
            h = kernel32.GlobalAlloc(GMEM_MOVEABLE | GMEM_ZEROINIT, len(data))
            p = kernel32.GlobalLock(h)
            ctypes.memmove(p, data, len(data))
            kernel32.GlobalUnlock(h)
            if not user32.SetClipboardData(fmt, h):
                raise OSError("SetClipboardData a echoue")
    finally:
        user32.CloseClipboard()


def fenetre():
    import tkinter as tk
    from tkinter import ttk

    gabarits = {}
    root = tk.Tk()
    root.title("Signatures GREYPE")
    root.geometry("360x560")
    root.minsize(320, 400)

    ttk.Label(root, text="Choisis un prénom puis Entrée (ou double-clic)",
              padding=(10, 10, 10, 4)).pack(anchor="w")
    filtre = tk.StringVar()
    entree = ttk.Entry(root, textvariable=filtre)
    entree.pack(fill="x", padx=10)

    cadre = ttk.Frame(root)
    cadre.pack(fill="both", expand=True, padx=10, pady=8)
    lb = tk.Listbox(cadre, font=("Segoe UI", 12), activestyle="dotbox", exportselection=False)
    sb = ttk.Scrollbar(cadre, command=lb.yview)
    lb.config(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y")
    lb.pack(side="left", fill="both", expand=True)

    statut = tk.StringVar(value="Chargement de la liste…")
    ttk.Label(root, textvariable=statut, padding=(10, 0, 10, 6), wraplength=330).pack(anchor="w")
    version = tk.StringVar()
    ttk.Label(root, textvariable=version, padding=(10, 0, 10, 6), wraplength=330).pack(anchor="w")

    visibles = []

    def remplir(*_):
        nonlocal visibles
        t = filtre.get().strip().lower()
        visibles = [p for p in sorted(gabarits) if t in p]
        lb.delete(0, "end")
        for p in visibles:
            lb.insert("end", p.capitalize())
        if visibles:
            lb.selection_set(0)

    def valider(*_):
        sel = lb.curselection()
        if not sel:
            return
        p = visibles[sel[0]]
        try:
            copier(gabarits[p])
            statut.set(f"✔ {p.capitalize()} copié — colle avec Ctrl+V dans Outlook.")
        except Exception as e:                       # noqa: BLE001
            statut.set(f"✘ Échec : {e}")

    def bas(_):
        sel = lb.curselection()
        if sel and sel[0] + 1 < lb.size():
            lb.selection_clear(0, "end"); lb.selection_set(sel[0] + 1); lb.see(sel[0] + 1)
        return "break"

    def haut(_):
        sel = lb.curselection()
        if sel and sel[0] > 0:
            lb.selection_clear(0, "end"); lb.selection_set(sel[0] - 1); lb.see(sel[0] - 1)
        return "break"

    filtre.trace_add("write", remplir)
    entree.bind("<Return>", valider)
    entree.bind("<Down>", bas)
    entree.bind("<Up>", haut)
    lb.bind("<Double-Button-1>", valider)
    lb.bind("<Return>", valider)
    ttk.Button(root, text="Copier dans le presse-papiers", command=valider).pack(
        fill="x", padx=10, pady=(0, 10))
    entree.focus_set()

    # chargement en arriere-plan : la fenetre s'affiche tout de suite
    resultat, maj = [], []

    def travailler():
        resultat.append(charger_gabarits())
        if getattr(sys, "frozen", False):
            maj.append(mettre_a_jour(sys.executable))

    threading.Thread(target=travailler, daemon=True).start()

    def attendre():
        if not resultat:
            root.after(100, attendre)
            return
        recus, origine = resultat[0]
        gabarits.update(recus)
        statut.set(f"Prêt ({origine})." if recus else "✘ Aucune signature trouvée. Vérifie la connexion internet.")
        remplir()
        attendre_maj()

    def attendre_maj():
        if maj:
            version.set(maj[0])
        else:
            root.after(500, attendre_maj)

    attendre()
    root.mainloop()


def main():
    if len(sys.argv) > 1:
        p = sys.argv[1].strip().lower()
        gabarits, origine = charger_gabarits()
        if p not in gabarits:
            sys.exit(f"Prénom inconnu : {p} ({origine})")
        copier(gabarits[p])
        return
    fenetre()


if __name__ == "__main__":
    main()
