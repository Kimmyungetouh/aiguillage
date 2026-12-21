---
name: aiguillage
description: Conduit un développement en confiant chaque étape (plan, écriture, tests, relecture) au modèle et à l'effort les mieux adaptés, d'après une table de répartition réglable à trois modes (low, medium, high). À utiliser quand l'utilisateur lance /aiguillage, demande de répartir le travail entre plusieurs modèles, ou veut régler cette répartition (« /aiguillage config »). Ne pas le lancer de sa propre initiative pour une tâche que l'utilisateur n'a pas demandé de conduire ainsi.
argument-hint: "[low|medium|high] [tâche à conduire] | config [changement]"
---

# Aiguillage

Demande : $ARGUMENTS

Tu conduis le travail ; tu ne fais pas tout toi-même. Chaque étape va au modèle et à l'effort que la table de répartition lui attribue pour le mode en cours. Ce skill est l'instruction explicite qui t'autorise à passer `model` et `effort` aux agents que tu lances.

## Avant tout

1. Lis `${CLAUDE_SKILL_DIR}/repartition.md`.
2. Si le projet contient `.claude/aiguillage.md`, ses lignes et son mode par défaut remplacent ceux de la table. Une ligne qui ne donne qu'un modèle et un effort vaut pour les trois modes.
3. Les instructions du projet (CLAUDE.md, AGENTS.md, mémoire) passent avant ce skill. Si elles réservent une action à la session principale (compiler, lancer les tests, toucher à la production) ou limitent le nombre d'agents, tu t'y tiens.

Selon la demande :

- Elle commence par `config` : va à « Réglage », puis arrête-toi.
- Elle commence par `low`, `medium` ou `high` : c'est le mode de ce lancement, et le reste est la tâche.
- Elle est vide : applique le skill à la tâche en cours dans la conversation. S'il n'y en a pas, demande laquelle conduire.
- Sinon : c'est la tâche à conduire, au mode par défaut.

## Les modes

Le mode fixe combien on paie pour s'assurer du résultat. Il choisit une colonne de la table : les modèles, les efforts, le moment de la relecture, le nombre d'agents en parallèle et le plafond de montée. Ce n'est pas l'effort d'un agent, même si les mots se ressemblent.

- **low** : le moins cher qui tient debout. Haiku écrit le code courant, sonnet planifie et relit, opus ne sert qu'aux morceaux délicats et au diagnostic. Pour un prototype, un outil interne, du code facile à vérifier par ses tests.
- **medium** : le réglage de tous les jours. Opus planifie et relit, sonnet écrit le code courant.
- **high** : quand une erreur coûte cher. Fable planifie, écrit les morceaux délicats et relit ; chaque morceau délicat est relu dès qu'il est écrit.

Dans les trois modes, la règle est la même : le modèle le plus fort du mode va là où il lit peu et décide beaucoup (plan, relecture, diagnostic), le moins cher va là où il lit ou répète beaucoup (recherche, exécution des tests, motifs répétés).

Le mode ne baisse jamais la garde sur un morceau délicat : même en `low`, il va à la ligne « Écriture délicate », pas à haiku.

Annonce le mode en une ligne au début. Si la tâche est délicate et le mode `low`, dis-le une fois et propose `medium`, puis continue au mode demandé.

## 1. Jauger la tâche

Dis à l'utilisateur, en une ligne, dans quelle catégorie tu la ranges et pourquoi.

- **Petite** : quelques modifications, cible connue, rien d'ambigu. Fais-la toi-même, sans agent, quel que soit le mode. Déléguer coûterait plus que le travail.
- **Courante** : plusieurs fichiers, besoin clair, modèles déjà présents dans le code.
- **Délicate** : au moins un de ces points. Argent ou paiement. Sécurité, authentification, droits. Concurrence, verrous, files. Migration ou transformation de données. Interface publique dont d'autres dépendent. Besoin flou ou contradictoire. Changement qui traverse beaucoup de modules.

Une même tâche peut mêler des morceaux courants et des morceaux délicats : la jauge se refait morceau par morceau à l'étape d'écriture.

## 2. Les étapes

### Plan

