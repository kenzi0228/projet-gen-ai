# Assistant Customer Success : un système génératif qui se mesure

Projet du cours IA générative (ECE, Data&IA APP), parcours Texte, thème « assistant métier ».

L'assistant aide un Customer Success Manager de Moodwork à répondre aux questions des clients RH et des
salariés sur l'offre : plateforme, formations, réseau de psychologues, confidentialité, études de cas.
Il est construit en quatre niveaux, et chaque niveau est mesuré avec le même protocole sur un jeu de
test de 40 cas écrit avant le niveau 1.

Auteurs : Mohamed Kenzi Lali et Yassine Soueid.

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

Campagne du 7 décembre 2026 : 40 cas, 3 essais par cas et par niveau, modèle `qwen2.5:3b`.

| Mesure | Niveau 0 | Niveau 1 | Niveau 2 | Niveau 3 |
|---|---:|---:|---:|---:|
| Exactitude des réponses | 18,3 % | 62,5 % | 58,3 % | 55,8 % |
| Recall@5 des passages | — | 88,3 % | 81,1 % | 75,0 % |
| Abstention correcte (cas sans réponse) | 100 % | 100 % | 86,7 % | 73,3 % |
| pass^3 | 17,5 % | 55,0 % | 47,5 % | 47,5 % |
| Tokens d'entrée par demande | 406 | 1 431 | 3 790 | 4 365 |
| Latence médiane par demande | 0,4 s | 1,0 s | 3,1 s | 3,6 s |

Le RAG apporte l'essentiel du gain. Avec ce petit modèle, l'agent et la recherche corrective n'améliorent
pas l'exactitude et coûtent environ trois fois plus de tokens. Le tableau complet, la comparaison cas par
cas et les variantes du niveau 1 sont dans `rapport/tableau_resultats.md`, les erreurs de chaque niveau
dans `rapport/erreurs.md`.

## Installation

Prérequis : Python 3.9 ou plus, et [Ollama](https://ollama.com) pour faire tourner le LLM en local,
sans GPU et sans coût.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows ; sous macOS et Linux : source .venv/bin/activate
pip install -r requirements.txt

ollama pull qwen2.5:3b          # le LLM des quatre niveaux
ollama pull bge-m3              # les embeddings, multilingues

python scripts/verifier_installation.py
```

Les résultats du dépôt ont été produits avec `qwen2.5:3b` sur un ordinateur portable (RTX 3050, 4 Go) :
le modèle tient entièrement sur la carte graphique, et les embeddings tournent sur le processeur
(`[embeddings.options]` dans `config.toml`). Le modèle se change dans `config.toml`. Tout modèle Ollama
qui gère les appels d'outils convient ; `qwen2.5:7b` dépasse 4 Go de mémoire graphique et mettait près de
50 secondes par réponse au niveau 1 sur cette machine. Une
API compatible OpenAI (Mistral, OpenAI, Groq) fonctionne aussi : `fournisseur = "openai"`, la clé dans la
variable d'environnement `LLM_API_KEY`, et les prix dans `[cout]` pour que le coût soit calculé.

## Tout relancer

```bash
python scripts/collecter_corpus.py       # 1. pages publiques -> data/corpus/pages.jsonl
python scripts/construire_index.py       # 2. passages et embeddings -> data/index/
python scripts/verifier_jeu_de_test.py   # 3. contrôle du jeu de test contre le corpus
python run_eval.py                       # 4. les quatre niveaux, 3 essais par cas -> results.csv
python eval.py                           # 5. recalcule chaque chiffre -> rapport/
```

Les étapes 1 et 2 ne sont à refaire que si le corpus change. `run_eval.py` écrit une ligne par essai et
reprend une campagne interrompue là où elle s'est arrêtée. `eval.py` n'appelle jamais le LLM : il
recalcule tous les chiffres du rapport à partir de `results.csv`, du jeu de test et de l'index.

Pour essayer à la main ou pour la démonstration :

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

L'exactitude est jugée par des règles, sans LLM juge : chaque chiffre se recalcule à l'identique. La
fidélité est une mesure lexicale : elle repère les chiffres et les termes absents des passages, pas les
contresens. `eval.py` produit aussi la comparaison cas par cas entre niveaux (cas améliorés et dégradés)
et la liste des erreurs de chaque niveau avec un premier diagnostic (`rapport/erreurs.md`).

Une variante d'un niveau se mesure de la même façon, un changement à la fois :

```bash
python run_eval.py --niveaux 1 --mode bm25 --variante bm25     # niveau 1 sans les embeddings
python run_eval.py --niveaux 1 --mode dense --variante dense   # niveau 1 sans BM25
```

## Structure du dépôt

```
config.toml              réglages : modèle, recherche, graines, prix
run_eval.py              lance les essais, écrit results.csv
eval.py                  recalcule les chiffres du rapport
results.csv              une ligne par essai (date, graine, réponse, passages, outils, tokens, latence)
jeu_de_test/             les 40 cas et leur journal
data/corpus/             pages collectées et manifeste de collecte
data/index/              passages découpés (les embeddings sont régénérés)
data/catalogue.json      fiches structurées : formations, études de cas, services
src/assistant/           le système : recherche, niveaux, agent, outils, métriques
scripts/                 collecte, index, contrôles, démonstration
tests/                   tests unitaires, sans réseau ni LLM
rapport/                 tableaux et listes d'erreurs produits par eval.py, plan de la vidéo
```

## Tests

```bash
python -m pytest
```

Les tests couvrent BM25 sur un cas calculé à la main, la fusion RRF, le découpage, l'extraction du
texte, la calculatrice, la confirmation avant tout ticket, la boucle d'agent, la recherche corrective,
chaque métrique et la chaîne complète `run_eval.py` puis `eval.py`, avec un faux LLM.

## Données et licence

Le corpus est constitué des pages publiques en français de moodwork.com listées par son sitemap. La
collecte respecte `robots.txt` et marque une pause d'une seconde entre deux pages. Les contenus restent
la propriété de Moodwalk (© tous droits réservés) et leur reproduction est soumise à son autorisation
écrite (CGU, article 3). Ils servent ici à des fins pédagogiques uniquement et ne doivent pas être
réutilisés en dehors de ce projet. Le corpus ne contient aucune donnée personnelle, aucune donnée client
et aucun document interne.

Le catalogue (`data/catalogue.json`) et le jeu de test ont été produits par l'équipe à partir de ces pages.
