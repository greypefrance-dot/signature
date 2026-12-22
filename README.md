# Signatures GREYPE — README

Dernière mise à jour : voir date du commit. Écrit pour qu'Adrien n'ait plus à
redemander comment tout ça marche.

---

## 0. Aide-mémoire (à lire en premier)

### Recette : un nouvel événement, de A à Z

À refaire autant de fois que voulu. Personne n'a rien à toucher dans Outlook.

**Méthode 1, avec le script** (un clone du dépôt, Python + Pillow, `ffmpeg`, `gifsicle`) :

```bash
git switch main && git pull
python tools/bandeau.py nouveau visuel.png --eteindre-le 10/01/2027 --push
```

C'est tout : le visuel (image ou vidéo, toute taille) est mis au bon format, publié,
et GitHub l'éteindra seul le matin de la date indiquée.

**Méthode 2, uniquement sur github.com** (rien à installer) :

1. Préparer un GIF de **1108 px de large** (< 2 Mo), nommé `evenement_courant.gif`.
2. Dossier `bandeau/` → *Add file* → *Upload files* → déposer le GIF (il remplace
   l'ancien) → *Commit changes*.
3. Onglet *Actions* → *Bandeau* → *Run workflow* → choisir `rallumer`. Attendre la
   coche verte.
4. Dossier `bandeau/` → *Add file* → *Create new file* → nom `extinction.txt`, contenu :
   la date seule, par exemple `10/01/2027` → *Commit changes*.
   **À faire après l'étape 3** : rallumer efface la date précédente.

**Dans les deux cas, vérifier** au bout de ~10 min :
<https://greype-sig.greype.workers.dev/bandeau> en navigation privée, puis dans *Actions* →
*Bandeau* que la tâche est active (GitHub la suspend après 60 jours sans activité sur le
dépôt : bouton *Enable workflow*).

| Ensuite, je veux… | Sur github.com |
|---|---|
| Changer la date | modifier `bandeau/extinction.txt` |
| Annuler l'extinction automatique | supprimer `bandeau/extinction.txt` |
| Éteindre tout de suite | *Actions* → *Bandeau* → *Run workflow* → `eteindre` |

Exemple réel : le bandeau des fêtes 2026, publié le 22/12/2026, extinction le 10/01/2027.
Détails : §4 (visuel), §4bis (on/off), §4ter (date).

### Allumer / éteindre le bandeau événementiel (le « switch »)

Le bandeau est la 1re image de toutes les signatures. L'allumer ou l'éteindre =
changer le contenu d'**un seul fichier** sur GitHub, `banniere_evenement_1108x277.gif`.
**Rien à modifier sur les postes ni dans Outlook.** Valable pour toutes les
signatures d'un coup. Délai : jusqu'à ~10 min (2 caches de 5 min), plus long
dans les mails déjà ouverts (proxy Gmail).

**État actuel :** `python tools/bandeau.py status`, ou ouvrir
<https://greype-sig.greype.workers.dev/bandeau> (image vide = éteint).

| Je veux… | Avec le script (clone + Python) | Directement sur github.com (sans rien installer) |
|---|---|---|
| **Éteindre** | `python tools/bandeau.py off --push` | onglet *Actions* → *Bandeau* → *Run workflow* → `eteindre` |
| **Éteindre à une date** | ajouter `--eteindre-le 10/01/2027` à `on` ou `nouveau` | écrire la date dans `bandeau/extinction.txt` (§4ter) |
| **Rallumer** le bandeau en cours | `python tools/bandeau.py on --push` | idem, choix `rallumer` |
| **Nouveau** bandeau (autre événement) | `python tools/bandeau.py nouveau visuel.png --push` (tout format, voir §4) | méthode 2 ci-dessus |
| Voir l'état | `python tools/bandeau.py status` | — |

Le nom `banniere_evenement_1108x277.gif` ne change **jamais**, même si l'image
n'a plus cette taille (c'est un nom d'URL, pas une description). Détails : §4 et §4bis.

### Publier / modifier la signature d'une personne
1. Normaliser : `python tools/normaliser_nominatives.py dossier_recu/ -o nominatives/`
   (source fixe JPEG/PNG → `prenom.jpg` ; animation → `prenom.gif`).
2. **Si le format change** (ex. `.gif` → `.jpg`), **supprimer l'ancien fichier** : le
   Worker sert `.gif` en premier, puis `.jpg`, puis `.png`. L'URL des signatures ne
   change pas (§9).
3. Pousser sur `main`. La signature se met à jour chez tout le monde (~10 min).

### Donner la signature à un collaborateur
- **Gabarits HTML** : `python tools/generer_gabarits.py --worker https://greype-sig.greype.workers.dev -o gabarits/`
  (une ligne « Cordialement, », le bandeau, puis la signature ; aucune hauteur imposée).
- **Copie dans le presse-papiers** : `tools/copier_gabarits_gui.py` → `signatures_greype.exe`
  (fenêtre avec la liste des prénoms, Ctrl+V dans Outlook). Compilation : voir l'en-tête du fichier.
- **Outlook classique (bureau) : à vérifier** — coller du HTML dans l'éditeur de signature
  peut faire **télécharger et stocker localement** les images au lieu de garder le lien ;
  l'interrupteur du bandeau ne marcherait alors pas pour cette signature. Test : s'envoyer un
  mail vers Gmail → *Afficher l'original* → on doit y trouver `greype-sig.greype.workers.dev`
  (pas `cid:` ni un bloc base64). Le nouvel Outlook garde en principe le lien (à vérifier aussi).

---

## 1. Vue d'ensemble

Deux familles d'images, deux régimes différents :

| | Bandeau événement | Signatures nominatives |
|---|---|---|
| Fichier | 1 seul, partagé par tout le monde | 1 par personne |
| Format | largeur 1108, hauteur selon le visuel, GIF (fixe ou animé) | largeur 1108, hauteur selon le visuel (277 ou 462) |
| Change quand ? | À chaque campagne (salon, Noël…) | Rarement (nom, poste, tél.) |
| Qui le fournit | Toi, avec `tools/bandeau.py nouveau` | Marketing, export Canva |
| Nommage | `banniere_evenement_1108x277.gif` (fixe) | `prenom.jpg` (visuel fixe) ou `prenom.gif` (animé) |

**Le principe qui rend tout ça indolore : l'URL ne change jamais.**
Les 30 signatures Outlook contiennent chacune deux `<img src="...">` figés.
Publier un nouveau visuel = remplacer le fichier sous le même nom sur
GitHub. Personne ne rouvre Outlook.

---

## 2. Où sont les fichiers

Dépôt : `github.com/greypefrance-dot/signature`

```
signature/
├── banniere_evenement_1108x277.gif   ← fichier SERVI aux signatures, ne pas renommer
│                                        (= copie du bandeau courant OU de la veille, voir §4bis)
├── bandeau/
│   ├── evenement_courant.gif         ← le bandeau événement en cours (source)
│   ├── veille_1108x1.gif             ← GIF transparent 1 px = bandeau éteint
│   └── extinction.txt                ← date d'extinction automatique (absent = aucune, §4ter)
├── .github/workflows/bandeau.yml     ← tâche GitHub : extinction à la date, bouton on/off
├── nominatives/
│   ├── adrien.jpg                    ← prenom.jpg (visuel fixe) ou prenom.gif (animé)
│   ├── alex.jpg
│   ├── ... (une par personne ; le Worker sert .gif, puis .jpg, puis .png)
├── worker/
│   └── worker.js                     ← Cloudflare Worker : URL stable sans extension (voir §9)
├── tools/
│   ├── generer_gabarits.py           ← régénère les gabarits HTML (voir §9)
│   ├── copier_gabarits_gui.py        ← exe « presse-papiers » pour coller dans Outlook (voir §0)
│   ├── bandeau.py                    ← interrupteur du bandeau (on / off / nouveau)
│   ├── normalise_banniere.py         ← mise au format du visuel (appelé par bandeau.py)
│   └── normaliser_nominatives.py     ← pour le lot de signatures perso
└── input/                             ← boîte aux lettres du workflow (voir §5)
```

## 3. URL utilisées dans les signatures Outlook

**URL actuelles (via le Worker Cloudflare, sans extension — voir §9) :**

```
Bandeau :     https://greype-sig.greype.workers.dev/bandeau
Nominative :  https://greype-sig.greype.workers.dev/n/PRENOM
```

Le Worker va chercher les fichiers sur GitHub :

```
Bandeau :     https://raw.githubusercontent.com/greypefrance-dot/signature/main/banniere_evenement_1108x277.gif
Nominative :  https://raw.githubusercontent.com/greypefrance-dot/signature/main/nominatives/PRENOM.(gif|jpg|png)
```

`raw.githubusercontent.com` fonctionne mais son cache est court (5 min) et
ce n'est pas un hébergement de production. **Si GitHub Pages est activé un
jour** sur le dépôt (Settings → Pages), remplacer le début de l'URL par
`https://greypefrance-dot.github.io/signature/...` — une seule fois, dans le
gabarit de signature, pas dans chaque boîte.

---

## 4. Publier un nouveau bandeau événement (Noël, prochain salon…)

Une seule commande, depuis la branche `main` à jour (`git pull`) :

```bash
python tools/bandeau.py nouveau visuel_noel.png --push
```

Elle accepte GIF, PNG, JPG, WEBP ou MP4 de n'importe quelle taille, met le visuel
à 1108 px de large **sans rien rogner** (la hauteur suit le visuel), le compresse
sous ~2,5 Mo, le publie sous le nom attendu et allume le bandeau. Pour une
animation, la dernière image est placée en tête, car Outlook classique n'affiche
que la première. Il faut `ffmpeg` et `gifsicle`, sauf si le fichier est déjà un GIF
de 1108 px de large (il est alors publié tel quel).

- **Quelle hauteur ?** 277 px (format 4:1) reste le plus discret. Un visuel 2:1 comme
  celui de fin d'année 2026 donne 554 px, soit un bandeau deux fois plus haut.
  `--hauteur 277` impose l'ancien format, avec des bandes blanches si le visuel
  n'est pas en 4:1.
- **Voir avant de publier** : lancer la même commande sans `--push`, ouvrir
  `banniere_evenement_1108x277.gif`, puis `python tools/bandeau.py on --push`.

Ne jamais renommer le fichier servi : ça casserait l'URL dans les
signatures. Attendre ~10 minutes (caches), vérifier
<https://greype-sig.greype.workers.dev/bandeau> en navigation privée, c'est fait.
Après l'événement, éteindre : `python tools/bandeau.py off --push`.

**L'attribut `alt`** dans le HTML de la signature n'est pas mis à jour
automatiquement par ce process — il reste écrit en dur au moment du collage
dans Outlook. Les gabarits livrent `alt=""` (bandeau décoratif) pour ne pas
afficher un message périmé quand le bandeau est éteint. Si on veut un texte
alternatif pour un événement, il faut le saisir à la main dans les 30
signatures : c'est la seule chose que changer le fichier ne fait pas tout seul.

## 4bis. Éteindre / rallumer le bandeau (sans toucher aux postes)

```bash
python tools/bandeau.py status          # allumé ? éteint ?
python tools/bandeau.py off --push      # éteint : le bandeau disparaît des signatures
python tools/bandeau.py on  --push      # rallume le bandeau courant
```

Éteindre = remplacer le contenu du fichier servi par `bandeau/veille_1108x1.gif`
(GIF **transparent de 1 px de haut**, 103 octets). Aucun poste, aucune
signature Outlook n'est à modifier : c'est la même URL.

**Condition pour que ça ne laisse pas de trou : le `<img>` du bandeau dans le
gabarit HTML n'a PAS d'attribut `height`** (seulement `width="1108"` et
`style="…height:auto"`). L'image prend alors la hauteur de ce qu'on sert :
celle du visuel allumé, 1 px éteint. Si on remet un `height="277"`, le bandeau éteint
laissera un vide blanc de 277 px, et un bandeau plus haut sera écrasé.

Délai : ~5 min (cache raw), plus long dans les mails déjà ouverts (proxy Gmail).
Sans `--push`, le fichier est modifié en local et il reste à faire `git push`.

## 4ter. Extinction automatique à une date

```bash
python tools/bandeau.py nouveau visuel.png --eteindre-le 10/01/2027 --push
```

La date est notée dans `bandeau/extinction.txt` (une ligne, `JJ/MM/AAAA`) : on peut
aussi créer, corriger ou supprimer ce fichier directement sur github.com. Chaque matin
vers 6-7 h (heure de Paris, parfois avec du retard), GitHub lance
`.github/workflows/bandeau.yml`, qui éteint le bandeau une fois la date atteinte.
Aucun poste ni aucune personne n'intervient.

- Publier un nouveau bandeau, rallumer ou éteindre efface la date précédente :
  la redonner avec `--eteindre-le` si besoin.
- Un visuel déposé à la main sous le nom du fichier servi n'est jamais éteint
  automatiquement : passer par `bandeau.py nouveau`.
- **Dépôt sans activité pendant 60 jours** : GitHub suspend les tâches planifiées des
  dépôts publics. Avant un nouvel événement, vérifier dans l'onglet *Actions* →
  *Bandeau* que la tâche est active (sinon, bouton *Enable workflow*).

---

## 5. Publier un nouveau lot de signatures nominatives

Le marketing fournit un dossier de GIF Canva, format et poids variables,
noms de fichiers en pagaille (espaces, majuscules, "GIF OK" collé au nom).

**Visuel fixe (JPEG/PNG, sans animation) → fichier `prenom.jpg`, pas `.gif`.**
Un GIF est limité à 256 couleurs : sur un visuel fixe ça dégrade nettement
l'image. Le script sort donc un JPEG 4:4:4 à la qualité la plus haute qui
tient dans le budget (adrien, elysee, rajaa, roxane sont en `.jpg`). L'URL du
gabarit HTML doit alors finir en `.jpg` ; la hauteur (`height`) est affichée
en fin de run. Seuls les visuels animés restent en `.gif`.

```bash
python tools/normaliser_nominatives.py dossier_recu/ -o nominatives/
```

Ce que le script fait automatiquement :

- **Renomme** en `prenom.gif` (minuscule, sans accent, sans espace) à partir
  du premier mot utile du nom de fichier fourni.
- **Force le gabarit** 1108 × 277 pour tout le monde, même si la source
  arrive dans une autre taille.
- **Compresse** (Canva exporte du GIF non optimisé, ~340 Ko → ~150 Ko sans
  perte visible).
- **Sous-échantillonne les frames** si la source en a un nombre excessif
  (ex : un export passé par un site tiers à 150 images) — sinon
  l'agrandissement au gabarit fait exploser le poids pour un gain de
  fluidité invisible sur une signature.
- **Refuse silencieusement rien** : tout ce qui pose problème est listé
  en clair à la fin, sous "A VERIFIER".

### Cas particuliers rencontrés (pour référence)

- **Doublon de prénom** (deux "Nico" par ex.) : le script ajoute un chiffre
  (`nico2.gif`) et le signale. Il ne choisit jamais silencieusement de
  fichier à la place de l'autre — c'est à vérifier à la main si ça arrive.
- **Fichier déjà minuscule en entrée** (image source plus petite que
  1108×277) : l'agrandissement peut dépasser le budget de poids et/ou
  perdre en netteté. Le script publie quand même le résultat (mieux que
  rien) mais le signale en "A VERIFIER" — demander à la personne de
  refournir un export Canva natif plutôt qu'un fichier déjà retouché par
  un outil tiers (type ezgif).

### Après le passage du script

- Contrôler la liste "A VERIFIER" affichée en fin d'exécution.
- Pousser le contenu de `nominatives/` sur GitHub, dans le dossier
  `nominatives/` du dépôt, **en gardant les noms `prenom.gif`**.
- Chaque personne n'a besoin de coller sa signature dans Outlook
  **qu'une seule fois** — l'URL `nominatives/prenom.gif` ne bouge plus
  ensuite, même si son visuel est mis à jour plus tard (nouveau poste,
  nouveau numéro...).

---

## 6. Le mail-type à donner à chaque collaborateur (une seule fois)

Objet du mail : contient un fichier `.html` à ouvrir dans Chrome/Edge,
sélectionner tout (Ctrl+A), copier (Ctrl+C), coller dans Outlook →
Paramètres → Courrier → Composer et répondre → Signature.

Le `<img>` de ce fichier pointe vers `nominatives/PRENOM.gif` — remplacer
PRENOM par le prénom exact utilisé dans le nom de fichier produit à
l'étape 5.

---

## 7. Limites et points de vigilance

- **Bande passante GitHub** : quota souple de 100 Go/mois. À 30 personnes
  et un usage courant de messagerie professionnelle, ça reste large tant
  que le bandeau événement est optimisé (viser < 1 Mo). Un bandeau à
  2+ Mo, multiplié par un fort volume d'envois/ouvertures, peut approcher
  la limite — voir calcul dans l'historique de conversation si besoin de
  refaire le point.
- **CGU GitHub Pages** : l'usage commercial intensif (30 signatures
  d'entreprise) est en zone grise vis-à-vis des conditions d'utilisation
  du service gratuit. Envisager de migrer vers un hébergement propre à
  GREYPE (ex: `greype-france.com/assets/`) si le volume grandit encore —
  ça règle aussi la question de cohérence de domaine (image servie depuis
  le même domaine que l'expéditeur = meilleure délivrabilité).
- **Cache des destinataires** : remplacer un fichier sous le même nom ne
  met pas forcément à jour instantanément chez ceux qui ont déjà ouvert un
  mail avec l'ancienne version (proxy Gmail notamment, qui met en cache
  l'image côté serveur). Sans impact pour une mise à jour "propre" (avant
  tout envoi), mais ne pas compter sur une extinction immédiate et totale
  d'un visuel déjà largement diffusé.
- **Nouvel Outlook et signatures itinérantes** : les signatures sont
  stockées côté serveur (Exchange Online) et non plus en local. Un
  changement fait dans un client peut être écrasé par la synchronisation
  depuis un autre. Sans effet sur ce système (l'image reste distante,
  seule l'URL est collée une fois), mais à garder en tête si un jour une
  signature "revient en arrière" toute seule après une modif manuelle.

---

## 8. Ce qu'il ne faut jamais faire

- Renommer `banniere_evenement_1108x277.gif`.
- Changer la **largeur** (1108 px) sans savoir que ça implique de rouvrir toutes
  les signatures Outlook. La hauteur, elle, est libre.
- Remettre un attribut `height` sur les images des gabarits (voir §4bis).
- Déposer à la main un visuel brut (non redimensionné, trop lourd) : passer par
  `tools/bandeau.py nouveau`.

---

## 9. URL stable, indépendante du format (Cloudflare Worker)

Problème : une URL GitHub contient l'extension (`adrien.gif`). Passer une
image en `.jpg`/`.png` change l'URL → il faut recoller la signature.
Solution gratuite, sans domaine : un **Worker Cloudflare** (`worker/worker.js`,
~50 lignes) qui reçoit `/n/<prenom>` ou `/bandeau`, cherche le fichier sur
GitHub (gif, jpg, png) et le renvoie avec le bon type. Les signatures
pointent vers le Worker : **le format d'une image peut changer sans jamais
toucher aux signatures collées**. L'interrupteur du bandeau (§4bis) continue de
fonctionner tel quel.

```
Bandeau :     https://<worker>.workers.dev/bandeau
Nominative :  https://<worker>.workers.dev/n/PRENOM
```

**État : déployé** sur `https://greype-sig.greype.workers.dev` (compte Cloudflare
gratuit de GREYPE, compte pro depuis le 22/12/2026, sous-domaine `greype`). Testé : `/bandeau`, `/n/adrien` (jpg),
`/n/kinjodemol` (gif). Les gabarits des 18 signatures pointent dessus.
Le code déployé est celui de `worker/worker.js` (à recoller dans l'éditeur
Cloudflare si on le modifie).

**Plusieurs sociétés, un seul Worker.** La table `SOCIETES` de `worker.js` associe un
préfixe d'URL à un dépôt GitHub :

| Société | URL | Dépôt |
|---|---|---|
| GREYPE | `/n/PRENOM`, `/bandeau` | `greypefrance-dot/signature` (celui-ci) |
| LUNIPRIM'S | `/lp/n/PRENOM`, `/lp/bandeau` | `greypefrance-dot/luniprims-signature` |

Ajouter une société = créer son dépôt (copie de `luniprims-signature`), ajouter **une ligne**
dans `SOCIETES`, recoller le code dans Cloudflare. Chaque société a son propre bandeau et
son propre interrupteur (`tools/bandeau.py` dans son dépôt). Gabarits d'une autre société :
`python tools/generer_gabarits.py --worker https://greype-sig.greype.workers.dev --prefixe lp -o gabarits/`.

**Mise en place (une fois, ~10 min, gratuit — plan Free : 100 000 requêtes/jour)**

1. Créer un compte gratuit sur `dash.cloudflare.com` (e-mail + mot de passe).
2. *Workers & Pages* → *Create* → *Create Worker* (« Hello World ») → nom :
   `greype-sig` → *Deploy*.
3. *Edit code* → supprimer le code d'exemple → coller le contenu de
   `worker/worker.js` → *Deploy*.
4. Noter l'adresse du Worker : `https://greype-sig.<ton-sous-domaine>.workers.dev`.
5. Vérifier dans un navigateur : `…/bandeau` et `…/n/adrien` affichent l'image.
6. Générer les gabarits :
   `python tools/generer_gabarits.py --worker https://greype-sig.<…>.workers.dev -o gabarits/`

Les gabarits générés n'ont **aucun attribut `height`** (largeur seule +
`height:auto`) : la hauteur suit l'image, donc un visuel d'un autre ratio ne
demande pas non plus de modifier le gabarit.

**Points de vigilance**
- **Ne jamais changer le sous-domaine `greype`** (*Workers & Pages* → *Subdomain*) :
  toutes les images des signatures seraient coupées aussitôt. S'il faut un jour changer
  de compte : installer d'abord une copie du Worker sur le nouveau compte, renommer le
  sous-domaine de l'ancien, puis reprendre `greype` aussitôt sur le nouveau (environ
  4 min de coupure lors du transfert du 22/12/2026).
- L'adresse `workers.dev` est liée au compte Cloudflare : si le compte est
  supprimé ou suspendu, toutes les signatures cassent. Garder l'accès (mot de
  passe dans le gestionnaire de mots de passe, au moins 2 personnes informées).
- Certains filtres anti-spam / passerelles web classent `workers.dev` avec
  réserve : tester l'arrivée de vraies images chez des destinataires externes
  (Gmail, Outlook, une grande entreprise) avant de généraliser.
- Si un jour le domaine `greype-france.com` devient accessible, remplacer
  `workers.dev` par un sous-domaine GREYPE (une seule fois, dans le générateur).
