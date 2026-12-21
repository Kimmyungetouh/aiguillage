# Répartition des modèles

Table lue par le skill `aiguillage` à chaque lancement. Elle se modifie à la main ou par `/aiguillage config <changement>`.

Modèles, du moins cher au plus fort : `haiku`, `sonnet`, `opus`, `fable`. Efforts, du plus bas au plus haut : `low`, `medium`, `high`, `xhigh`, `max`. Ce sont les valeurs acceptées, et l'ordre dans lequel monte un morceau en échec.

Le mode (`low`, `medium`, `high`) choisit la colonne. Ce n'est pas l'effort : chaque case donne un modèle puis un effort.

- Mode par défaut : medium
- Journal : on

| Étape | low | medium | high | Pour quoi |
|---|---|---|---|---|
| Plan | sonnet high | opus high | fable high | Découper, ordonner, repérer les risques et les morceaux délicats |
| Écriture délicate | opus medium | opus high | fable high | Argent, sécurité, concurrence, données, interface publique, besoin flou |
| Écriture courante | haiku high | sonnet medium | sonnet high | Le reste du code, quand le plan est clair |
| Écriture mécanique | haiku medium | haiku medium | haiku medium | Motif répété dont la première occurrence est validée |
| Interface : conception | sonnet high | opus high | fable high | Maquette réelle : feuille de style et balisage de chaque écran et de chaque état |
| Interface : câblage | haiku high | sonnet medium | sonnet high | Brancher la maquette : état, appels, navigation, chargement, erreurs |
| Interface : contrôle visuel | sonnet medium | sonnet high | opus high | Ouvrir dans le navigateur à largeur de téléphone et relever les écarts avec la maquette |
| Tests : écriture | sonnet medium | sonnet medium | sonnet high | Choisir quoi tester et les cas limites |
| Tests : exécution | haiku medium | haiku medium | haiku medium | Lancer, compter, rapporter les échecs sans corriger |
| Recherche dans le code | haiku low | haiku low | haiku low | Trouver où se trouve quelque chose |
| Relecture | sonnet high | opus high | fable high | Chercher les défauts dans le diff, sans connaître les conclusions de l'auteur |
| Diagnostic | opus high | fable high | fable high | Trouver la cause d'un échec qui résiste, sans modifier |

## Autres réglages

| Réglage | low | medium | high |
|---|---|---|---|
| Session conseillée | sonnet | opus | fable |
| Relecture : moment | à la fin, sur tout le diff | à la fin, sur tout le diff | chaque morceau délicat dès qu'il est écrit, puis tout le diff à la fin |
| Agents en parallèle | 2 | 3 | 4 |
| Essais avant de monter | 2 | 2 | 2 |
| Plafond de montée | opus high | fable high | fable xhigh |

## Repères de prix

Tarifs API relevés le 2026-11-03, par million de jetons (entrée / sortie). À revérifier avant de régler la table dessus.

| Modèle | Prix | Rapport à haiku |
|---|---|---|
| haiku | 0,10 $ / 0,50 $ | 1 |
| sonnet | 2 $ / 10 $ | 20 |
| opus | 4 $ / 20 $ | 40 |
| fable | 8 $ / 40 $ | 80 |

Ce que ces rapports disent pour régler la table :

- De sonnet à opus, puis d'opus à fable, le prix double seulement. Un essai raté au niveau du dessous coûte donc plus que l'écart : pour un morceau délicat, mieux vaut le bon modèle du premier coup.
- Haiku coûte vingt fois moins que sonnet. Tout ce qui est lecture, recherche, exécution et répétition lui revient, et baisser son effort n'économise presque rien.
- L'effort pèse autant que le modèle sur la dépense. `high` suffit presque partout ; `xhigh` et `max` ne se justifient que sur un morceau qui a déjà résisté.
