# TIPE — Modélisation de la trajectoire d'une balle à partir de 2 caméras

> Reconstruction de la trajectoire **3D** d'une balle à partir de deux flux vidéo :
> suivi 2D de la balle dans chaque image, étalonnage stéréoscopique des caméras,
> puis triangulation géométrique.

TIPE de CPGE (thème *Jeux, Sport*) — positionnement thématique : **Informatique**
(technologies informatiques), **Sciences industrielles** (traitement du signal),
**Mathématiques** (analyse).

Point de départ : les systèmes d'arbitrage vidéo type *Hawk-Eye*, qui reconstruisent
la trajectoire d'une balle de tennis à partir de plusieurs caméras. L'objectif du TIPE
est d'en reproduire le principe avec deux smartphones et OpenCV.

![Dispositif expérimental](docs/images/dispositif-experimental.jpg)
*Le dispositif : deux téléphones posés sur des repères fixes d'une plaque de MDF, et une balle de ping-pong orange.*

---

## Sommaire

1. [Principe](#1-principe)
2. [Dispositif expérimental](#2-dispositif-expérimental)
3. [Étalonnage des caméras](#3-étalonnage-des-caméras)
4. [Suivi de la balle](#4-suivi-de-la-balle)
5. [Triangulation](#5-triangulation)
6. [Étude des erreurs](#6-étude-des-erreurs)
7. [Organisation du dépôt](#7-organisation-du-dépôt)
8. [Installation et utilisation](#8-installation-et-utilisation)
9. [Limites connues](#9-limites-connues)
10. [Documents et références](#10-documents-et-références)

---

## 1. Principe

Une caméra seule projette l'espace 3D sur un plan : la profondeur est perdue. Avec
**deux** caméras dont on connaît les positions relatives, un même point vu dans les deux
images définit deux droites de l'espace dont l'intersection redonne le point 3D — c'est
la triangulation.

```mermaid
flowchart LR
    subgraph Etalonnage["Étalonnage (une fois)"]
        M["Photos de mire<br/>(damier 8×13 coins)"] --> SC["stereoCalibrate<br/>+ stereoRectify"]
        SC --> P["Matrices de projection<br/>P₁ et P₂"]
    end
    subgraph Suivi["Suivi (pour chaque vidéo)"]
        V["2 vidéos de la balle"] --> T["Détection image par image"]
        T --> UV["Coordonnées pixel<br/>(u,v) dans chaque caméra"]
    end
    P --> TR["triangulatePoints"]
    UV --> TR
    TR --> R["Nuage de points 3D<br/>= trajectoire reconstruite"]
```

Trois briques successives, correspondant aux trois dossiers de `src/` :

| Étape | Question | Code |
|---|---|---|
| **Étalonnage** | Où sont les caméras l'une par rapport à l'autre, et comment déforment-elles l'image ? | `src/calibration/` |
| **Suivi** | Où est la balle, en pixels, dans chaque image ? | `src/tracking/` |
| **Triangulation** | Quel point de l'espace correspond à ces deux points image ? | `src/triangulation/` |

---

## 2. Dispositif expérimental

Deux téléphones tiennent lieu de caméras. Ils sont posés sur des repères tracés sur une
plaque de MDF, ce qui garantit qu'ils restent **exactement au même endroit** entre la
phase d'étalonnage et la phase de mesure — condition indispensable, puisque l'étalonnage
fige la position relative des deux caméras.

| Plaque support | Balle en vol |
|---|---|
| ![Maquette](docs/images/maquette.jpg) | ![Balle](docs/images/dispositif-experimental.jpg) |
| Les deux emplacements (repères adhésifs rouges) et les champs de vue tracés au feutre. | Balle de ping-pong orange, choisie pour son contraste avec le fond. |

Résolution des prises de vue : **4032 × 2268** px.

---

## 3. Étalonnage des caméras

### 3.1 Mire

On affiche un damier plein écran sur un téléphone, ce qui donne une mire plane, rigide
et parfaitement contrastée. Le damier compte 9 × 14 cases, soit **8 × 13 coins
intérieurs**, d'arête **7 mm**.

![Mire](docs/images/mire-echiquier.jpg)

### 3.2 Détection des coins

`acquerir_pts()` parcourt les deux séries de photos en parallèle, détecte les coins avec
`findChessboardCornersSB`, puis les affine au sous-pixel avec `cornerSubPix`. Une paire
d'images n'est retenue que si **les deux** caméras ont vu le damier en entier.

| Caméra 1 | Caméra 2 |
|---|---|
| ![Coins caméra 1](docs/images/detection-coins-cam1.jpg) | ![Coins caméra 2](docs/images/detection-coins-cam2.jpg) |

### 3.3 Calibration stéréo

`calibration()` enchaîne :

1. `calibrateCamera` sur chaque caméra → matrice intrinsèque **K** et coefficients de
   distorsion ;
2. `stereoCalibrate` avec le drapeau `CALIB_FIX_INTRINSIC` (les intrinsèques sont figées,
   seuls la **rotation R** et la **translation T** entre les deux caméras sont cherchées) ;
3. `stereoRectify` → les **matrices de projection P₁ et P₂**, qui sont l'entrée de la
   triangulation ;
4. `initUndistortRectifyMap` → les cartes de rectification, écrites dans `stereoMap.xml`
   (non versionné : ~330 Mo).

L'erreur de reprojection est calculée en fin de fonction et sert d'indicateur de qualité
de l'étalonnage.

### 3.4 Correction de la distorsion

La distorsion est une aberration géométrique qui courbe les droites d'autant plus qu'on
s'éloigne du centre optique. Elle est mesurée en photographiant des lignes droites, puis
corrigée par `cv.undistort` / `cv.remap` à partir des coefficients issus de l'étalonnage.

| Mire de droites | Image corrigée |
|---|---|
| ![Distorsion](docs/images/distorsion-lignes-droites.jpg) | ![Correction](docs/images/correction-distorsion.jpg) |
| Les lignes verticales du panneau permettent de quantifier la déviation. | Damier après correction (`caliResult2.png`). |

Les relevés correspondants sont dans `data/resultats/courbe_distorsion.ods` et
`data/resultats/etude_distorsion.xlsx`.

---

## 4. Suivi de la balle

Trois méthodes ont été implémentées et comparées.

### 4.1 Différence d'images (« méthode delta »)

`src/tracking/tracking_delta.py` — première approche, écrite sans OpenCV : on soustrait
deux images consécutives pixel par pixel et on seuille l'écart. Ce qui a bougé ressort.

| Différence brute | Après nettoyage |
|---|---|
| ![Delta brut](docs/images/detection-delta-brute.jpg) | ![Delta nettoyé](docs/images/detection-delta-nettoyee.jpg) |

Les deux boules de pétanque sont bien détectées (taches noires en bas à gauche), mais
tout le fond — feuillage, textures — génère un bruit considérable. `nettoyer_image()`
tente de ne garder que les groupes de pixels suffisamment gros. La méthode reste
**lente** (boucles Python sur chaque pixel) et **très sensible à l'éclairage** : elle a
été abandonnée au profit des deux suivantes.

### 4.2 Suivi par couleur (*mean shift*)

`src/tracking/tracking_couleur_meanshift.py` — on convertit chaque image en HSV, on
construit un masque binaire dans une plage de teinte donnée, puis on déplace une fenêtre
de suivi de 200 × 200 px avec `cv2.meanShift`. La plage retenue pour la balle de
ping-pong orange est `HSV_bas = (0, 163, 163)`, `HSV_haut = (255, 255, 255)`.

`src/tracking/calibrage_hsv.py` est l'outil qui a servi à trouver ces bornes : il ouvre
la webcam avec six curseurs (H, S, V min/max) et affiche le masque en direct.

Le passage préalable en niveaux de gris / forte luminance fait ressortir la balle du fond :

![Prétraitement](docs/images/pretraitement-niveaux-gris.jpg)

### 4.3 Transformée de Hough

`src/tracking/tracking_hough.py` et `src/tracking/tracking_hough_coords.py` — méthode
finalement retenue : passage en niveaux de gris, flou gaussien 17 × 17, puis
`cv.HoughCircles`, qui cherche directement des **cercles**. Quand plusieurs cercles sont
détectés, on garde celui **le plus proche de la position précédente**, ce qui assure la
continuité du suivi.

![Suivi par transformée de Hough](docs/images/tracking-hough.jpg)
*Trace verte : positions successives du centre détecté. Cercle magenta : détection sur l'image courante.*

Cette méthode est plus robuste que le suivi par couleur (elle ne dépend pas de
l'éclairage), mais elle exige de régler `minRadius` / `maxRadius` en fonction de la
taille apparente de la balle : `75–400` px pour une balle proche, `20–80` px pour une
balle vue de loin.

---

## 5. Triangulation

Les deux séries de coordonnées pixel sont appariées image par image
(`verifier_taille_listes` tronque les deux listes à la longueur commune), converties en
tableau `numpy`, puis passées à `cv.triangulatePoints(P₁, P₂, pts₁, pts₂)` qui renvoie
des coordonnées **homogènes** 4D, à diviser par leur quatrième composante pour obtenir
les points 3D.

![Trajectoires 2D](docs/images/trajectoires-2d.png)
*Les 123 positions appariées d'un lancer, telles que suivies dans chacune des deux caméras. Ce sont ces deux courbes qui alimentent la triangulation. La couleur code le temps ; l'axe v est inversé car l'origine pixel est en haut à gauche.*

`src/triangulation/courbe_3d.py` trace le nuage de points reconstruit avec
`matplotlib` (projection `3d`).

---

## 6. Étude des erreurs

Trois sources d'erreur ont été quantifiées :

| Source | Méthode de mesure | Fichier de relevés |
|---|---|---|
| **Distorsion optique** | Photographie de droites, mesure de la déviation en fonction de la distance au centre. | `data/resultats/courbe_distorsion.ods` |
| **Incertitude de détection** | Détection répétée d'un **même point fixe** sur ~120 images : la dispersion des coordonnées donne le bruit de mesure, en pixels. | `data/resultats/incertitudes_detection.ods` |
| **Incertitude de la transformée de Hough** | Dispersion du centre et du rayon détectés par `HoughCircles`. | `data/resultats/incertitudes_hough.xlsx` |

S'y ajoute l'erreur de reprojection de l'étalonnage, affichée par
`calibration_stereo.py`.

---

## 7. Organisation du dépôt

```
TIPE-Triangulation/
├── src/
│   ├── calibration/
│   │   ├── calibration_stereo.py        # étalonnage stéréo + triangulation (campagne 1)
│   │   ├── calibration_stereo_juin.py   # même chaîne, campagne de juin
│   │   ├── stereovision.py              # rectification en direct sur 2 webcams
│   │   └── rognage.py                   # rognage par lot des photos de mire (brouillon)
│   ├── tracking/
│   │   ├── tracking_hough.py            # HoughCircles, balle proche (r = 75–400 px)
│   │   ├── tracking_hough_coords.py     # HoughCircles + export des coordonnées (r = 20–80 px)
│   │   ├── tracking_couleur_meanshift.py# masque HSV + cv2.meanShift
│   │   ├── calibrage_hsv.py             # curseurs pour régler les bornes HSV
│   │   ├── tracking_delta.py            # différence d'images, sans OpenCV
│   │   └── test_delta.py                # essai de nettoyage du résultat delta
│   ├── triangulation/
│   │   └── courbe_3d.py                 # tracé du nuage de points 3D
│   └── outils/
│       ├── video_to_images.py           # découpe une vidéo en images
│       └── compression_image.py         # redimensionnement / compression (essais)
├── data/
│   ├── README.md                        # ce qui est versionné et ce qui ne l'est pas
│   ├── mire/echiquier.jpg
│   └── resultats/                       # relevés et études d'incertitude
├── docs/
│   ├── MCOT.pdf                         # mise en cohérence des objectifs du TIPE
│   ├── presentation-orale.pdf           # diaporama de la présentation
│   ├── carte-mentale.drawio
│   └── images/                          # figures de ce README
├── requirements.txt
└── README.md
```

---

## 8. Installation et utilisation

```bash
git clone https://github.com/Maceo-Narbonnet/TIPE-Triangulation.git
cd TIPE-Triangulation
python -m venv .venv && .venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

Les scripts sont des programmes linéaires (écrits sous Spyder) : ils s'exécutent
directement et **les chemins de fichiers y sont écrits en dur**. Avant chaque
exécution, éditer les chemins en tête de la section « Programme principal ».

**1 — Relever les coordonnées 2D dans chaque vidéo**

```bash
python src/tracking/tracking_hough_coords.py
```

Affiche la vidéo annotée et imprime les listes `x` et `y` en fin d'exécution
(`q` pour interrompre).

**2 — Étalonner et trianguler**

```bash
python src/calibration/calibration_stereo.py
```

Le script attend deux dossiers de photos de mire, calcule P₁ et P₂, écrit
`stereoMap.xml`, puis triangule les coordonnées collectées à l'étape 1 — qu'il faut
recopier dans l'appel à `verifier_taille_listes()`. Il affiche enfin le nuage de
points 3D.

**Utilitaires**

```bash
python src/tracking/calibrage_hsv.py       # régler une plage HSV à la webcam
python src/outils/video_to_images.py       # découper une vidéo en images
python src/calibration/stereovision.py     # afficher 2 webcams rectifiées en direct
```

---

## 9. Limites connues

Ce dépôt est l'archive du code tel qu'il a servi pendant le TIPE. Les points suivants
sont connus et assumés :

- **Chemins absolus en dur** : les scripts contiennent des chemins du type
  `C:/Users/maceo/...` ou `D:/PrépaTSI/...` qui ne sont plus valides. Il faut les adapter.
- **Coordonnées recopiées à la main** : la chaîne suivi → triangulation n'est pas
  automatisée. Les listes produites par le tracking sont collées manuellement dans les
  scripts d'étalonnage.
- **Pas de fonction `main()` ni d'arguments de ligne de commande** : tout est exécuté au
  chargement du module.
- **`rognage.py` est un brouillon non fonctionnel** (appel à `glob.glob` mal formé,
  `cv.imwrite` sans image). Il est conservé pour la trace du travail.
- **Synchronisation des caméras** : les deux téléphones sont lancés à la main, sans
  synchronisation matérielle. C'est la principale limite physique du montage.
- **Appariement des photos de mire** par `zip` sur deux `glob` triés : il faut que les
  deux dossiers contiennent le même nombre de photos, dans le même ordre.

---

## 10. Documents et références

### Documents du TIPE

- [`docs/MCOT.pdf`](docs/MCOT.pdf) — mise en cohérence des objectifs du TIPE :
  problématique, positionnement thématique, bibliographie commentée.
- [`docs/presentation-orale.pdf`](docs/presentation-orale.pdf) — diaporama de soutenance.
- [`docs/carte-mentale.drawio`](docs/carte-mentale.drawio) — carte mentale du projet
  (à ouvrir avec [draw.io](https://app.diagrams.net)).

### Références principales

1. O. Faugeras, *Three-dimensional computer vision: a geometric viewpoint*, MIT Press, 1993.
2. R. I. Hartley et P. Sturm, *Triangulation*, ARPA Image Understanding Workshop, 1994.
3. H. C. Longuet-Higgins, *A computer algorithm for reconstructing a scene from two projections*, Nature 293.
4. A. Shashua, *Projective depth: a geometric invariant for 3D reconstruction from two perspective/orthographic views*, Springer-Verlag, 1994.
5. W. H. Press et al., *Numerical Recipes: The Art of Scientific Computing*, 3ᵉ éd.
6. [Documentation OpenCV — Camera Calibration and 3D Reconstruction](https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html)

La bibliographie complète et commentée figure dans [`docs/MCOT.pdf`](docs/MCOT.pdf).

---

## Auteurs

TIPE de groupe réalisé par **Macéo Narbonnet**, **Mathis Carraz** et **Luka Milosevic**.
Ce dépôt rassemble la partie logicielle du projet.