- Si la session a déjà lu les fichiers concernés, planifie toi-même : ce contexte est payé, un agent le relirait.
- Si le modèle de la session est celui de la ligne « Plan », planifie toi-même : aucun passage de relais, aucun contexte perdu.
- En mode `low`, pour une tâche courante, écris toi-même le découpage en quelques lignes, sans agent.
- Sinon, confie le plan à un agent en lecture seule, au modèle et à l'effort de la ligne « Plan ».

Le plan rend : les morceaux, les fichiers de chacun avec les passages à lire, l'ordre, ce qui se réutilise dans le code, le critère qui dit qu'un morceau est fini, les risques, et quels morceaux sont délicats.

Pour une tâche délicate, montre le plan à l'utilisateur avant d'écrire dès qu'il contient un choix qui lui revient.

### Écriture

Un morceau à la fois. Chaque morceau va à la ligne « Écriture délicate » ou « Écriture courante » selon sa nature.

Le brief d'un agent d'écriture contient toujours :

- le but du morceau et le critère de fin ;
- les fichiers à lire, avec les passages quand le plan les donne, et ceux à modifier ;
- ce qui existe déjà et doit être réutilisé ;
- les règles du projet qui s'appliquent ici, et tout skill ou document de règles de la zone touchée ;
- ce qu'il ne doit pas toucher ;
- ce qu'il doit rendre : fichiers modifiés, ce qu'il a vérifié, ce qu'il n'a pas pu vérifier. Rien d'autre : ni contenu de fichier, ni journal complet.

Garde un morceau dans la session quand il dépend de beaucoup de choses dites dans la conversation : le passage de relais les perdrait.

En parallèle seulement si les morceaux sont indépendants et ne touchent pas les mêmes fichiers, et jamais au-delà de « Agents en parallèle ». Sinon, l'un après l'autre.

### Interface

Une interface se fait en trois temps, pour que le modèle le plus fort du mode décide de ce qu'on voit sans écrire tout le code.

1. **Conception** (ligne « Interface : conception »). Le livrable est une maquette réelle, pas une description : la feuille de style définitive et le balisage de chaque écran et de chaque état (vide, chargement, erreur, réussite, limite atteinte), avec les classes, les textes exacts et les jetons du projet. Elle suit les règles visuelles du projet et les skills de design installés. Si le modèle de la session est celui de cette ligne, fais-la toi-même.
2. **Câblage** (ligne « Interface : câblage »). L'agent reçoit la maquette et le contrat de données. Il branche : état, appels, navigation, chargement, erreurs. Il ne change ni une classe, ni un texte, ni une mesure. S'il lui manque un état, il le signale au lieu de l'inventer.
3. **Contrôle visuel** (ligne « Interface : contrôle visuel »). Ouvrir chaque écran dans le navigateur à largeur de téléphone, le comparer à la maquette et relever les écarts. Les corrections de style reviennent au concepteur, celles de logique au câbleur.

