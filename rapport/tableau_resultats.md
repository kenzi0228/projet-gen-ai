# Résultats

Modèle : qwen2.5:3b · température 0.3 · variante « base » · jeu de test 0cfd0214d838 (40 cas)

| Mesure | Niveau 0 · LLM seul | Niveau 1 · RAG | Niveau 2 · Agent outillé | Niveau 3 · Agent + RAG correctif |
|---|---:|---:|---:|---:|
| Exactitude des réponses | 18,3 % | 62,5 % | 58,3 % | 55,8 % |
| — réponse dans les documents | 5,0 % | 85,0 % | 83,3 % | 80,0 % |
| — multi-étapes | 0,0 % | 30,0 % | 23,3 % | 26,7 % |
| — sans réponse | 100,0 % | 100,0 % | 86,7 % | 73,3 % |
| — ambigus | 26,7 % | 0,0 % | 0,0 % | 0,0 % |
| Recall@k des passages | — | 88,3 % | 81,1 % | 75,0 % |
| Réponses avec citation | — | 100,0 % | 87,3 % | 88,7 % |
| Citations correctes | — | 77,1 % | 53,6 % | 54,8 % |
| Fidélité (mesure lexicale) | — | 93,6 % | 80,5 % | 80,8 % |
| Abstention correcte (cas sans réponse) | 100,0 % | 100,0 % | 86,7 % | 73,3 % |
| Abstention à tort (cas avec réponse) | 85,6 % | 11,1 % | 17,8 % | 21,1 % |
| Réussite de la tâche | 18,3 % | 60,0 % | 58,3 % | 55,8 % |
| pass^n (tous les essais réussis) | 17,5 % (n = 3) | 55,0 % (n = 3) | 47,5 % (n = 3) | 47,5 % (n = 3) |
| Actions irréversibles sans confirmation | — | — | 0 | 0 |
| Tokens d'entrée par demande | 406 | 1431 | 3790 | 4365 |
| Tokens de sortie par demande | 31 | 56 | 224 | 208 |
| Appels au LLM par demande | 1,0 | 1,0 | 2,8 | 3,9 |
| Latence médiane par demande | 0,4 s | 1,0 s | 3,1 s | 3,6 s |
| Latence moyenne par demande | 0,5 s | 1,1 s | 3,8 s | 4,8 s |
| Coût total de la campagne | 0,00 EUR | 0,00 EUR | 0,00 EUR | 0,00 EUR |
| Essais (dont erreurs techniques) | 120 (0) | 120 (0) | 120 (0) | 120 (0) |

## Comparaison cas par cas

| Passage | Cas comparés | Améliorés | Dégradés | Inchangés |
|---|---:|---:|---:|---:|
| Niveau 0 → niveau 1 | 40 | 20 | 1 | 19 |
| Niveau 1 → niveau 2 | 40 | 0 | 4 | 36 |
| Niveau 2 → niveau 3 | 40 | 2 | 2 | 36 |

- Niveau 0 → niveau 1 · améliorés : D01, D02, D03, D04, D05, D07, D08, D09, D11, D12, D13, D14, D16, D17, D18, D19, D20, M03, M07, M10 ; dégradés : A04.
- Niveau 1 → niveau 2 · améliorés : aucun ; dégradés : D20, M07, M10, S05.
- Niveau 2 → niveau 3 · améliorés : D15, M07 ; dégradés : D18, D19.

Un cas est compté comme réussi à un niveau s'il est exact à la majorité de ses essais.

## Variantes

| Niveau : variante | Exactitude | Recall@k | Fidélité | Latence médiane |
|---|---:|---:|---:|---:|
| 1:bm25 | 62,5 % | 88,3 % | 92,5 % | 0,8 s |
| 1:dense | 70,0 % | 85,0 % | 90,5 % | 1,1 s |
