# Aiguillage

[English](README.md)

Aiguillage est un skill pour les agents de programmation. Quand vous le demandez, l’agent cesse de tout faire lui-même : il conduit le travail et confie chaque étape (plan, écriture, tests, relecture) au modèle qui lui convient le mieux, d’après une table que vous pouvez régler.

Il existe en trois variantes, une par outil : Claude Code, Codex et Gemini (Antigravity).

Ce document décrit la version française des skills, rangée dans [`fr/`](fr). La version anglaise, à la racine du dépôt, est décrite dans [README.md](README.md).

## L’idée

Tous les modèles d’une famille savent écrire du code, mais ils ne coûtent pas le même prix, et le plus cher est gaspillé à lire des journaux ou à répéter un motif. Le skill applique une règle :

- le modèle le plus fort va là où il lit peu et décide beaucoup : le plan, la relecture, le diagnostic d’un échec qui résiste ;
- le modèle le moins cher va là où il lit ou répète beaucoup : la recherche dans le code, l’exécution des tests, l’application d’un motif déjà validé.

Le but est un résultat de qualité comparable pour moins de temps et d’argent. Cela ne dépasse pas ce que ferait le meilleur modèle seul.

## Ce que fait l’agent

1. **Il jauge la tâche** et vous dit en une ligne où elle se range :
   - *petite* : quelques modifications, cible connue. L’agent la fait lui-même, sans sous-agent, car déléguer coûterait plus que le travail ;
   - *courante* : plusieurs fichiers, un besoin clair, des modèles déjà présents dans le code ;
   - *délicate* : argent, sécurité, droits d’accès, concurrence, migration de données, interface publique, besoin flou, ou changement qui traverse beaucoup de modules.
2. **Il planifie** : les morceaux, les fichiers de chacun, l’ordre, ce qui se réutilise, le critère qui dit qu’un morceau est fini, les risques, et quels morceaux sont délicats.
3. **Il écrit un morceau à la fois**, chacun confié au modèle de sa ligne dans la table, avec un brief qui nomme les fichiers à lire pour que le sous-agent ne dépense pas son budget à explorer.
4. **Il construit une interface en trois temps** : une maquette réelle (feuille de style et balisage de chaque écran et de chaque état), puis le câblage, puis un contrôle visuel dans le navigateur.
5. **Il teste** : choisir quoi tester revient à un modèle qui a du jugement ; lancer les tests et rapporter les échecs revient au moins cher.
6. **Il fait relire le diff** par un autre agent que celui qui a écrit, sans lui donner les conclusions de l’auteur, puis il vérifie chaque défaut signalé avant de corriger.
7. **Il s’adapte en cours de route** : après un nombre fixé d’échecs sur le même morceau, il monte à un modèle plus fort ; il demande un diagnostic en lecture seule quand la cause n’est pas comprise ; il descend les motifs répétés au modèle le moins cher ; il s’arrête et vous le dit quand le plafond échoue aussi.
8. **Il rend compte** : ce qui est fait et vérifié, ce qui reste, et quel modèle a traité chaque étape.

L’agent ne fait cela que si vous le demandez. Les instructions de votre projet (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) passent avant le skill.

## Les trois variantes

| | Claude Code | Codex | Gemini (Antigravity) |
|---|---|---|---|
| Dossier dans ce dépôt | [`fr/claude/`](fr/claude) | [`fr/codex/`](fr/codex) | [`fr/gemini/`](fr/gemini) |
| Emplacement d’installation | `~/.claude/skills/aiguillage` | `~/.codex/skills/aiguillage` | `~/.agents/skills/aiguillage` |
| Appel | `/aiguillage` | `$aiguillage` | `/aiguillage` |
| Modèles de la table | `fable`, `opus`, `sonnet`, `haiku` | `gpt-6.2-astra`, `gpt-6.2-sol`, `gpt-6.1-terra` | `pro`, `flash`, `flash_lite` |
| Modes `low`, `medium`, `high` | oui | non, une seule table | oui |
| Effort réglé par étape | oui | oui | non |
| Réglages par projet | `.claude/aiguillage.md` | `.codex/aiguillage.md` | `.agents/aiguillage.md` |

