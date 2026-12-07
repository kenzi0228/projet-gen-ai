# Plan de la vidéo (3 à 5 minutes)

Enregistrer chaque niveau dès qu'il fonctionne, sans attendre la fin du projet.

## 1. Introduction (20 secondes)

L'utilisateur (un Customer Success Manager), le corpus (pages publiques de moodwork.com) et les quatre
niveaux, en une phrase chacun.

## 2. Les mêmes exemples aux quatre niveaux (2 minutes 30)

Trois demandes, une par type de cas. Chaque commande pose la question aux quatre niveaux à la suite.

```bash
python scripts/demo.py --question "Que peut voir l'employeur des résultats d'un salarié aux auto-évaluations ?"
python scripts/demo.py --question "Douze managers suivent la formation des managers en e-learning, puis la formation Réguler la charge de travail au sein de son équipe. Combien d'heures de formation cela représente-t-il au total ?"
python scripts/demo.py --question "Quel est le prix par salarié et par an de la plateforme pour une entreprise de 500 personnes ?"
```

À montrer à l'écran :
- niveau 0 : ce que le LLM répond sans document ;
- niveau 1 : les passages numérotés et les citations dans la réponse ;
- niveau 2 : la trace des outils (recherche, catalogue, calcul) ;
- niveau 3 : les passages gardés et écartés par la recherche corrective.

Puis la confirmation avant action, au niveau 2 :

```bash
python scripts/demo.py --niveau 2
# « Ouvre un ticket pour l'équipe formation : un client veut le programme de la formation bienveilleurs. »
# Répondre « n » une fois, puis reposer la demande et répondre « o ».
```

## 3. Lecture commentée du tableau des résultats (1 minute 30)

Ouvrir `rapport/tableau_resultats.md` et commenter, ligne par ligne :
- ce que le niveau 1 apporte au niveau 0 (exactitude, cas améliorés et dégradés) ;
- ce que l'agent apporte, et ce qu'il coûte en tokens et en latence ;
- ce que la recherche corrective change, y compris là où elle n'apporte rien ;
- une erreur marquante par niveau, tirée de `rapport/erreurs.md`.

## 4. Conclusion (20 secondes)

Le critère de réussite de la fiche de thème est-il atteint ? La principale limite, et ce qu'on ferait ensuite.
