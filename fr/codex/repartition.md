# Répartition des modèles Codex

| Étape | Modèle | Effort |
|---|---|---|
| Plan | gpt-6.2-astra | high |
| Écriture délicate | gpt-6.2-astra | high |
| Écriture courante | gpt-6.2-sol | high |
| Écriture mécanique | gpt-6.1-terra | low |
| Conception de l’interface | gpt-6.2-astra | high |
| Câblage de l’interface | gpt-6.2-sol | high |
| Contrôle visuel | gpt-6.1-terra | high |
| Écriture des tests | gpt-6.2-sol | medium |
| Exécution des tests | gpt-6.1-terra | low |
| Recherche dans le code | gpt-6.1-terra | low |
| Relecture | gpt-6.2-astra | high |
| Diagnostic | gpt-6.2-astra | high |

## Limites

| Réglage | Valeur |
|---|---|
| Agents en parallèle | 3 |
| Essais avant de monter | 2 |
| Journal | on |

Pour un morceau en échec, monte de `gpt-6.1-terra` à `gpt-6.2-sol`, puis à `gpt-6.2-astra`, en conservant l’effort s’il est disponible. Au dernier modèle, ou pour un modèle personnalisé hors de cette liste, monte d’un cran parmi les efforts qu’il accepte, dans l’ordre `low`, `medium`, `high`, `xhigh`, `max`, `ultra`. Utilise uniquement les combinaisons offertes par la session.
