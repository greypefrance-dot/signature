# Signatures e-mail GREYPE

Ce dépôt contient les images des signatures Outlook de GREYPE : un **bandeau événement**
commun à tout le monde, et une **signature nominative** par personne.

**Le principe :** chaque signature Outlook contient deux adresses d'images qui ne changent
jamais. Pour changer ce qui s'affiche, on remplace l'image ici, sur GitHub.
**Il n'y a rien à faire sur les postes ni dans Outlook.**

| Je veux… | Aller à |
|---|---|
| Publier un bandeau (salon, fêtes…) et prévoir sa fin | [Publier un bandeau](#publier-un-bandeau) |
| Éteindre, rallumer, changer la date | [Piloter le bandeau](#piloter-le-bandeau) |
| Modifier la signature de quelqu'un, ou en ajouter une | [Signatures nominatives](#signatures-nominatives) |
| Installer une signature dans Outlook | [Installer une signature](#installer-une-signature-dans-outlook) |
| Dupliquer la clé USB de l'outil | [Dupliquer la clé USB](#dupliquer-la-clé-usb) |
| Comprendre une panne | [En cas de problème](#en-cas-de-problème) |

## À ne jamais faire

- **Renommer `banniere_evenement_1108x277.gif`** : c'est le nom que lit le relais. Il reste
  le même quelle que soit la taille réelle de l'image.
- **Renommer une image de `nominatives/`** : le prénom fait partie de l'adresse collée dans Outlook.
- **Changer le sous-domaine `greype` dans Cloudflare** : toutes les images seraient coupées aussitôt.
- **Ajouter un attribut `height` aux images des gabarits** : le bandeau éteint laisserait un
  vide, et un bandeau plus haut serait écrasé.
- **Changer la largeur de 1108 px** : il faudrait recoller toutes les signatures. La hauteur est libre.

## Publier un bandeau

À refaire autant de fois que voulu, avec l'une des deux méthodes.

### Méthode 1 : depuis github.com, sans rien installer

1. Préparer un **GIF de 1108 px de large**, de moins de 2 Mo, nommé `evenement_courant.gif`.
2. Ouvrir le dossier [`bandeau/`](bandeau), puis *Add file* → *Upload files*, déposer le GIF
   (il remplace l'ancien) et cliquer sur *Commit changes*.
3. Ouvrir [*Actions* → *Bandeau*](https://github.com/greypefrance-dot/signature/actions/workflows/bandeau.yml), puis *Run workflow* →
   `rallumer`. Attendre la coche verte.
4. Pour prévoir l'extinction : dans `bandeau/`, *Add file* → *Create new file*, nom
   `extinction.txt`, avec la date seule, par exemple `31/01/2028`. Puis *Commit changes*.

> L'étape 4 vient toujours **après** l'étape 3, car rallumer efface la date précédente.

### Méthode 2 : avec le script

Il faut un clone du dépôt et les [outils nécessaires](#outils-nécessaires).

```bash
git switch main
git pull
python tools/bandeau.py nouveau visuel.png --eteindre-le 31/01/2028 --push
```

Le script accepte GIF, PNG, JPG, WEBP et MP4 de toute taille. Il met le visuel à 1108 px de
large sans le rogner, le compresse sous 2,5 Mo, le publie et note la date d'extinction.
Un GIF déjà à 1108 px de large est publié tel quel, sans compression.

- **Sans extinction prévue :** retirer `--eteindre-le`.
- **Pour voir avant de publier :** lancer la commande sans `--push`, ouvrir
  `banniere_evenement_1108x277.gif`, puis publier avec
  `python tools/bandeau.py on --eteindre-le 31/01/2028 --push`. Redonner la date, sinon elle est effacée.
- **Pour imposer une hauteur :** ajouter `--hauteur 277`. Des bandes blanches complètent le
  visuel si ses proportions sont différentes.

### Vérifier

Au bout de 10 minutes environ, ouvrir <https://greype-sig.greype.workers.dev/bandeau> en
navigation privée : c'est l'image que reçoivent les signatures.

### Choisir le visuel

- **Hauteur :** 277 px (format 4:1) reste discret. Un visuel 2:1 donne 554 px.
- **Animation :** Outlook classique n'affiche que la première image. Le script y place la
  dernière image de l'animation. Avec un GIF préparé à la main, c'est à prévoir soi-même.

## Piloter le bandeau

| Je veux… | Sur github.com | Avec le script |
|---|---|---|
| Éteindre maintenant | [*Actions* → *Bandeau*](https://github.com/greypefrance-dot/signature/actions/workflows/bandeau.yml) → *Run workflow* → `eteindre` | `python tools/bandeau.py off --push` |
| Rallumer le dernier bandeau | même endroit, choix `rallumer` | `python tools/bandeau.py on --push` |
| Prévoir ou changer la date de fin | créer ou modifier `bandeau/extinction.txt` | `python tools/bandeau.py on --eteindre-le 31/01/2028 --push` |
| Annuler l'extinction prévue | supprimer `bandeau/extinction.txt` | `python tools/bandeau.py on --push` |
| Connaître l'état | ouvrir [l'image servie](https://greype-sig.greype.workers.dev/bandeau) (vide = éteint) | `python tools/bandeau.py status` |

Dans la colonne « script », les commandes `on` allument aussi le bandeau s'il était éteint.

**Comment ça s'éteint :** l'image servie est remplacée par un GIF transparent de 1 px de haut.
Le bandeau disparaît sans laisser de vide.

**Extinction automatique :** chaque matin vers 6 h ou 7 h (heure de Paris, parfois avec du
retard), GitHub lit `bandeau/extinction.txt` et éteint le bandeau si la date est atteinte.

- Publier, rallumer ou éteindre avec le script ou le bouton *Actions* efface la date
  précédente, sauf si `--eteindre-le` en donne une nouvelle.
- GitHub suspend cette tâche après 60 jours sans activité sur le dépôt. Avant chaque
  événement, vérifier dans [*Actions* → *Bandeau*](https://github.com/greypefrance-dot/signature/actions/workflows/bandeau.yml)
  qu'elle est active. Sinon, cliquer sur *Enable workflow*.
- Un visuel déposé directement sous le nom `banniere_evenement_1108x277.gif` ne s'éteint pas
  automatiquement. Passer par l'une des deux méthodes ci-dessus.

## Signatures nominatives

Une image par personne dans [`nominatives/`](nominatives) : `prenom.jpg` pour un visuel fixe,
`prenom.gif` pour un visuel animé. Le nom est en minuscules, sans accent ni espace.

### Modifier ou ajouter une signature

1. Mettre les visuels reçus dans un dossier, puis lancer :

   ```bash
   python tools/normaliser_nominatives.py dossier_recu/ -o nominatives/
   ```

   Le script nomme chaque fichier d'après le prénom, le met à 1108 px de large et le compresse.
   La hauteur suit le visuel.
2. Lire la liste « A VERIFIER » affichée à la fin : doublon de prénom, source trop petite,
   fichier trop lourd. Le script affiche parfois aussi une « HAUTEUR A METTRE DANS LE HTML » :
   **l'ignorer**, les gabarits actuels n'en ont pas besoin.
3. Si le format change (`.gif` vers `.jpg` par exemple), **supprimer l'ancien fichier**. Le
   relais cherche `.gif`, puis `.jpg`, puis `.png`, et sert le premier trouvé.
4. Publier sur `main`, puis vérifier `https://greype-sig.greype.workers.dev/n/PRENOM` après
   10 minutes environ.

Une signature déjà installée se met à jour toute seule. Une nouvelle personne doit installer
la sienne une fois.

### Retirer une signature

Supprimer l'image de `nominatives/`. Elle ne s'affichera plus, y compris dans les anciens
mails de la personne.

## Installer une signature dans Outlook

À faire **une seule fois par personne**.

1. Sous Windows, ouvrir `signatures_greype.exe`, choisir le prénom, puis *Copier dans le
   presse-papiers*. La liste des prénoms vient directement de `nominatives/`.
2. Sans l'outil (Mac, par exemple) : générer les gabarits, ouvrir `gabarits/signature_PRENOM.html`
   dans Chrome ou Edge, puis Ctrl+A et Ctrl+C.

   ```bash
   python tools/generer_gabarits.py --worker https://greype-sig.greype.workers.dev -o gabarits/
   ```

3. Coller avec Ctrl+V dans l'éditeur de signature d'Outlook et enregistrer.
4. **Tester :** envoyer un mail vers une adresse Gmail, puis *Afficher l'original*. Le texte
   doit contenir `greype-sig.greype.workers.dev`. S'il contient `cid:` à la place, Outlook a
   copié les images dans le mail, et cette signature ne suivra pas les changements. Ce point
   n'a pas encore été vérifié avec Outlook classique.

**Ajouter une personne ne demande pas de nouvel exe :** dès que son image est sur `main`, son
prénom apparaît dans l'outil. Si GitHub ne répond pas, l'outil utilise la liste intégrée à sa
compilation. Un dossier `gabarits_30` placé à côté de l'exe remplace ces deux listes.

### Dupliquer la clé USB

1. Télécharger [`cle_usb_signatures.zip`](https://github.com/greypefrance-dot/signature/releases/latest/download/cle_usb_signatures.zip) :
   il contient toujours la dernière version.
2. Clic droit sur le fichier → *Extraire tout*, puis choisir la clé USB. On obtient un dossier
   `Signatures GREYPE` avec `signatures_greype.exe` et `LISEZMOI.txt`.
3. Ouvrir `signatures_greype.exe` depuis la clé pour vérifier que la liste des prénoms s'affiche.

Si Windows ou l'antivirus bloque l'exe (il n'est pas signé) : clic droit → *Propriétés* →
*Débloquer*, ou ajouter une exception.

**Mise à jour automatique :** une fois sur la clé, l'outil se met à jour tout seul. À l'ouverture
de la fenêtre, il télécharge la version publiée si elle a changé, la vérifie et s'en sert au
lancement suivant. Sans internet ou sur une clé protégée en écriture, il garde sa version. Les
clés préparées avant le 22/12/2026 n'ont pas cette fonction : y recopier l'outil une fois.

**Modifier l'outil :** dès que son code change sur `main`, GitHub le compile, le teste sous
Windows et le publie. Pour annuler une version ratée, supprimer la dernière *release* : les
outils reviennent à la précédente.

## En cas de problème

| Symptôme | Cause probable et solution |
|---|---|
| Le nouveau visuel n'apparaît pas | Attendre 10 minutes, puis vérifier en navigation privée. Un mail déjà ouvert peut garder l'ancienne image plus longtemps, surtout dans Gmail. |
| L'adresse du bandeau est à jour, mais pas une signature | Outlook a sans doute copié l'image au lieu du lien. Faire le test ci-dessus, puis recoller la signature. |
| Le bandeau ne s'est pas éteint à la date prévue | Vérifier que la tâche *Bandeau* est active et que la date est au format `JJ/MM/AAAA`. En attendant, lancer `eteindre`. |
| `status` affiche `INCONNU` | L'image servie a été déposée à la main. Lancer `on` ou `off` pour revenir à un état normal. |
| Une signature affiche encore l'ancien visuel | Un ancien `.gif` du même prénom est resté dans `nominatives/`. Le supprimer. |
| Toutes les images ont disparu | Le relais ne répond plus : vérifier le compte Cloudflare, puis que ce dépôt est toujours public. |

## Fonctionnement technique

```
Outlook  →  relais Cloudflare (adresse fixe)  →  image dans ce dépôt, branche main
```

| Image | Adresse dans les signatures | Fichier servi |
|---|---|---|
| Bandeau | `https://greype-sig.greype.workers.dev/bandeau` | `banniere_evenement_1108x277.gif` |
| Nominative | `https://greype-sig.greype.workers.dev/n/PRENOM` | `nominatives/PRENOM` en `.gif`, `.jpg` ou `.png` |

Seule la branche `main` compte. Le délai de 10 minutes vient de deux caches de 5 minutes.

### Contenu du dépôt

```
banniere_evenement_1108x277.gif    image servie : bandeau en cours ou image vide
bandeau/
  evenement_courant.gif            dernier bandeau publié
  veille_1108x1.gif                image vide, utilisée quand le bandeau est éteint
  extinction.txt                   date de fin (absent = pas d'extinction prévue)
nominatives/                       une image par personne
tools/
  bandeau.py                       publier, allumer, éteindre
  normalise_banniere.py            mise au format du bandeau, appelée par bandeau.py
  normaliser_nominatives.py        mise au format des signatures nominatives
  generer_gabarits.py              gabarits HTML à coller dans Outlook
  copier_gabarits_gui.py           code source de signatures_greype.exe (utilise generer_gabarits.py)
  tester_exe.py                    essais de l'exe sous Windows
  LISEZMOI.txt                     mode d'emploi fourni avec l'exe
worker/worker.js                   code du relais Cloudflare
.github/workflows/bandeau.yml      extinction automatique et bouton Actions
.github/workflows/outil.yml        compilation, essais et publication de signatures_greype.exe
```

### Outils nécessaires

- **Python 3 et Pillow** : `pip install pillow`
- **ffmpeg et gifsicle**, sauf pour un bandeau déjà en GIF de 1108 px de large. Sous Windows :
  `winget install ffmpeg` et `choco install gifsicle`

### URL stable (Cloudflare Worker)

Le relais `greype-sig` tourne sur le compte Cloudflare professionnel de GREYPE. Il permet de
changer le format d'une image sans changer son adresse.

- **Modifier son code :** modifier [`worker/worker.js`](worker/worker.js), puis le recoller dans
  Cloudflare (*Workers & Pages* → `greype-sig` → *Edit code* → *Deploy*). Publier sur GitHub ne
  suffit pas.
- **Protéger le compte :** si le compte Cloudflare est perdu ou suspendu, toutes les signatures
  perdent leurs images. Activer la double authentification et garder les codes de secours.
- **Changer de compte Cloudflare :** installer d'abord une copie du relais sur le nouveau compte,
  sous le même nom. Renommer ensuite le sous-domaine de l'ancien compte, puis reprendre aussitôt
  `greype` sur le nouveau. Prévoir quelques minutes de coupure.

### Plusieurs sociétés

Le même relais sert plusieurs sociétés, chacune avec son dépôt et son bandeau indépendant :

| Société | Adresses | Dépôt |
|---|---|---|
| GREYPE | `/bandeau`, `/n/PRENOM` | `greypefrance-dot/signature` |
| LUNIPRIM'S | `/lp/bandeau`, `/lp/n/PRENOM` | [`greypefrance-dot/luniprims-signature`](https://github.com/greypefrance-dot/luniprims-signature) |

Pour en ajouter une : créer un dépôt public sur le modèle de `luniprims-signature`, ajouter une
ligne dans la table `SOCIETES` de `worker/worker.js`, puis recoller le code dans Cloudflare.

### Confidentialité

Ce dépôt est public : n'y mettre que des visuels et des coordonnées professionnelles.
