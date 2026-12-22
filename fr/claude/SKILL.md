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

Le mode fixe combien on paie pour s'assurer du résultat. Il choisit une colonne de la table : les modèles, les efforts, le moment de la relecture, le nombre d'agents en parallèle et le plafond de montée. Ce n'est pas l'effort d'un agent, même si les mots se ressemblent. La table dit quels modèles ; les descriptions ci-dessous disent seulement à quoi sert chaque mode.

- **low** : le moins cher qui tient debout. Le modèle le moins cher écrit le code courant, un modèle intermédiaire planifie et relit, un modèle fort ne sert qu'aux morceaux délicats et au diagnostic. Pour un prototype, un outil interne, du code facile à vérifier par ses tests.
- **medium** : le réglage de tous les jours. Un modèle fort planifie et relit, un modèle intermédiaire écrit le code courant.
- **high** : quand une erreur coûte cher. Le modèle le plus fort planifie, écrit les morceaux délicats et relit ; chaque morceau délicat est relu dès qu'il est écrit.

Dans les trois modes, la règle est la même : le modèle le plus fort du mode va là où il lit peu et décide beaucoup (plan, relecture, diagnostic), le moins cher va là où il lit ou répète beaucoup (recherche, exécution des tests, motifs répétés).

Le mode ne baisse jamais la garde sur un morceau délicat : même en `low`, il va à la ligne « Écriture délicate », pas au modèle le moins cher.

Annonce le mode en une ligne au début. Si la tâche est délicate et le mode `low`, dis-le une fois et propose `medium`, puis continue au mode demandé.

## 1. Jauger la tâche

Dis à l'utilisateur, en une ligne, dans quelle catégorie tu la ranges et pourquoi.

- **Petite** : quelques modifications, cible connue, rien d'ambigu, et aucun point de la liste délicate. Fais-la toi-même, sans agent, quel que soit le mode. Déléguer coûterait plus que le travail.
- **Courante** : plusieurs fichiers, besoin clair, modèles déjà présents dans le code.
- **Délicate** : au moins un de ces points. Argent ou paiement. Sécurité, authentification, droits. Concurrence, verrous, files. Migration ou transformation de données. Interface publique dont d'autres dépendent. Besoin flou ou contradictoire. Changement qui traverse beaucoup de modules. Un seul point suffit, même pour une ligne modifiée : délicate l'emporte sur petite. Tu peux écrire toi-même un changement aussi court, avec ses tests, si ton modèle n'est pas plus faible que celui de la ligne « Écriture délicate », mais un autre agent le relit toujours.

Une même tâche peut mêler des morceaux courants et des morceaux délicats : la jauge se refait morceau par morceau à l'étape d'écriture.

## 2. Les étapes

Commence la description de chaque agent que tu lances par le nom de sa ligne dans la table, puis deux-points et quelques mots sur le morceau (`Écriture courante : export CSV`). Les transcripts gardent cette description : c'est elle qui permet ensuite de mesurer la consommation étape par étape.

### Plan

- Si la session a déjà lu les fichiers concernés, planifie toi-même : ce contexte est payé, un agent le relirait.
- Si le modèle de la session est celui de la ligne « Plan », planifie toi-même : aucun passage de relais, aucun contexte perdu.
- En mode `low`, pour une tâche courante, écris toi-même le découpage en quelques lignes, sans agent.
- Sinon, confie le plan à un agent en lecture seule, au modèle et à l'effort de la ligne « Plan ».

Celui qui planifie ne cherche pas les fichiers. Quand les fichiers concernés ne sont pas connus et que les trouver demande de lire large, lance d'abord un agent de la ligne « Recherche dans le code » : il rend les chemins et les passages qui comptent (fichier, lignes, une ligne sur ce qui s'y trouve), jamais le contenu. Le plan se construit sur ces passages, et le planificateur ne lit au-delà que ce vers quoi un passage renvoie.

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
- la règle sur les secrets : un mot de passe, une clé ou un jeton se nomme (variable, fichier, ligne), et sa valeur n'est jamais recopiée, ni dans le code ni dans ce qu'il rend ;
- la commande qui vérifie le morceau (ses tests, la vérification des types, le lint) : il la lance et la fait passer avant de rendre, sauf si le projet la réserve à la session principale ;
- les tests écrits avant le morceau, quand il y en a : il les fait passer sans les modifier, et si l'un d'eux lui semble faux il le dit au lieu de le changer ;
- ce qu'il doit rendre : fichiers modifiés, ce qu'il a vérifié et avec quel résultat, ce qu'il n'a pas pu vérifier, et la sortie exacte de ce qui échoue encore. Rien d'autre : ni contenu de fichier, ni journal complet.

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
- Les tests passent avant le morceau quand le critère de fin peut s'écrire en tests : toujours pour un morceau délicat, et pour un morceau courant dont le comportement se teste dans un projet qui a déjà des tests de ce genre. Ils s'écrivent d'après le plan, et ils doivent échouer parce que le morceau manque, pas pour une autre raison. Un modèle moins cher peut alors écrire le morceau : il se corrige sur les tests au lieu d'attendre la relecture.
- L'auteur d'un morceau lance les tests de ce morceau et les fait passer avant de rendre. S'ils sont encore rouges après ses corrections, il rend la sortie exacte au lieu d'insister.
- Lancer la suite complète et trier les échecs est mécanique : ligne « Tests : exécution ». L'agent rend la commande lancée, le compte des réussites et des échecs, et la sortie exacte des échecs. Il ne corrige rien.
- Si la commande est connue et sa sortie courte, lance-la toi-même : un agent coûterait plus que la lecture du résultat.
- Si le projet réserve la compilation ou les tests à la session principale, lance-les toi-même.