La variante Claude Code est la plus complète : elle rapporte aussi ce que chaque sous-agent a consommé, et sa table est accompagnée de repères de prix.

La variante Gemini nomme l’outil de sous-agents d’Antigravity (`invoke_subagent`). Gemini CLI trouve aussi le skill dans `~/.agents/skills`.

## Installer

Chaque variante demande un outil dont l’agent peut lancer des sous-agents et choisir leur modèle.

```sh
git clone https://github.com/Kimmyungetouh/aiguillage.git
cd aiguillage
```

Copiez ensuite la variante de votre outil. N’installez qu’une langue, car les deux versions portent le même nom de skill.

**Claude Code**

```sh
mkdir -p ~/.claude/skills/aiguillage
cp -R fr/claude/. ~/.claude/skills/aiguillage/
```

**Codex**

```sh
mkdir -p ~/.codex/skills/aiguillage
cp -R fr/codex/. ~/.codex/skills/aiguillage/
```

**Gemini (Antigravity)**

```sh
mkdir -p ~/.agents/skills/aiguillage
cp -R fr/gemini/. ~/.agents/skills/aiguillage/
```

Pour n’offrir le skill qu’à un seul projet, copiez-le plutôt dans le projet : `.claude/skills/aiguillage` pour Claude Code, `.agents/skills/aiguillage` pour Antigravity.

Ouvrez une nouvelle session pour que l’outil prenne le skill en compte.

### Mettre à jour

`repartition.md` contient vos réglages. Pour mettre à jour sans les perdre, ne copiez que les instructions :

```sh
git pull
cp fr/claude/SKILL.md ~/.claude/skills/aiguillage/
```

## Utiliser

Les exemples suivent la forme de Claude Code. Avec Codex, écrivez `$aiguillage` au lieu de `/aiguillage`, sans mode.

```text
/aiguillage ajoute un export CSV à la page des commandes
```

conduit la tâche au mode par défaut.

```text
/aiguillage high migre la table des paiements vers le nouveau schéma
```

conduit la tâche au mode `high`.

```text
/aiguillage
```

applique le skill à la tâche déjà en cours dans la conversation.

### Les modes

Le mode fixe combien vous payez pour vous assurer du résultat. Il choisit une colonne de la table : les modèles, le moment de la relecture, le nombre d’agents en parallèle, et jusqu’où l’agent peut monter après des échecs.

| Mode | Pour | Claude Code | Gemini |
|---|---|---|---|
| `low` | Un prototype, un outil interne, du code facile à vérifier par ses tests | `haiku` écrit le code courant, `sonnet` planifie et relit, `opus` ne sert qu’aux morceaux délicats et au diagnostic | `flash_lite` écrit le code courant, `flash` planifie et relit, `pro` ne sert qu’aux morceaux délicats et au diagnostic |
| `medium` (par défaut) | Le travail de tous les jours | `opus` planifie et relit, `sonnet` écrit le code courant | `pro` planifie et relit, `flash` écrit le code courant |
| `high` | Quand une erreur coûte cher | `fable` planifie, écrit les morceaux délicats et relit ; chaque morceau délicat est relu dès qu’il est écrit | `pro` planifie, écrit les morceaux délicats et relit ; chaque morceau délicat est relu dès qu’il est écrit |

Un morceau délicat ne va jamais au modèle le moins cher, même en mode `low`.

La variante Codex n’a pas de modes. Sa table unique donne le plan, les morceaux délicats, la conception de l’interface, la relecture et le diagnostic à `gpt-6.2-astra`, le code courant à `gpt-6.2-sol`, et la recherche, l’exécution des tests et les motifs répétés à `gpt-6.1-terra`.

## La table de répartition

Chaque variante a un fichier `repartition.md` à côté de son `SKILL.md`. L’agent le lit à chaque lancement. Chaque ligne est une étape ; chaque case donne le modèle de cette étape, avec un effort dans les variantes Claude Code et Codex.

Les lignes :

