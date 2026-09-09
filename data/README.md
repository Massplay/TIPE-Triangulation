# Données

Ce dossier ne contient que les fichiers légers. **Les vidéos et les photos d'étalonnage
ne sont pas versionnées** : la campagne complète représente plus de 500 Mo de vidéos,
plusieurs milliers de photos de mire, et une carte de rectification `stereoMap.xml`
de ~330 Mo — largement au-delà de ce que GitHub accepte.

## Contenu versionné

| Chemin | Description |
|---|---|
| `mire/echiquier.jpg` | Mire d'étalonnage : damier 9 × 14 cases, soit **8 × 13 coins intérieurs**. Affichée plein écran sur un téléphone lors des prises de vue. |
| `resultats/coordonnees_tracking.ods` | Coordonnées 2D relevées par les scripts de suivi, et courbes associées. |
| `resultats/incertitudes_hough.xlsx` | Dispersion des centres détectés par la transformée de Hough. |
| `resultats/incertitudes_detection.ods` | Relevés répétés d'un même point fixe sur ~120 images, pour estimer l'incertitude de détection en pixels. |
| `resultats/courbe_distorsion.ods` | Mesure de la déviation des droites en fonction de la distance au centre optique. |
| `resultats/etude_distorsion.xlsx` | Même étude, feuille de calcul complémentaire. |

## Arborescence attendue par les scripts

Les scripts d'étalonnage attendent deux dossiers de photos de mire, une série par caméra,
prises **simultanément** et dans le même ordre (`glob` apparie les fichiers par tri
alphabétique, via `zip`) :

```
DATA/
├── CamGauche/     # photos de la mire, caméra 1
│   ├── IMG_001.jpg
│   └── ...
└── CamDroite/     # mêmes prises de vue, caméra 2
    ├── IMG_001.jpg
    └── ...
```

Les scripts de suivi attendent simplement le chemin d'un fichier vidéo `.mp4`.

> ⚠️ Ces chemins sont **écrits en dur** dans les scripts (voir « Limites connues »
> dans le [README principal](../README.md)). Il faut les adapter avant toute exécution.
