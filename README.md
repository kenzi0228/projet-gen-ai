# Assistant Customer Success : un système génératif qui se mesure

Projet du cours IA générative (ECE, Data&IA APP), parcours Texte, thème « assistant métier ».

Auteurs : Mohamed Kenzi Lali et Yassine Soueid.

L'assistant aide un Customer Success Manager de Moodwork à répondre aux questions des clients RH et des
salariés sur l'offre : plateforme, formations, réseau de psychologues, confidentialité, études de cas.
Il est construit en quatre niveaux, et chaque niveau est mesuré avec le même protocole sur un jeu de
test de 40 cas écrit avant le niveau 1.

## Les quatre niveaux

| Niveau | Ce qu'il ajoute | Code |
|---|---|---|
| 0 · LLM seul | La référence : le LLM et le prompt système, sans document ni outil | `src/assistant/niveaux.py` |
| 1 · RAG | Recherche hybride (BM25 + embeddings, fusion RRF), passages numérotés, citations, droit de répondre « je ne sais pas » | `recherche.py`, `bm25.py`, `fusion.py` |
| 2 · Agent outillé | Quatre outils : recherche du niveau 1, catalogue, calculatrice, création de ticket avec confirmation | `agent.py`, `outils.py` |
| 3 · RAG correctif (CRAG) | Le LLM note les passages retrouvés, reformule et relance la recherche si besoin, ne transmet que les passages utiles | `crag.py` |

Le modèle, la température et le prompt système (`src/assistant/prompts.py`) sont identiques aux quatre
niveaux : un seul élément change d'un niveau au suivant.

Composants écrits sans framework : BM25 (`bm25.py`), fusion RRF (`fusion.py`), boucle d'agent
(`agent.py`), client LLM (`llm.py`, avec `requests` seulement) et toutes les métriques (`metriques.py`).
Le projet n'utilise ni LangChain ni LlamaIndex.

## Résultats

Campagne du 7 décembre 2026 : 40 cas, 3 essais par cas et par niveau, soit 480 essais sans erreur
technique. Modèle `qwen2.5:3b` en local, corpus de 175 pages et 1 622 passages.

| Mesure | Niveau 0 | Niveau 1 | Niveau 2 | Niveau 3 |
|---|---:|---:|---:|---:|
| Exactitude des réponses | 18,3 % | 62,5 % | 58,3 % | 55,8 % |
| Recall@5 des passages | — | 88,3 % | 81,1 % | 75,0 % |
| Citations correctes | — | 77,1 % | 53,6 % | 54,8 % |
| Abstention correcte (cas sans réponse) | 100 % | 100 % | 86,7 % | 73,3 % |
| pass^3 | 17,5 % | 55,0 % | 47,5 % | 47,5 % |
| Actions irréversibles sans confirmation | — | — | 0 | 0 |
| Tokens d'entrée par demande | 406 | 1 431 | 3 790 | 4 365 |
| Latence médiane par demande | 0,4 s | 1,0 s | 3,1 s | 3,6 s |

- **Le RAG apporte l'essentiel** : +44 points d'exactitude, 20 cas améliorés et 1 dégradé.
- **L'agent n'améliore pas l'exactitude** avec ce petit modèle : aucun cas amélioré, 4 dégradés, pour
  2,6 fois plus de tokens d'entrée. Ce qu'il ajoute, ce sont les actions, toujours après confirmation.
- **La recherche corrective non plus** : 2 cas gagnés, 2 perdus. Le même petit modèle juge la pertinence
  des passages et écarte parfois le bon.

Variantes du niveau 1, un changement à la fois :

| Recherche | Exactitude | Recall@5 |
|---|---:|---:|
| Hybride (BM25 + embeddings, fusion RRF) | 62,5 % | 88,3 % |
| BM25 seul | 62,5 % | 88,3 % |
| Embeddings seuls | 70,0 % | 85,0 % |

Le tableau complet et la comparaison cas par cas sont dans `rapport/tableau_resultats.md`, les erreurs
de chaque niveau dans `rapport/erreurs.md`.

## Installation

Prérequis : Python 3.9 ou plus.

```bash
git clone https://github.com/kenzi0228/projet-gen-ai.git
cd projet-gen-ai
python -m venv .venv
.venv\Scripts\activate          # Windows ; sous macOS et Linux : source .venv/bin/activate
pip install -r requirements.txt
```

## Recalculer les chiffres

```bash
python eval.py
python scripts/tracer_resultats.py
```

`eval.py` n'appelle jamais le LLM : il recalcule chaque chiffre à partir de `results.csv`, du jeu de test
et des passages, puis réécrit les fichiers de `rapport/`. Ni Ollama ni carte graphique ne sont nécessaires.
La seconde commande lit `rapport/resultats.json` et crée trois figures PNG dans `rapport/figures/` pour comparer l’exactitude, le coût et la qualité du RAG.

## Relancer la campagne