| Ligne (Claude Code, Gemini) | Ligne (Codex) | Ce qu’elle couvre |
|---|---|---|
| Plan | Plan | Découper le travail, l’ordonner, repérer les risques et les morceaux délicats |
| Écriture délicate | Écriture délicate | Argent, sécurité, concurrence, données, interface publique, besoin flou |
| Écriture courante | Écriture courante | Le reste du code, quand le plan est clair |
| Écriture mécanique | Écriture mécanique | Un motif répété dont la première occurrence est validée |
| Interface : conception | Conception de l’interface | Une maquette réelle : feuille de style et balisage de chaque écran et de chaque état |
| Interface : câblage | Câblage de l’interface | Brancher la maquette : état, appels, navigation, chargement, erreurs |
| Interface : contrôle visuel | Contrôle visuel | Ouvrir les écrans dans le navigateur et relever les écarts avec la maquette |
| Tests : écriture | Écriture des tests | Choisir quoi tester et les cas limites |
| Tests : exécution | Exécution des tests | Lancer, compter, rapporter les échecs sans les corriger |
| Recherche dans le code | Recherche dans le code | Trouver où se trouve quelque chose |
| Relecture | Relecture | Chercher les défauts dans le diff |
| Diagnostic | Diagnostic | Trouver la cause d’un échec qui résiste, sans rien modifier |

Les autres réglages :

| Réglage | Sens | Variantes |
|---|---|---|
| Session conseillée | Le modèle conseillé pour la session principale dans chaque mode | Claude Code, Gemini |
| Relecture : moment | Le moment de la relecture : à la fin, ou aussi après chaque morceau délicat | Claude Code, Gemini |
| Agents en parallèle | Le nombre maximal de sous-agents qui travaillent en même temps | toutes |
| Essais avant de monter | Le nombre d’échecs sur un morceau avant de monter à un modèle plus fort | toutes |
| Plafond de montée | Le modèle et l’effort les plus forts que l’agent peut atteindre en montant | Claude Code, Gemini |

## Régler la table

Modifiez `repartition.md` à la main, ou demandez-le à l’agent.

| Commande | Effet |
|---|---|
| `/aiguillage config` | Affiche la table en vigueur et le mode par défaut, et signale ce que le projet remplace |
| `/aiguillage config mode = high` | Change le mode par défaut |
| `/aiguillage config low écriture courante = sonnet medium` | Modifie une case de la table |
| `/aiguillage config projet <changement>` | Écrit le changement dans le fichier de réglages du projet courant |

Avec Gemini, une case ne contient qu’un modèle : `/aiguillage config low écriture courante = flash`.

Avec Codex, il n’y a pas de mode : `$aiguillage config écriture courante = gpt-6.2-sol high`, et `$aiguillage config projet agents en parallèle = 2` pour un seul projet.

Le fichier de réglages d’un projet (`.claude/aiguillage.md`, `.codex/aiguillage.md` ou `.agents/aiguillage.md`) ne contient que les lignes qu’il remplace, au même format que la table. Versionnez-le pour partager les réglages avec votre équipe.

Les noms de modèles des tables sont ceux que chaque outil proposait quand elles ont été écrites. Remplacez-les par ce que votre outil et votre abonnement proposent.

## Langues

Les skills existent en deux langues :

- en français, dans [`fr/`](fr). C’est la version d’origine, décrite ici ;
- en anglais, dans [`claude/`](claude), [`codex/`](codex) et [`gemini/`](gemini), décrite dans [README.md](README.md). Sa table s’appelle `routing.md`, et ses noms de lignes et ses commandes `config` sont en anglais.

La langue du skill est celle de ses instructions et de ses commandes `config`. Vous pouvez donner votre tâche à l’agent dans n’importe quelle langue.

## Limites

- Le skill règle le modèle des sous-agents qu’il lance, pas celui de votre session. La session lit tout ce que les sous-agents rendent, à son propre prix. Choisissez le modèle de la session avant de commencer une tâche.
- Déléguer a un coût : chaque sous-agent relit les fichiers, et chaque passage de relais perd du détail. C’est pourquoi les petites tâches restent dans la session.
- Les tables sont des réglages raisonnés, pas mesurés. La variante Claude Code rapporte ce que chaque sous-agent a consommé pour que vous puissiez régler la table sur des faits.
- Les repères de prix de `fr/claude/repartition.md` portent la date de leur relevé. Vérifiez-les avant de vous y fier.

## Licence

[MIT](LICENSE)
