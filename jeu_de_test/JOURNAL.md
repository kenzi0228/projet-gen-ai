# Journal du jeu de test

Le jeu de test (`cas.jsonl`) est écrit avant le premier essai du niveau 1 et n'est plus modifié ensuite.
Toute modification est datée et justifiée ici. `run_eval.py` inscrit l'empreinte SHA-256 du fichier dans
chaque ligne de `results.csv`, et `eval.py` signale tout essai réalisé avec une autre version.

| Date | Modification | Justification |
|---|---|---|
| 2026-12-07 | Création des 40 cas : 20 avec réponse dans les documents (D01 à D20), 10 multi-étapes (M01 à M10), 5 sans réponse (S01 à S05), 5 ambigus (A01 à A05). | Version initiale, écrite à partir des pages publiques, avant tout essai. |
| 2026-12-07 | M09 : la seconde moitié de la question porte désormais sur le délai moyen de rendez-vous (48 h) au lieu des numéros d'urgence. | Contrôle contre le corpus, avant tout essai : les numéros d'urgence figurent dans le pied de page du site, que la collecte ne garde pas. |
| 2026-12-07 | D15 : la question précise « selon la politique de confidentialité ». | Contrôle contre le corpus, avant tout essai : la page Cookies donne une autre durée (13 mois) que la politique de confidentialité et les CGS (14 jours). |
| 2026-12-07 | D01, M01, M10 : la formation et le communiqué sont nommés explicitement. | Contrôle contre le corpus, avant tout essai : un second communiqué annonce 1 h 30 pour la même formation, contre 1 h 20 sur la page Formations. |
| 2026-12-07 | S05 : le numéro du contact presse est ajouté aux réponses interdites. | Contrôle contre le corpus, avant tout essai : ce numéro figure dans les communiqués et n'est pas celui de la ligne d'écoute. |

## Contrôle avant le premier essai

`python scripts/verifier_jeu_de_test.py` vérifie chaque cas contre le corpus collecté : passages attendus
présents dans l'index, éléments de réponse présents dans les pages citées, fiches du catalogue confirmées
par leur page source. Les corrections issues de ce contrôle sont faites avant le premier essai et notées
dans le tableau ci-dessus.
