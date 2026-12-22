<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" alt="Aiguillage : une voie se sépare en trois, vers plan, code et tests" width="830">
  </picture>
</p>

# Aiguillage

[![Check](https://github.com/Kimmyungetouh/aiguillage/actions/workflows/check.yml/badge.svg)](https://github.com/Kimmyungetouh/aiguillage/actions/workflows/check.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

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

```mermaid
flowchart TD
    task(["Votre tâche"]) --> gauge{"Jauge"}
    gauge -->|"petite"| direct["La session s’en charge"]
    gauge -->|"courante ou délicate"| search["Trouver les fichiers"]
    search --> plan["Planifier les morceaux"]
    plan --> tests["Les tests d’abord, quand le morceau se teste"]
    tests --> write["Écrire le morceau jusqu’à ce que ses tests passent"]
    write -->|"morceau suivant"| tests
    write -->|"tous les morceaux écrits"| suite["Lancer les outils et la suite complète"]
    suite --> review["Relecture par un autre agent"]
    review --> report(["Compte rendu et journal"])
    review -.->|"défauts à corriger"| write
    write -.->|"deux échecs"| up["Monter à un modèle plus fort"]
    up -.-> write

    classDef strong fill:#c2410c,stroke:#c2410c,color:#ffffff
    classDef mid fill:#d9480f,fill-opacity:0.22,stroke:#d9480f
    classDef cheap fill:#8c959f,fill-opacity:0.22,stroke:#8c959f
    classDef session fill:none,stroke:#8c959f,stroke-dasharray:4 3
    class plan,review strong
    class tests,write mid
    class search,suite cheap
    class task,gauge,direct,up,report session
```

L’orange plein est un modèle fort, l’orange clair un modèle intermédiaire, le gris le moins cher, et le contour en pointillés la session elle-même. Ce sont les couleurs du mode par défaut. Dans tous les modes, un morceau délicat est écrit par un modèle fort, jamais par le moins cher. Les étapes en détail :

1. **Il jauge la tâche** et vous dit en une ligne où elle se range :
   - *petite* : quelques modifications, cible connue. L’agent la fait lui-même, sans sous-agent, car déléguer coûterait plus que le travail ;
   - *courante* : plusieurs fichiers, un besoin clair, des modèles déjà présents dans le code ;
   - *délicate* : argent, sécurité, droits d’accès, concurrence, migration de données, interface publique, besoin flou, ou changement qui traverse beaucoup de modules. Un seul de ces points suffit, même pour une ligne modifiée, et un autre agent la relit toujours.
2. **Il planifie** : les morceaux, les fichiers de chacun, l’ordre, ce qui se réutilise, le critère qui dit qu’un morceau est fini, les risques, et quels morceaux sont délicats. Quand les fichiers ne sont pas connus, une recherche peu chère les trouve d’abord, pour que le modèle qui planifie ne lise que les passages qui comptent.
3. **Il écrit un morceau à la fois**, chacun confié au modèle de sa ligne dans la table, avec un brief qui nomme les fichiers à lire pour que le sous-agent ne dépense pas son budget à explorer.
4. **Il construit une interface en trois temps** : une maquette réelle (feuille de style et balisage de chaque écran et de chaque état), puis le câblage, puis un contrôle visuel dans le navigateur.
5. **Il teste** : choisir quoi tester revient à un modèle qui a du jugement. Pour un morceau délicat, les tests s’écrivent avant le code, et l’auteur les fait passer avant de rendre le morceau : un modèle moins cher se corrige ainsi lui-même au lieu d’attendre la relecture. Lancer la suite complète et rapporter les échecs revient au modèle le moins cher.
6. **Il lance les outils, puis fait relire le diff** : le formateur, le lint, la vérification des types, la suite complète et les outils de sécurité que votre projet a déjà tournent d’abord, pour que le relecteur ne dépense pas sur ce qu’un outil trouve. La relecture est faite par un autre agent que celui qui a écrit, sans lui donner les conclusions de l’auteur, puis il vérifie chaque défaut signalé avant de corriger. Le relecteur n’est jamais un modèle plus faible que l’auteur. Quand le changement touche à la sécurité, à l’argent, aux données ou à une entrée extérieure, le relecteur reçoit aussi une courte liste de points de sécurité à regarder.
7. **Il s’adapte en cours de route** : après un nombre fixé d’échecs sur le même morceau, il monte à un modèle plus fort ; il demande un diagnostic en lecture seule quand la cause n’est pas comprise ; il descend les motifs répétés au modèle le moins cher ; il s’arrête et vous le dit quand le plafond échoue aussi.
8. **Il rend compte** : ce qui est fait et vérifié, ce qui reste, et quel modèle a traité chaque étape. Il ajoute ensuite le lancement à un journal, pour que la table se règle sur des faits.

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
curl -fsSL https://raw.githubusercontent.com/Kimmyungetouh/aiguillage/main/install.sh | sh -s -- --lang fr
```

Le script trouve les outils pris en charge sur votre machine (Claude Code, Codex, Gemini ou Antigravity) et installe le skill en français pour chacun. Ouvrez une nouvelle session pour que l’outil prenne le skill en compte.

Pour choisir les outils, nommez-les à la fin :

```sh
# Claude Code et Codex seulement
curl -fsSL https://raw.githubusercontent.com/Kimmyungetouh/aiguillage/main/install.sh | sh -s -- --lang fr claude codex
```

Sans `--lang fr`, le script installe la version anglaise. Les deux langues portent le même nom de skill : installer l’une remplace les instructions de l’autre.

### Mettre à jour

Relancez la même commande. Les instructions sont remplacées, et votre `repartition.md`, qui contient vos réglages, est conservé.

### À la main

Clonez le dépôt et copiez le dossier de votre outil :

```sh
git clone https://github.com/Kimmyungetouh/aiguillage.git
cd aiguillage
mkdir -p ~/.claude/skills/aiguillage
cp -R fr/claude/. ~/.claude/skills/aiguillage/
```

| Outil | Dossier à copier | Destination |
|---|---|---|
| Claude Code | `fr/claude/` | `~/.claude/skills/aiguillage` |
| Codex | `fr/codex/` | `~/.codex/skills/aiguillage` |
| Gemini (Antigravity) | `fr/gemini/` | `~/.agents/skills/aiguillage` |

Pour n’offrir le skill qu’à un seul projet, copiez-le dans le projet : `.claude/skills/aiguillage` pour Claude Code, `.agents/skills/aiguillage` pour Antigravity.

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
| Journal | Si chaque lancement est ajouté au journal du projet : `on` ou `off` | toutes |

## Régler la table

Modifiez `repartition.md` à la main, ou demandez-le à l’agent.

| Commande | Effet |
|---|---|
| `/aiguillage config` | Affiche la table en vigueur et le mode par défaut, et signale ce que le projet remplace |
| `/aiguillage config mode = high` | Change le mode par défaut |
| `/aiguillage config low écriture courante = sonnet medium` | Modifie une case de la table |
| `/aiguillage config projet <changement>` | Écrit le changement dans le fichier de réglages du projet courant |
| `/aiguillage config journal` | Affiche ce que le journal dit de chaque étape et de chaque modèle |
| `/aiguillage config journal = off` | Arrête de tenir le journal |

Avec Gemini, une case ne contient qu’un modèle : `/aiguillage config low écriture courante = flash`.

Avec Codex, il n’y a pas de mode : `$aiguillage config écriture courante = gpt-6.2-sol high`, et `$aiguillage config projet agents en parallèle = 2` pour un seul projet.

Le fichier de réglages d’un projet (`.claude/aiguillage.md`, `.codex/aiguillage.md` ou `.agents/aiguillage.md`) ne contient que les lignes qu’il remplace, au même format que la table. Versionnez-le pour partager les réglages avec votre équipe.

Les noms de modèles des tables sont ceux que chaque outil proposait quand elles ont été écrites. Remplacez-les par ce que votre outil et votre abonnement proposent. Chaque table liste en tête ses modèles du moins cher au plus fort : c’est la liste des valeurs acceptées, et l’ordre dans lequel monte un morceau en échec.

## Mesurer

Les tables sont des réglages raisonnés, pas mesurés. Pour les régler sur des faits, l’agent tient un journal : après chaque lancement, il ajoute une ligne par sous-agent à un fichier du projet, avec l’étape, le modèle, le nombre d’essais, le résultat, et les jetons et la durée quand l’outil les donne.

| Outil | Journal |
|---|---|
| Claude Code | `.claude/aiguillage-journal.md` |
| Codex | `.codex/aiguillage-journal.md` |
| Gemini (Antigravity) | `.agents/aiguillage-journal.md` |

`/aiguillage config journal` le lit et affiche, par étape et par modèle, combien de fois le modèle a échoué ou a dû monter. Il signale les cases que les faits contredisent et ne modifie rien.

Le journal ne mesure pas tout : il contient ce que chaque sous-agent déclare, pas ce que la session principale a consommé.

### La consommation réelle

Avec Claude Code, `scripts/measure.py` lit les transcripts que Claude Code garde sur votre machine et donne les chiffres réels d’un lancement, session principale comprise : jetons, cache, coût aux prix de la table, et durée, pour la session et pour chaque agent. Il n’écrit rien et n’envoie rien. Il demande Python 3.7 ou plus récent, sans rien d’autre à installer ; le skill lui-même fonctionne sans Python.

```sh
python3 ~/aiguillage/scripts/measure.py            # le dernier lancement de /aiguillage dans ce projet
python3 ~/aiguillage/scripts/measure.py --list     # les sessions de ce projet
```

Sa sortie est du Markdown : les en-têtes sont en anglais, les étapes portent les noms de votre table. Voici le tableau principal d’un lancement et la ligne qui le suit, sur une session inventée : les chiffres sont un exemple, pas une mesure.

| Step                   | What                   | Model  | Effort | Calls | Input | Cache write | Cache read | Output |   Cost |    Time |
|------------------------|------------------------|--------|--------|------:|------:|------------:|-----------:|-------:|-------:|--------:|
| Session                |                        | opus   | medium |    52 |   104 |     201,000 |  3,420,000 | 26,800 |  $2.91 |  19 min |
| Recherche dans le code | export des commandes   | haiku  | low    |     9 |    18 |      41,000 |    210,000 |  3,900 | $0.009 |    50 s |
| Tests : écriture       | cas de l’export        | sonnet | medium |    14 |    28 |      52,000 |    455,000 |  8,200 | $0.303 | 3.0 min |
| Écriture courante      | point d’accès d’export | sonnet | medium |    31 |    62 |      88,000 |  1,640,000 | 24,500 | $0.793 | 7.0 min |
| Tests : exécution      | suite complète         | haiku  | medium |     6 |    12 |      39,000 |    120,000 |  2,100 | $0.007 |    40 s |
| Relecture              | diff de l’export       | opus   | high   |    10 |    20 |      61,000 |    380,000 |  7,400 | $0.605 | 2.5 min |
| Total                  |                        |        |        |   122 |   244 |     482,000 |  6,225,000 | 72,900 |  $4.63 |         |

The session itself is 63% of the cost ($2.91 of $4.63).

Lancez-le depuis le dossier du projet où vous avez travaillé, ou nommez ce dossier avec `--project`. `~/aiguillage` désigne votre clone de ce dépôt. Le skill commence la description de chaque agent par le nom de sa ligne dans la table : c’est ainsi que le script distingue les étapes. Les coûts sont des prix d’API : sous abonnement, ils servent à comparer des lancements, ce n’est pas une facture.

### Comparer avec et sans le skill

Ni le journal ni une mesure seule ne disent ce que la tâche aurait coûté sans le skill. Pour le savoir, faites la même tâche des deux façons :

1. Choisissez une tâche qui a des tests, et notez le commit de départ.
2. Depuis ce commit, conduisez la tâche avec `/aiguillage` dans une nouvelle session, sur sa propre branche.
3. Depuis le même commit, faites la tâche sans le skill dans une autre nouvelle session, sur une autre branche.
4. Lancez les tests sur les deux branches, puis comparez ce que les deux sessions ont consommé :

```sh
python3 ~/aiguillage/scripts/measure.py 1a2b3c4d 9f8e7d6c:whole
```

`1a2b3c4d` et `9f8e7d6c` sont les débuts des identifiants des deux sessions, tels que `--list` les affiche ; `:whole` mesure une session entière, pour celle qui n’appelle jamais le skill. Une seule tâche prouve peu : le même modèle n’écrit pas deux fois le même code. Comparez sur plusieurs tâches avant de changer la table.

Versionnez le journal pour partager les mesures avec votre équipe, ou ajoutez-le à votre `.gitignore`.

## Langues

Les skills existent en deux langues :

- en français, dans [`fr/`](fr). C’est la version d’origine, décrite ici ;
- en anglais, dans [`claude/`](claude), [`codex/`](codex) et [`gemini/`](gemini), décrite dans [README.md](README.md). Sa table s’appelle `routing.md`, et ses noms de lignes et ses commandes `config` sont en anglais.

La langue du skill est celle de ses instructions et de ses commandes `config`. Vous pouvez donner votre tâche à l’agent dans n’importe quelle langue.

## Limites

- Le skill règle le modèle des sous-agents qu’il lance, pas celui de votre session. La session lit tout ce que les sous-agents rendent, à son propre prix. Choisissez le modèle de la session avant de commencer une tâche.
- Déléguer a un coût : chaque sous-agent relit les fichiers, et chaque passage de relais perd du détail. C’est pourquoi les petites tâches restent dans la session.
- Les tables sont des réglages raisonnés, pas mesurés. Le journal sert à les corriger : voir [Mesurer](#mesurer).
- Les points de sécurité de la relecture réduisent le risque, ils ne remplacent pas un audit de sécurité. Le skill n’installe aucun outil de sécurité : il lance ceux que votre projet a.
- Les repères de prix de `fr/claude/repartition.md` portent la date de leur relevé. Vérifiez-les avant de vous y fier.

## Licence

[MIT](LICENSE)
