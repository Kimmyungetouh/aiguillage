<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" alt="Aiguillage : une voie se sépare en trois, vers plan, code et tests" width="830">
  </picture>
</p>

# Aiguillage

[![Check](https://github.com/Kimmyungetouh/aiguillage/actions/workflows/check.yml/badge.svg)](https://github.com/Kimmyungetouh/aiguillage/actions/workflows/check.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[English](README.md)

Aiguillage est un skill pour les agents de programmation. Quand vous le demandez, l’agent conduit le travail et, quand la tâche est assez longue, confie chaque étape (plan, écriture, tests, relecture) au modèle qui lui convient le mieux, d’après une table que vous pouvez régler.

Un seul dossier fonctionne dans trois outils : Claude Code, Codex et Antigravity. Le skill reconnaît l’outil dans lequel il tourne et lit la table de cet outil.

*Aiguillage* désigne l’appareil ferroviaire qui envoie chaque train sur la bonne voie.

## L’idée

Tous les modèles d’une famille savent écrire du code, mais ils ne coûtent pas le même prix, et le plus cher est gaspillé à lire des journaux ou à répéter un motif. Le skill applique une règle :

- le modèle le plus fort va là où il lit peu et décide beaucoup : le plan, la relecture, le diagnostic d’un échec qui résiste ;
- le modèle le moins cher va là où il lit ou répète beaucoup : la recherche dans le code, l’exécution des tests, l’application d’un motif déjà validé.

Le but, sur une longue tâche, est de ne payer le modèle le plus fort que là où il décide. Sur toute tâche qui n’est pas petite, c’est aussi de faire relire le travail par un agent qui ne l’a pas écrit. Sur une tâche qu’un modèle fort finit seul en quelques minutes, cela coûte plus cher que de le laisser travailler seul : vous payez la relecture. Voir [Avec et sans le skill](#avec-et-sans-le-skill).

## Installer

Le skill demande un outil dont l’agent peut lancer des sous-agents et choisir leur modèle. Avec Claude Code, il demande la version 2.1.292 ou plus récente, quelle que soit la façon de l’installer. Choisissez l’une des trois façons.

**Claude Code, en plugin.** Tapez ceci dans une session :

```text
/plugin install aiguillage --marketplace Kimmyungetouh/aiguillage
```

Vous l’appelez avec `/aiguillage` ; le menu l’affiche sous la forme `/aiguillage:aiguillage`. Si vous l’aviez installé avec le script, supprimez `~/.claude/skills/aiguillage` une fois votre table réglée déplacée (voir [plus bas](#depuis-la-version-02-ou-antérieure)) : sinon `/aiguillage` continue de lancer l’ancienne copie.

**L’un des trois outils, avec `npx skills`** (demande Node.js 22.20 ou plus récent). La commande installe le skill dans le projet courant ; ajoutez `-g` pour tous les projets.

```sh
npx skills add Kimmyungetouh/aiguillage
```

**Avec le script**, pour tous les projets :

```sh
curl -fsSL https://raw.githubusercontent.com/Kimmyungetouh/aiguillage/main/install.sh | sh
```

Il installe le skill pour chaque outil pris en charge trouvé sur votre machine. Pour choisir, nommez les outils après `sh -s --` (`claude`, `codex`, ou `gemini` pour Antigravity) :

```sh
curl -fsSL https://raw.githubusercontent.com/Kimmyungetouh/aiguillage/main/install.sh | sh -s -- claude codex
```

Vous pouvez lire [install.sh](install.sh) avant de le lancer.

Ouvrez ensuite une nouvelle session, pour que l’outil prenne le skill en compte.

### Mettre à jour

Avec le plugin :

```sh
claude plugin marketplace update aiguillage
claude plugin update aiguillage@aiguillage
```

Avec `npx skills` (ajoutez `-g` si vous l’avez installé pour tous les projets) :

```sh
npx skills update aiguillage
```

Avec le script, relancez la même commande.

Aucune mise à jour ne touche à vos réglages : ils ne sont pas dans le dossier du skill.

### Depuis la version 0.2 ou antérieure

Lancez le script une fois. Une table que vous avez réglée, en anglais ou en français, part dans `~/.aiguillage/`, et le script vous dit où. Si vous passez ensuite au plugin, supprimez `~/.claude/skills/aiguillage`, sinon `/aiguillage` continue de lancer cette copie.

Dans un projet, les anciens fichiers de réglages ne sont plus lus. Déplacez-les à la main :

| Ancien fichier | Nouveau fichier |
|---|---|
| `.claude/aiguillage.md` | `.aiguillage/claude-code.md` |
| `.codex/aiguillage.md` | `.aiguillage/codex.md` |
| `.agents/aiguillage.md` | `.aiguillage/antigravity.md` |

Le `aiguillage-journal.md` de ces trois dossiers devient l’unique `.aiguillage/journal.md`. Si vous en avez un deuxième, ajoutez-le à la suite du premier ; ne le déplacez jamais par-dessus. Par exemple, avec Claude Code :

```sh
mkdir -p .aiguillage
mv -n .claude/aiguillage.md .aiguillage/claude-code.md
mv -n .claude/aiguillage-journal.md .aiguillage/journal.md
```

## Utiliser

Les exemples suivent la forme de Claude Code et d’Antigravity. Avec Codex, écrivez `$aiguillage` au lieu de `/aiguillage`, sans mode.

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

Les instructions du skill sont en anglais. L’agent vous répond dans votre langue.

### Les modes

Le mode fixe combien vous payez pour vous assurer du résultat. Il choisit une colonne de la table : les modèles, le moment de la relecture, le nombre d’agents en parallèle, et jusqu’où l’agent peut monter après des échecs.

| Mode | Pour | Claude Code | Antigravity |
|---|---|---|---|
| `low` | Un prototype, un outil interne, du code facile à vérifier par ses tests | `haiku` écrit le code courant, `sonnet` planifie et relit, `opus` ne sert qu’aux morceaux délicats et au diagnostic | `flash_lite` écrit le code courant, `flash` planifie et relit, `pro` ne sert qu’aux morceaux délicats et au diagnostic |
| `medium` (par défaut) | Le travail de tous les jours | `opus` planifie et relit, `sonnet` écrit le code courant | `pro` planifie et relit, `flash` écrit le code courant |
| `high` | Quand une erreur coûte cher | `fable` planifie, écrit les morceaux délicats et relit ; chaque morceau délicat est relu dès qu’il est écrit | `pro` planifie, écrit les morceaux délicats et relit ; chaque morceau délicat est relu dès qu’il est écrit |

Ce sont les modèles des agents : une tâche courte est écrite par la session. Un morceau délicat ne va jamais au modèle le moins cher, même en mode `low`.

Codex n’a pas de modes. Sa table unique donne le plan, les morceaux délicats, la conception de l’interface, la relecture et le diagnostic à `gpt-6.2-astra`, le code courant, le câblage de l’interface et l’écriture des tests à `gpt-6.2-sol`, et la recherche, l’exécution des tests, les motifs répétés et le contrôle visuel à `gpt-6.1-terra`.

## Ce que fait l’agent

```mermaid
flowchart TD
    task(["Votre tâche"]) --> gauge{"Jauge"}
    gauge -->|"petite"| direct["La session s’en charge"]
    gauge -->|"courte, sans être petite"| own["La session l’écrit, avec ses tests"]
    own --> suite
    gauge -->|"plus longue"| search["Trouver les fichiers"]
    search --> plan["Planifier les morceaux"]
    plan --> tests["Les tests d’abord, quand le morceau se teste"]
    tests --> write["Écrire les morceaux, les indépendants en même temps"]
    write -->|"morceaux qui attendaient"| tests
    write -->|"tous les morceaux écrits"| suite["Lancer les outils et la suite complète"]
    suite --> review["Relecture par un autre agent"]
    review --> report(["Compte rendu et journal"])
    review -.->|"défauts à corriger"| fix["Corriger, puis relancer la suite complète"]
    fix -.-> review
    write -.->|"deux échecs"| up["Monter à un modèle plus fort"]
    up -.-> write

    classDef strong fill:#c2410c,stroke:#c2410c,color:#ffffff
    classDef mid fill:#d9480f,fill-opacity:0.22,stroke:#d9480f
    classDef cheap fill:#8c959f,fill-opacity:0.22,stroke:#8c959f
    classDef session fill:none,stroke:#8c959f,stroke-dasharray:4 3
    class plan,review strong
    class tests,write,fix mid
    class search,suite cheap
    class task,gauge,direct,own,up,report session
```

L’orange plein est un modèle fort, l’orange clair un modèle intermédiaire, le gris le moins cher, et le contour en pointillés la session elle-même. Ce sont les couleurs du mode par défaut. Les étapes en détail :

1. **Il jauge la tâche** :
   - *petite* : quelques lignes à un endroit connu, rien d’ambigu. L’agent la fait lui-même, car déléguer coûterait plus que le travail ;
   - *courante* : tout le reste, le plus souvent plusieurs fichiers et des motifs déjà présents dans le code ;
   - *délicate* : le changement lui-même touche à l’argent, à la sécurité, aux droits d’accès, aux données personnelles, à la concurrence, à la migration ou à la transformation de données, ou à ce que d’autres utilisent déjà d’une interface publique (y ajouter est courant). Un seul de ces points suffit, même pour une ligne modifiée, et un autre agent la relit toujours.

   Un morceau se juge sur les lignes qu’il modifie, pas sur le thème de la tâche : le code qui calcule un prix est délicat, la page qui l’affiche est courante. Un besoin flou, ou un changement qui traverse beaucoup de modules, rend le plan délicat, pas les morceaux.

   Pour une tâche qui n’est pas petite, le premier fichier qu’il écrit est `.aiguillage/design.md` : le mode, la catégorie, la conception choisie, celle qu’il a écartée s’il y en a une, et le risque principal. Il est là avant le moindre code : lisez-le pour arrêter un mauvais choix.
2. **Il décide qui écrit, selon la taille** : ce que la session peut finir en une dizaine de réponses, tests compris, elle l’écrit elle-même, sauf ce qui demande un modèle plus fort, et un autre agent le relit. Au-delà, elle ne touche pas au code : des sous-agents cherchent, lisent et écrivent, et la session décide, rédige les briefs, vérifie et rend compte. Les points 3 à 6 concernent ces tâches plus longues ; pour une courte, la session arrête aussi la conception et lance les vérifications.
3. **Il planifie** : d’abord les risques et la conception, puis les morceaux : leurs fichiers, ce qui se réutilise, quand chacun est fini, lesquels sont délicats, et lesquels peuvent s’écrire en même temps.
4. **Il fait écrire les morceaux**, chacun par le modèle de sa ligne dans la table, avec un brief qui nomme les fichiers à lire. Les morceaux indépendants s’écrivent en même temps.
5. **Il construit une interface en trois temps** : une maquette réelle de chaque écran et de chaque état, puis le câblage, puis un contrôle visuel dans le navigateur.
6. **Il teste** : pour un morceau délicat, les tests s’écrivent avant le code, et l’auteur les fait passer avant de rendre le morceau.
7. **Il vérifie, puis fait relire le diff** : le formateur, le lint, les types, le build, la suite complète et les outils de sécurité que votre projet a déjà partent en une seule liste à un seul agent peu cher. Puis un autre agent que l’auteur relit le diff d’après les règles ci-dessous, jamais avec un modèle plus faible que celui de l’auteur. Chaque défaut signalé est vérifié avant d’être corrigé, et après une correction la suite complète est relancée.
8. **Il s’adapte en cours de route** : après un nombre fixé d’échecs sur un morceau, il monte à un modèle plus fort ; il demande un diagnostic en lecture seule quand la cause n’est pas comprise ; il s’arrête et vous le dit quand le plafond échoue aussi.
9. **Il rend compte** : ce qui est fait et vérifié, ce qui reste, et quel modèle a traité chaque étape. Il ajoute ensuite le lancement au journal.

L’agent ne fait cela que si vous le demandez. Les instructions de votre projet (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) passent avant le skill.

## Les règles pour le code

La session et ses agents suivent les mêmes 16 règles ; une petite tâche saute les deux premières. Quand deux règles se contredisent, l’ordre est : la sécurité, puis l’exactitude, puis la simplicité, puis la vitesse.

| Partie | Ce que les règles demandent |
|---|---|
| Conception | Quatre questions sur les risques avant d’écrire. Le patron que votre projet utilise déjà ou, à défaut, deux ou trois conceptions comparées, puis la plus simple qui soit sûre, notée avec sa raison avant le moindre code. Aucun patron de conception pour un problème que vous n’avez pas encore. |
| Simplicité | Un code qui passe ses tests, dit ce qu’il veut dire, ne répète rien et compte le moins d’éléments possible. Un changement fait une seule chose. |
| Sécurité | L’accès refusé par défaut et vérifié pour chaque objet. Ce qui vient de l’extérieur vérifié, jamais collé tel quel. Aucun secret dans le code. Des bibliothèques éprouvées. Des erreurs qui refusent et ne révèlent rien. Des limites sur ce qui peut se répéter. Des montants exacts et tracés. |
| Preuve | Des tests qui attaquent le changement. Un second regard sur le diff. Rien de difficile à défaire sans votre accord. |

Le texte complet, en anglais, est dans [`rules.md`](skills/aiguillage/rules.md). Les règles sont choisies dans le [Top 10 de l’OWASP](https://owasp.org/Top10/2025/), le [guide de l’OpenSSF pour les assistants de code](https://best.openssf.org/Security-Focused-Guide-for-AI-Code-Assistant-Instructions), [CodeGuard](https://github.com/project-codeguard/rules), les [pratiques d’ingénierie de Google](https://google.github.io/eng-practices/), le [Threat Modeling Manifesto](https://www.threatmodelingmanifesto.org/), les [règles de conception simple de Kent Beck](https://martinfowler.com/bliki/BeckDesignRules.html) et les [principes de Saltzer et Schroeder](https://web.mit.edu/Saltzer/www/publications/protection/Basic.html).

La session les lit à chaque lancement et copie celles qui s’appliquent dans le brief de chaque agent, relecteur compris. Les règles de votre projet passent d’abord. Quand l’une d’elles affaiblit la sécurité, l’agent vous le dit et demande avant de la suivre.

## Les trois outils

| | Claude Code | Codex | Antigravity |
|---|---|---|---|
| Où le script l’installe | `~/.claude/skills/aiguillage` | `~/.codex/skills/aiguillage` | `~/.agents/skills/aiguillage` |
| Appel | `/aiguillage` | `$aiguillage` | `/aiguillage` |
| Modèles de la table | `fable`, `opus`, `sonnet`, `haiku` | `gpt-6.2-astra`, `gpt-6.2-sol`, `gpt-6.1-terra` | `pro`, `flash`, `flash_lite` |
| Modes `low`, `medium`, `high` | oui | non, une seule table | oui |
| Effort réglé par étape | oui | oui | non |
| Nom de la table | [`claude-code.md`](skills/aiguillage/routing/claude-code.md) | [`codex.md`](skills/aiguillage/routing/codex.md) | [`antigravity.md`](skills/aiguillage/routing/antigravity.md) |

Le skill ne change ni le modèle ni l’effort de votre session. Pour une tâche qui n’est pas petite, son compte rendu vous dit, une fois dans la conversation, quand l’un des deux dépasse ce que la table recommande : l’effort dans Claude Code, le modèle dans Claude Code et Antigravity. Tous deux pèsent sur chaque réponse de la session.

## La table de répartition

L’agent lit la table de son outil à chaque lancement, puis vos réglages. Chaque ligne est une étape ; chaque case donne le modèle de cette étape, avec un effort dans Claude Code et Codex. Les trois tables ont les mêmes lignes, sous des noms anglais.

| Ligne | Ce qu’elle couvre |
|---|---|
| Plan (plan) | Découper le travail, l’ordonner, repérer les risques et les morceaux délicats |
| Delicate writing (écriture délicate) | Les lignes qui touchent à l’argent, à la sécurité, aux données personnelles, à la concurrence, à la migration de données ou à une interface publique déjà utilisée |
| Ordinary writing (écriture courante) | Le reste du code, quand le plan est clair |
| Mechanical writing (écriture mécanique) | Un motif répété dont la première occurrence est validée |
| Interface: design (interface : conception) | Une maquette réelle : feuille de style et balisage de chaque écran et de chaque état |
| Interface: wiring (interface : câblage) | Brancher la maquette : état, appels, navigation, chargement, erreurs |
| Interface: visual check (interface : contrôle visuel) | Ouvrir les écrans dans le navigateur et relever les écarts avec la maquette |
| Tests: writing (tests : écriture) | Choisir quoi tester et les cas limites |
| Tests: running (tests : exécution) | Lancer, compter, rapporter les échecs sans les corriger |
| Code search (recherche dans le code) | Trouver où se trouve quelque chose |
| Review (relecture) | Chercher les défauts dans le diff |
| Diagnosis (diagnostic) | Trouver la cause d’un échec qui résiste, sans rien modifier |

Les autres réglages :

| Réglage | Sens | Outils |
|---|---|---|
| Default mode (mode par défaut) | Le mode utilisé quand vous n’en nommez aucun | Claude Code, Antigravity |
| Recommended session (session conseillée) | Le modèle et l’effort conseillés pour la session principale dans chaque mode | Claude Code, Antigravity |
| Review: timing (relecture : moment) | Le moment de la relecture : à la fin, ou aussi après chaque morceau délicat | tous |
| Parallel agents (agents en parallèle) | Le nombre maximal de sous-agents qui travaillent en même temps ; `0` garde tout le travail dans la session, sauf la relecture d’un changement délicat | tous |
| Tries before moving up (essais avant de monter) | Le nombre d’échecs sur un morceau avant de monter à un modèle plus fort | tous |
| Move-up ceiling (plafond de montée) | Le modèle et l’effort les plus forts que l’agent peut atteindre en montant | tous |
| Journal (journal) | Si chaque lancement laisse sa conception et son journal dans le projet : `on` ou `off` | tous |

## Régler la table

Demandez-le à l’agent, ou écrivez votre fichier de réglages à la main. La commande `config` accepte les noms de lignes en français.

| Commande | Effet |
|---|---|
| `/aiguillage config` | Affiche la table en vigueur et le mode par défaut, et signale ce que vos réglages et le projet remplacent |
| `/aiguillage config mode = high` | Change le mode par défaut |
| `/aiguillage config low écriture courante = sonnet medium` | Modifie une case de la table |
| `/aiguillage config agents en parallèle = 2` | Modifie l’un des autres réglages |
| `/aiguillage config project <changement>` | Fait le changement pour le projet courant seulement |
| `/aiguillage config journal` | Affiche ce que le journal dit de chaque étape et de chaque modèle |
| `/aiguillage config journal = off` | Cesse de garder la conception et le journal de chaque lancement |

Avec Antigravity, une case ne contient qu’un modèle : `/aiguillage config low écriture courante = flash`. Avec Codex, il n’y a pas de mode : `$aiguillage config écriture courante = gpt-6.2-sol high`.

Un changement est écrit hors du dossier du skill, dans un fichier au nom de votre outil (`<tool>` vaut `claude-code`, `codex` ou `antigravity`) :

| Fichier | S’applique à |
|---|---|
| `~/.aiguillage/<tool>.md` | Tous vos projets |
| `.aiguillage/<tool>.md`, à la racine d’un projet | Ce projet, après `config project` |

Le fichier du projet l’emporte sur le vôtre, et le vôtre sur la table. Il ne contient que les lignes qu’il remplace, au format de la table. Avec Codex, il y a une seule colonne, `every run`. Versionnez le fichier d’un projet pour le partager avec votre équipe.

```markdown
# Aiguillage settings

- Default mode: high
- Journal: off

| Step | low | medium | high |
|---|---|---|---|
| Ordinary writing | sonnet medium | sonnet medium | sonnet high |

| Setting | low | medium | high |
|---|---|---|---|
| Parallel agents | 2 | 2 | 2 |
```

Les noms de modèles des tables sont ceux que chaque outil proposait quand elles ont été écrites. Remplacez-les, dans vos réglages, par ce que votre outil et votre abonnement proposent : `config` accepte les modèles listés en tête de la table, et tout autre modèle que l’outil propose. La liste va du moins cher au plus fort : c’est l’ordre dans lequel monte un morceau en échec. Un modèle hors de la liste n’a pas de rang : son morceau ne monte que par l’effort. Quand un modèle de la table manque dans votre outil, l’agent prend le plus proche et le dit dans son compte rendu.

## Mesurer

Les tables sont des réglages raisonnés, pas mesurés. Pour les régler sur des faits, trois choses aident.

### Le journal

Après chaque lancement, l’agent ajoute à `.aiguillage/journal.md`, dans le projet, une ligne par sous-agent et une pour la session. Le fichier est le même pour les trois outils. À côté, `.aiguillage/design.md` garde la conception de chaque lancement et sa raison.

| Colonne | Sens |
|---|---|
| `Date`, `Task`, `Mode`, `Step`, `Model`, `Effort` | Ce qui a tourné |
| `Tries` | Combien de fois l’agent a été mis au travail sur son morceau |
| `Corrected for` | Pourquoi le morceau n’a pas pu être gardé tel quel : `tests`, `review`, `brief` ou `user` |
| `Defects` | Les défauts que la relecture a confirmés ; pour un relecteur, confirmés sur signalés |
| `Tokens`, `Duration` | Quand l’outil les donne |
| `Result` | `ok` accepté dès le premier rendu, `fixed` après corrections, `failed`, ou `moved up` |

`/aiguillage config journal` le lit et affiche ces chiffres par étape et par modèle. Il signale les cases que les faits contredisent et ne modifie rien. Les anciens journaux restent lus.

Le journal contient ce que chaque sous-agent déclare, pas ce que la session principale a consommé. Versionnez-le pour partager les mesures avec votre équipe, ou ajoutez-le à votre `.gitignore`. Il en va de même du fichier de conception, qui décrit les risques de votre projet.

### La consommation réelle

Avec Claude Code, `scripts/measure.py` lit les transcripts que Claude Code garde sur votre machine et donne les chiffres réels d’un lancement, session principale comprise : jetons, cache, coût aux prix de la table, et durée, pour la session et pour chaque agent. Il n’écrit rien et n’envoie rien. Il demande Python 3.7 ou plus récent, sans rien d’autre à installer ; le skill lui-même fonctionne sans Python.

```sh
python3 ~/aiguillage/scripts/measure.py
python3 ~/aiguillage/scripts/measure.py --list
```

La première commande mesure le dernier lancement du skill dans ce projet, la seconde liste les sessions du projet. La sortie est du Markdown, avec des en-têtes en anglais. Voici le tableau principal d’un lancement et la ligne qui le suit, sur une session inventée : les chiffres sont un exemple, pas une mesure.

| Step             | What             | Model  | Effort | Calls | Input | Cache write | Cache read | Output |   Cost |    Time |
|------------------|------------------|--------|--------|------:|------:|------------:|-----------:|-------:|-------:|--------:|
| Session          |                  | opus   | high   |    52 |   104 |     201,000 |  3,420,000 | 26,800 |  $2.23 |  19 min |
| Code search      | export commandes | haiku  | low    |     9 |    18 |      41,000 |    210,000 |  3,900 | $0.009 |    50 s |
| Tests: writing   | cas de l’export  | sonnet | medium |    14 |    28 |      52,000 |    455,000 |  8,200 | $0.258 | 3.0 min |
| Ordinary writing | point d’export   | sonnet | medium |    31 |    62 |      88,000 |  1,640,000 | 24,500 | $0.629 | 7.0 min |
| Tests: running   | suite complète   | haiku  | medium |     6 |    12 |      39,000 |    120,000 |  2,100 | $0.007 |    40 s |
| Review           | diff de l’export | opus   | high   |    10 |    20 |      61,000 |    380,000 |  7,400 | $0.529 | 2.5 min |
| Total            |                  |        |        |   122 |   244 |     482,000 |  6,225,000 | 72,900 |  $3.66 |         |

The session itself is 61% of the cost ($2.23 of $3.66).

Le script compte désormais le cache au prix réel de chaque modèle ; les versions précédentes surestimaient, ne comparez donc pas leurs chiffres aux nouveaux.

Lancez-le depuis le dossier du projet où vous avez travaillé, ou nommez ce dossier avec `--project`. `~/aiguillage` désigne votre clone de ce dépôt. Le skill commence le nom de chaque agent par le nom de sa ligne dans la table : c’est ainsi que le script distingue les étapes. Les coûts sont des prix d’API : sous abonnement, ils servent à comparer des lancements, ce n’est pas une facture.

### Avec et sans le skill

Ni le journal ni une mesure seule ne disent ce qu’une tâche aurait coûté sans le skill. La suite rangée dans [`evals/`](evals/README.md), faite pour `claude plugin eval`, a deux parties : des cas de comportement, qui coûtent environ un dollar, et une comparaison des mêmes tâches avec et sans le skill. La comparaison coûte plusieurs dollars, payés par la personne qui la lance :

```sh
python3 evals/compare.py --max-cost 15
```

Nos premiers essais avec une session Opus, un de chaque côté sur deux tâches d’un petit projet, ont coûté environ trois fois plus cher avec le skill, qui découpait ces tâches. Il ne découpe plus les tâches courtes : les trois essais faits depuis ont coûté un peu moins du double du prix sans lui. Tous ont réussi les tests cachés, avec ou sans le skill. La relecture a confirmé des défauts à chaque essai, la plupart mineurs. Les longues tâches ne sont pas encore mesurées. Quelques essais prouvent peu : le même modèle n’écrit pas deux fois le même code.

## Limites

- Le skill règle le modèle des sous-agents qu’il lance, pas le modèle ni l’effort de votre session. Or la session est souvent la plus grande part du coût : elle relit toute la conversation à chaque réponse. Choisissez son modèle avant de commencer une tâche ; son effort peut baisser à tout moment.
- Déléguer a un coût : un sous-agent prend plusieurs réponses à la session (son brief, son rapport, son diff) en plus de son propre travail, et chaque passage de relais perd du détail. C’est pourquoi ce que la session peut finir vite reste dans la session.
- Les tables sont des réglages raisonnés, pas mesurés. Le journal sert à les corriger : voir [Mesurer](#mesurer).
- Les règles et la relecture réduisent le risque, elles ne remplacent pas un audit de sécurité. Elles guident les agents, elles ne les bloquent pas : ce qui ne doit jamais arriver demande un réglage de permission ou un hook de votre outil. Le skill n’installe aucun outil de sécurité : il lance ceux que votre projet a.
- Les repères de prix de [`claude-code.md`](skills/aiguillage/routing/claude-code.md) portent la date de leur relevé. Vérifiez-les avant de vous y fier.
- Gemini CLI trouve le skill dans `~/.agents/skills`, le dossier d’Antigravity, mais ce n’est pas testé.

## Contribuer

Une règle se change dans un seul fichier, et ce qui aide le plus, ce sont des résultats mesurés. Voir [CONTRIBUTING.md](CONTRIBUTING.md), en anglais ou en français.

## Licence

[MIT](LICENSE)
