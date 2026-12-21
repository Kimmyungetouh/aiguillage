---
name: aiguillage
description: Répartir les étapes d’un développement entre les modèles Codex et régler cette répartition. À utiliser quand l’utilisateur invoque $aiguillage, demande de confier le travail à plusieurs modèles ou veut consulter ou modifier la table d’aiguillage.
---

# Aiguillage

Lis la [table de répartition](repartition.md) à côté de ce fichier. À la racine du dépôt ciblé, superpose les lignes de `.codex/aiguillage.md` si ce fichier existe. Hors dépôt, utilise le dossier de travail ciblé. Les instructions applicables au projet et les limites de la session gardent la priorité.

Avec `$aiguillage config`, passe directement au réglage. Avec `$aiguillage` seul, reprends la tâche en cours ou demande laquelle conduire si la conversation n’en contient aucune. Avec `$aiguillage <tâche>`, conduis la tâche indiquée.

## Choisir qui fait le travail

Annonce en une phrase la difficulté et sa raison. Pour une petite tâche dont la cible et le résultat sont clairs, fais la modification, la vérification et la relecture dans la session principale. Une tâche courante se découpe selon les modèles déjà présents dans le code. Traite comme délicats les morceaux qui touchent aux paiements, aux droits, à la concurrence, aux migrations, à un contrat public ou à un besoin ambigu. Réévalue la difficulté de chaque morceau.

Pour chaque étape déléguée, demande explicitement le modèle et l’effort de sa ligne à l’outil natif `spawn_agent`. Dans Codex, les champs sont `model` et `reasoning_effort`. Lorsque l’outil propose `fork_turns`, choisis `"none"` pour passer ces réglages et fournis un brief autonome. Garde dans la session un morceau qui dépend fortement de la conversation. Tu peux aussi y faire le plan ou la conception quand son modèle et son effort conviennent. Le skill ne change pas les réglages de la session principale.

Le brief donne le résultat attendu, le critère de fin, les fichiers à lire ou à modifier, le code à réutiliser et les règles du projet. L’agent rend ses modifications, ses vérifications et ce qui reste incertain. La session principale attribue tous les morceaux. Lance en parallèle uniquement des travaux indépendants qui touchent des fichiers distincts, dans la limite du réglage et des places disponibles. Si la délégation ou un modèle manque, signale la limite et poursuis dans la session quand la demande le permet. Si l’utilisateur exige un modèle précis, demande son choix avant de le remplacer.

## Conduire les étapes

- Le **plan** découpe le travail, identifie les fichiers, les dépendances, les risques et les critères de fin. Présente avant l’écriture les décisions qui reviennent à l’utilisateur.
- Pour **écrire**, attribue chaque morceau à la ligne courante ou délicate. Une fois la première occurrence d’un motif vérifiée, les répétitions peuvent passer à l’écriture mécanique. La recherche ciblée dans le code dispose de sa propre ligne.
- Pour une **nouvelle interface**, le concepteur fournit le balisage et les styles utilisables pour les écrans et les états concernés, avec les textes et les conventions du projet. Le câblage branche les données, les actions, la navigation et les erreurs en préservant cette maquette. Un état manquant revient au concepteur. Si un écran existant sert déjà de modèle, donne sa référence et passe au câblage. Le contrôle visuel compare le rendu à la maquette dans le navigateur, notamment à largeur de téléphone. Rends au concepteur les écarts visuels et à l’auteur du câblage les défauts de comportement.
- Pour les **tests**, distingue le choix des cas et leur écriture de leur exécution. Vérifie chaque morceau au moment de l’intégrer. L’agent d’exécution rapporte la commande, le bilan et la sortie pertinente de l’échec. La session principale lance elle-même les compilations ou tests que le projet lui réserve.
- Pour la **relecture** d’un morceau délégué ou d’une tâche courante ou délicate, confie le diff à un autre agent que l’auteur. Donne-lui les critères de fin et les règles applicables. Laisse-le former ses conclusions. Vérifie chaque signalement à partir du fichier, de la ligne et du scénario qui échoue. Si la session doit aussi assurer la relecture, indique-le.

Quand une cause d’échec reste inconnue, demande un diagnostic en lecture seule avant une nouvelle écriture. Si le brief ne permet plus de définir un résultat vérifiable, reprends le plan. Après le nombre configuré d’essais infructueux sur le même morceau au même niveau, suis l’ordre de montée indiqué dans la table. Transmets les tentatives et les observations. Au niveau maximal disponible, rends compte du blocage avec la sortie pertinente. Une permission manquante se traite au niveau de la session.

La session principale assemble les résultats, vérifie l’ensemble et prend en charge les actions qui nécessitent l’accord de l’utilisateur. Dans le compte rendu final, donne les résultats des tests et les limites rencontrées. Pour chaque étape effectivement menée, indique qui l’a faite, le modèle et l’effort utilisés lorsqu’ils sont connus, ainsi que les changements de niveau.

## Régler la répartition

- `$aiguillage config` affiche la table et les limites effectives. Marque les lignes issues du projet. Cette consultation se fait en lecture seule, dans la session principale.
- `$aiguillage config écriture courante = gpt-6.2-sol high` modifie cette ligne dans le fichier global `repartition.md` situé à côté de ce skill.
- `$aiguillage config projet agents en parallèle = 2` écrit uniquement la surcharge demandée dans `.codex/aiguillage.md` du projet. Crée ce fichier au besoin. Utilise les mêmes intitulés et le même format de ligne que dans la table globale.

Reconnais les intitulés sans tenir compte de la casse. Avant toute écriture, vérifie l’étape, le modèle et son effort dans l’offre de l’outil de délégation de cette session. Affiche les choix disponibles si une valeur est inconnue et conserve les réglages existants. Les deux limites sont des entiers, au minimum zéro pour les agents simultanés (zéro garde le travail dans la session) et un pour les essais. Préserve les autres lignes et commentaires. Après une modification, affiche la ligne enregistrée et sa portée, puis termine.
