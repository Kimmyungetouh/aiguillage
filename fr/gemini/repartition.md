# Répartition des modèles

Table lue par le skill `aiguillage` à chaque lancement. Elle se modifie à la main ou par `/aiguillage config <changement>`.

Modèles (`Model` de `invoke_subagent`), du moins cher au plus fort : `flash_lite`, `flash`, `pro`. `inherit` est accepté aussi. Ce sont les valeurs acceptées, et l'ordre dans lequel monte un morceau en échec.

Le mode (`low`, `medium`, `high`) choisit la colonne.

- Mode par défaut : medium
- Journal : on

| Étape | low | medium | high | Type | Pour quoi |
|---|---|---|---|---|---|
| Plan | flash | pro | pro | `research` | Découper, ordonner, repérer les risques et les morceaux délicats |
| Écriture délicate | pro | pro | pro | `self` | Argent, sécurité, concurrence, données, interface publique, besoin flou |
| Écriture courante | flash_lite | flash | flash | `self` | Le reste du code, quand le plan est clair |
| Écriture mécanique | flash_lite | flash_lite | flash_lite | `self` | Motif répété dont la première occurrence est validée |
| Interface : conception | flash | pro | pro | `self` | Maquette réelle : feuille de style et balisage de chaque écran et de chaque état |
| Interface : câblage | flash_lite | flash | flash | `self` | Brancher la maquette : état, appels, navigation, chargement, erreurs |
| Interface : contrôle visuel | flash | flash | pro | `self` | Ouvrir dans le navigateur à largeur de téléphone et relever les écarts avec la maquette |
| Tests : écriture | flash | flash | flash | `self` | Choisir quoi tester et les cas limites |
| Tests : exécution | flash_lite | flash_lite | flash_lite | `self` | Lancer, compter, rapporter les échecs sans corriger |
| Recherche dans le code | flash_lite | flash_lite | flash_lite | `research` | Trouver où se trouve quelque chose |
| Relecture | flash | pro | pro | `research` | Chercher les défauts dans le diff, sans connaître les conclusions de l'auteur |
| Diagnostic | pro | pro | pro | `research` | Trouver la cause d'un échec qui résiste, sans modifier |

## Autres réglages

| Réglage | low | medium | high |
|---|---|---|---|
| Session conseillée | flash | pro | pro |
| Relecture : moment | à la fin, sur tout le diff | à la fin, sur tout le diff | chaque morceau délicat dès qu'il est écrit, puis tout le diff à la fin |
| Agents en parallèle | 2 | 3 | 4 |
| Essais avant de monter | 2 | 2 | 2 |
| Plafond de montée | pro | pro | pro |