Il faut [Ollama](https://ollama.com), qui fait tourner le LLM en local et sans coût.

```bash
ollama pull qwen2.5:3b                    # le LLM des quatre niveaux
ollama pull bge-m3                        # les embeddings, multilingues
python scripts/verifier_installation.py

python scripts/construire_index.py        # recalcule les embeddings, qui ne sont pas versionnés
python run_eval.py --resultats relance.csv
python eval.py --resultats relance.csv --sortie rapport_relance
```

`run_eval.py` écrit une ligne par essai et reprend une campagne interrompue là où elle s'est arrêtée :
sans `--resultats`, il ne refait donc aucun des essais déjà présents dans `results.csv`. La campagne
complète a duré une vingtaine de minutes sur un ordinateur portable (RTX 3050, 4 Go).

Le modèle se règle dans `config.toml`. Tout modèle Ollama qui gère les appels d'outils convient.
`qwen2.5:3b` a été retenu parce qu'il tient entièrement dans 4 Go de mémoire graphique ; `qwen2.5:7b` les
dépasse et mettait près de 50 secondes par réponse au niveau 1 sur cette machine. Une API compatible
OpenAI (Mistral, OpenAI, Groq) fonctionne aussi : `fournisseur = "openai"`, la clé dans la variable
d'environnement `LLM_API_KEY`, et les prix dans `[cout]` pour que le coût soit calculé.

Pour repartir du site tel qu'il est aujourd'hui :

```bash
python scripts/collecter_corpus.py        # pages publiques -> data/corpus/pages.jsonl
python scripts/construire_index.py
python scripts/verifier_jeu_de_test.py    # le site a pu changer : contrôle du jeu de test
```

## Démonstration

```bash
python scripts/demo.py --question "Que peut voir l'employeur des résultats d'un salarié ?"
python scripts/demo.py --niveau 2
```

La première commande pose la même question aux quatre niveaux, la seconde ouvre une conversation avec
un niveau. La création d'un ticket demande une confirmation au clavier.

## Protocole d'évaluation

Le jeu de test (`jeu_de_test/cas.jsonl`) compte 40 cas : 20 dont la réponse est dans les documents,
10 multi-étapes (plusieurs recherches ou outils, dont deux avec création de ticket), 5 sans réponse et
5 ambigus. Chaque cas donne la demande, la réponse attendue et les passages qui la contiennent. Il a été
écrit avant le niveau 1 ; `jeu_de_test/JOURNAL.md` date et justifie toute modification, et l'empreinte
du fichier est inscrite dans chaque ligne de `results.csv`.

Chaque cas est joué trois fois par niveau, avec les graines 1, 2 et 3.

| Mesure | Niveaux | Définition |
|---|---|---|
| Exactitude | 0 à 3 | Tous les éléments attendus sont dans la réponse ; pour un cas sans réponse, le système s'abstient ; pour un cas ambigu, il demande une précision |
| Recall@k | 1 à 3 | Part des informations attendues présentes dans les passages transmis au LLM (k = 5) |
| Citations | 1 à 3 | Part des réponses qui citent un passage, et part des citations qui renvoient à un passage attendu |
| Fidélité | 1 à 3 | Part des phrases de la réponse dont les mots et tous les nombres figurent dans les passages fournis |
| Abstention | 0 à 3 | Abstention correcte sur les cas sans réponse, abstention à tort sur les autres |
| Réussite, pass^3 | 0 à 3 | Réponse exacte et action conforme ; pass^3 = cas réussis aux trois essais |
| Coût | 0 à 3 | Tokens d'entrée et de sortie, appels au LLM et latence par demande |

`eval.py` produit aussi la comparaison cas par cas entre niveaux et la liste des erreurs de chaque niveau,
avec un premier diagnostic.

Une variante d'un niveau se mesure de la même façon :

```bash
python run_eval.py --niveaux 1 --mode bm25 --variante bm25     # niveau 1 sans les embeddings
python run_eval.py --niveaux 1 --mode dense --variante dense   # niveau 1 sans BM25
```

## Limites

- **Un seul petit modèle.** Les conclusions sur l'agent et la recherche corrective valent pour
  `qwen2.5:3b`. Un modèle plus grand reste à mesurer.
- **Un juge par règles.** L'exactitude est jugée sans LLM, donc à l'identique à chaque calcul, mais la
  règle d'abstention accepte une réponse qui dit « je ne sais pas » puis ajoute une affirmation fausse.
  L'abstention des niveaux 2 et 3 est plutôt surestimée.
- **Une fidélité lexicale.** Elle repère les nombres et les termes absents des passages, pas les contresens.
- **De petits nombres.** Un cas pèse 2,5 points : les écarts entre les niveaux 1, 2 et 3 représentent
  quelques essais sur 120.

## Structure du dépôt

```
config.toml              réglages : modèle, recherche, graines, prix
run_eval.py              lance les essais, écrit results.csv
eval.py                  recalcule les chiffres du rapport
results.csv              une ligne par essai (date, graine, réponse, passages, outils, tokens, latence)
jeu_de_test/             les 40 cas et leur journal
data/corpus/             pages collectées et manifeste de collecte
data/index/              passages découpés
data/catalogue.json      fiches structurées : formations, études de cas, services
src/assistant/           le système : recherche, niveaux, agent, outils, métriques
scripts/                 collecte, index, contrôles, démonstration
tests/                   tests unitaires, sans réseau ni LLM
rapport/                 tableaux et listes d'erreurs produits par eval.py, plan de la vidéo
rapport/figures/          figures PNG produites par tracer_resultats.py
```

## Tests

```bash
python -m pytest
```

Les tests couvrent BM25 sur un cas calculé à la main, la fusion RRF, le découpage, l'extraction du
texte, la calculatrice, la confirmation avant tout ticket, la boucle d'agent, la recherche corrective,
chaque métrique et la chaîne complète `run_eval.py` puis `eval.py`, avec un faux LLM.

## Données et licence

Le corpus est constitué des pages publiques en français de moodwork.com listées par son sitemap,
collectées le 7 décembre 2026. La collecte respecte `robots.txt` et marque une pause d'une seconde entre
deux pages. Les contenus restent la propriété de Moodwalk (© tous droits réservés) : ils sont reproduits
ici avec l'autorisation de l'entreprise, à des fins pédagogiques uniquement, et ne doivent pas être
réutilisés en dehors de ce projet. Le corpus ne contient que des pages publiques : aucune donnée client,
aucun document interne.

Le catalogue (`data/catalogue.json`) et le jeu de test ont été construits pour ce projet à partir de
ces pages.