Les tests qu'un auteur annonce verts ne se relancent pas morceau par morceau : la suite complète tourne une fois, à la fin, avant la relecture, et c'est elle qui fait foi.

### Relecture

Toujours par un agent distinct de celui qui a écrit, au modèle et à l'effort de la ligne « Relecture », au moment que donne « Relecture : moment ». Le relecteur n'est jamais plus faible que l'auteur : un morceau écrit par un modèle plus fort que celui de la ligne « Relecture » est relu par le modèle qui l'a écrit, à l'effort de la ligne « Relecture ».

- Avant la relecture, lance ce que le projet a pour trouver des défauts sans modèle : formateur, lint, vérification des types, compilation, suite complète, et ses outils de sécurité s'il en a (recherche de secrets, audit des dépendances, analyse statique). N'en installe aucun de ta propre initiative. Ce qu'ils signalent sur le changement se corrige d'abord, par l'auteur du morceau ; une faille qui était déjà là va dans le compte rendu. Le relecteur reçoit un diff qui les passe et sait lesquels ont tourné : il ne dépense pas sur ce qu'un outil trouve.
- Donne-lui le diff, les critères de fin et les règles du projet. Ne lui donne pas tes conclusions : une lecture orientée confirme ce qu'on lui souffle.
- Demande des défauts précis : fichier, ligne, scénario qui échoue.
- Quand le diff touche à la sécurité, aux droits, à l'argent, aux données ou à une entrée qui vient de l'extérieur, demande-lui aussi de regarder ces points : entrée non validée, injection, contrôle d'accès manquant, secret dans le code, donnée exposée dans un log ou un message d'erreur, dépendance ajoutée. Cette liste dit où regarder, pas ce que tu crois faux.
- Vérifie chaque défaut toi-même avant de corriger. Un relecteur se trompe sur le même ton qu'il a raison.

Pour une tâche petite, la relecture est ta propre relecture du diff.

## 3. Dépenser juste, dans tous les modes

- **Le brief évite l'exploration.** Un agent qui cherche ses fichiers dépense plus à lire qu'à écrire. Donne les chemins et, quand le plan les connaît, les passages.
- **Ce qui revient est court.** Tout ce qu'un agent rend est relu par la session à chaque tour suivant, au prix du modèle de la session.
- **Une correction retourne à son auteur.** Tant que l'agent qui a écrit le morceau est joignable, renvoie-lui l'échec avec la sortie exacte (SendMessage) : il a déjà les fichiers en contexte. Un nouvel agent ne se lance que pour monter de niveau.
- **La lecture en masse va au modèle le moins cher.** Recherche, inventaire, lecture de journaux : lignes « Recherche dans le code » et « Tests : exécution ». Ne lis pas toi-même de gros fichiers pour préparer un brief.
- **Un outil avant un modèle.** Ce qu'une commande peut vérifier (tests, types, lint, compilation) ne se demande jamais à un modèle. Un modèle lit ce que les outils ne savent pas juger.
- **Pas d'agent pour moins que son brief.** Si écrire le brief prend plus que faire la modification, fais-la.

## 4. S'adapter en cours de route

- **Monter.** Après « Essais avant de monter » échecs sur le même morceau au même niveau (tests toujours rouges, relecture qui rejette), passe au modèle supérieur dans l'ordre que donne la table, puis à l'effort supérieur, sans dépasser « Plafond de montée ». Donne au nouvel agent ce qui a été tenté et pourquoi cela a échoué. Jamais un essai de plus au même niveau.
- **Diagnostiquer.** Si la cause de l'échec n'est pas comprise, ne fais pas réécrire : lance d'abord un agent de la ligne « Diagnostic » qui cherche la cause sans modifier.
- **Descendre.** Quand un motif se répète et que la première occurrence est validée, les suivantes vont à la ligne « Écriture mécanique ».
- **Revenir au plan.** Si tu n'arrives pas à écrire un brief clair, ou si un morceau montre que le plan est faux, le plan n'est pas prêt : reprends-le au lieu de pousser.
- **S'arrêter.** Si le plafond du mode échoue aussi, arrête et dis à l'utilisateur ce qui bloque, avec les sorties à l'appui. Propose de reprendre ce morceau au mode supérieur ; ne change pas de mode de toi-même.