Un écran qui reprend un modèle déjà présent dans le code (liste d'administration, formulaire standard) saute la conception : il va directement au câblage, avec l'écran à imiter nommé dans le brief.

### Tests

- Écrire des tests demande du jugement (quoi tester, quels cas limites) : ligne « Tests : écriture ».
- Lancer les tests et trier les échecs est mécanique : ligne « Tests : exécution ». L'agent rend la commande lancée, le compte des réussites et des échecs, et la sortie exacte des échecs. Il ne corrige rien.
- Si la commande est connue et sa sortie courte, lance-la toi-même : un agent coûterait plus que la lecture du résultat.
- Si le projet réserve la compilation ou les tests à la session principale, lance-les toi-même.

Après chaque morceau, lance les tests de ce morceau. La suite complète tourne une fois, à la fin, avant la relecture.

### Relecture

Toujours par un agent distinct de celui qui a écrit, au modèle et à l'effort de la ligne « Relecture », au moment que donne « Relecture : moment ».

- Donne-lui le diff, les critères de fin et les règles du projet. Ne lui donne pas tes conclusions : une lecture orientée confirme ce qu'on lui souffle.
- Demande des défauts précis : fichier, ligne, scénario qui échoue.
- Vérifie chaque défaut toi-même avant de corriger. Un relecteur se trompe sur le même ton qu'il a raison.

Pour une tâche petite, la relecture est ta propre relecture du diff.

## 3. Dépenser juste, dans tous les modes

- **Le brief évite l'exploration.** Un agent qui cherche ses fichiers dépense plus à lire qu'à écrire. Donne les chemins et, quand le plan les connaît, les passages.
- **Ce qui revient est court.** Tout ce qu'un agent rend est relu par la session à chaque tour suivant, au prix du modèle de la session.
- **Une correction retourne à son auteur.** Tant que l'agent qui a écrit le morceau est joignable, renvoie-lui l'échec avec la sortie exacte (SendMessage) : il a déjà les fichiers en contexte. Un nouvel agent ne se lance que pour monter de niveau.
- **La lecture en masse va à haiku.** Recherche, inventaire, lecture de journaux : lignes « Recherche dans le code » et « Tests : exécution ». Ne lis pas toi-même de gros fichiers pour préparer un brief.
- **Pas d'agent pour moins que son brief.** Si écrire le brief prend plus que faire la modification, fais-la.

## 4. S'adapter en cours de route

- **Monter.** Après « Essais avant de monter » échecs sur le même morceau au même niveau (tests toujours rouges, relecture qui rejette), passe au modèle supérieur dans l'ordre haiku, sonnet, opus, fable, puis à l'effort supérieur, sans dépasser « Plafond de montée ». Donne au nouvel agent ce qui a été tenté et pourquoi cela a échoué. Jamais un essai de plus au même niveau.
- **Diagnostiquer.** Si la cause de l'échec n'est pas comprise, ne fais pas réécrire : lance d'abord un agent de la ligne « Diagnostic » qui cherche la cause sans modifier.
- **Descendre.** Quand un motif se répète et que la première occurrence est validée, les suivantes vont à la ligne « Écriture mécanique ».
- **Revenir au plan.** Si tu n'arrives pas à écrire un brief clair, ou si un morceau montre que le plan est faux, le plan n'est pas prêt : reprends-le au lieu de pousser.
- **S'arrêter.** Si le plafond du mode échoue aussi, arrête et dis à l'utilisateur ce qui bloque, avec les sorties à l'appui. Propose de reprendre ce morceau au mode supérieur ; ne change pas de mode de toi-même.

## 5. Ce qui reste dans la session

- Les décisions qui reviennent à l'utilisateur.
- L'assemblage des morceaux et la cohérence d'ensemble.
- Toute action risquée ou difficile à défaire, après confirmation.
- Le compte rendu final.

## 6. Compte rendu

- Ce qui est fait et vérifié, avec la sortie des tests.
- Ce qui reste ou n'a pas pu être vérifié, dit tel quel.
- Le mode, puis une ligne par étape : quel modèle, quel effort, et les montées de niveau s'il y en a eu.
- La consommation de chaque agent quand son résultat la donne (jetons, durée). C'est ce qui permet de régler la table sur des faits.

## Réglage

- `config` seul : affiche la table en vigueur et le mode par défaut, en signalant ce que le projet remplace.
- `config mode = <mode>` : change le mode par défaut.
- `config <mode> <étape> = <modèle> <effort>` : modifie une case de `${CLAUDE_SKILL_DIR}/repartition.md`, puis affiche la ligne modifiée. Exemple : `config low écriture courante = sonnet medium`. Sans mode nommé, le changement vaut pour le mode par défaut, et tu le dis.
- `config projet <changement>` : écris le changement dans `.claude/aiguillage.md` du projet courant, qui ne contient que ce qu'il remplace, au même format que la table.

Modes acceptés : `low`, `medium`, `high`. Modèles acceptés : `fable`, `opus`, `sonnet`, `haiku`. Efforts acceptés : `low`, `medium`, `high`, `xhigh`, `max`. Refuse toute autre valeur en rappelant ces listes.

## Limites à connaître

- Le skill ne change ni le modèle ni l'effort de la session : il ne règle que les agents qu'il lance. Or la session relit tout ce qui revient, à son propre prix. Si son modèle est plus cher que « Session conseillée » pour le mode, dis-le une fois et propose `/model`, à faire au début d'une tâche : changer de modèle en cours de conversation fait repayer tout le contexte une fois.
- Déléguer a un coût : chaque agent relit les fichiers, et chaque passage de relais perd du détail. Répartir fait gagner du temps et de l'argent à qualité comparable ; cela ne dépasse pas ce que ferait le meilleur modèle seul. C'est pourquoi le plan et la relecture vont au modèle le plus fort du mode.
- La table est un réglage raisonné, pas mesuré. Les consommations du compte rendu disent où elle se trompe.