## 5. Ce qui reste dans la session

- Les décisions qui reviennent à l'utilisateur.
- L'assemblage des morceaux et la cohérence d'ensemble.
- Toute action risquée ou difficile à défaire, après confirmation.
- La valeur d'un secret (mot de passe, clé, jeton). Elle ne va jamais dans une consigne, un test, le compte rendu ou le journal : donne le nom de la variable ou l'endroit où il se trouve. Chaque consigne énonce cette règle, celle de la relecture comprise. Quand le diff contient un secret, ne le colle pas : donne au relecteur la commande qui l'affiche.
- Le compte rendu final.

## 6. Compte rendu

- Ce qui est fait et vérifié, avec la sortie des tests.
- Ce qui reste ou n'a pas pu être vérifié, dit tel quel.
- Le mode, puis une ligne par étape : quel modèle, quel effort, et les montées de niveau s'il y en a eu.
- La consommation de chaque agent quand son résultat la donne (jetons, durée). C'est ce qui permet de régler la table sur des faits.

## 7. Journal

Après le compte rendu, ajoute le lancement à `.claude/aiguillage-journal.md` dans le projet, sauf si la table ou les réglages du projet disent `Journal : off`. Crée le fichier avec sa ligne d'en-tête s'il n'existe pas. Une ligne par agent lancé, plus une ligne pour la session :

```text
| Date | Tâche | Mode | Étape | Modèle | Effort | Essais | Jetons | Durée | Résultat |
```

- Date : la date du jour, année-mois-jour. Tâche : quelques mots, les mêmes sur toutes les lignes du lancement.
- Étape : le nom de la ligne dans la table ; `Session` pour la ligne de la session.
- Essais : le nombre d'essais de cet agent sur son morceau.
- Jetons et Durée : ce que donne le résultat de l'agent ; laisse vide ce qu'il ne donne pas. N'estime jamais.
- Résultat : `ok`, `échec`, ou `monté` quand le morceau est passé à un modèle plus fort.

N'écris aucune ligne pour une petite tâche faite sans agent. Dis dans le compte rendu que le journal a été complété.

## Réglage

- `config` seul : affiche la table en vigueur et le mode par défaut, en signalant ce que le projet remplace.
- `config mode = <mode>` : change le mode par défaut.
- `config <mode> <étape> = <modèle> <effort>` : modifie une case de `${CLAUDE_SKILL_DIR}/repartition.md`, puis affiche la ligne modifiée. Exemple : `config low écriture courante = sonnet medium`. Sans mode nommé, le changement vaut pour le mode par défaut, et tu le dis.
- `config projet <changement>` : écris le changement dans `.claude/aiguillage.md` du projet courant, qui ne contient que ce qu'il remplace, au même format que la table.
- `config journal` : lis `.claude/aiguillage-journal.md` et affiche, par étape et par modèle, le nombre d'agents, les échecs, les montées et les jetons. Signale les cases que les faits contredisent : un modèle qui échoue ou monte souvent sur une étape, ou un modèle qui n'échoue jamais là où un moins cher pourrait être essayé. Ne modifie rien.
- `config journal = on` ou `off` : change la ligne « Journal » de la table.

Modes acceptés : `low`, `medium`, `high`. Modèles et efforts acceptés : ceux que la table liste en tête. Refuse toute autre valeur en rappelant ces listes.

## Limites à connaître

- Le skill ne change ni le modèle ni l'effort de la session : il ne règle que les agents qu'il lance. Or la session relit tout ce qui revient, à son propre prix. Si son modèle est plus cher que « Session conseillée » pour le mode, dis-le une fois et propose `/model`, à faire au début d'une tâche : changer de modèle en cours de conversation fait repayer tout le contexte une fois.
- Déléguer a un coût : chaque agent relit les fichiers, et chaque passage de relais perd du détail. Répartir fait gagner du temps et de l'argent à qualité comparable ; cela ne dépasse pas ce que ferait le meilleur modèle seul. C'est pourquoi le plan et la relecture vont au modèle le plus fort du mode.
- La table est un réglage raisonné, pas mesuré. Le journal dit où elle se trompe : `config journal` le montre.
