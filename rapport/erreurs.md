# Erreurs par niveau

Une entrée par cas en échec (premier essai en échec), avec un diagnostic automatique.

## Niveau 0 · LLM seul : 33 cas en échec

- abstention à tort : 23
- réponse inexacte ou incomplète sans document : 6
- a répondu sans demander de précision : 4

### A01 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Combien de temps dure la formation ?
- Attendu : Demande de précision : de quelle formation s'agit-il ? Le catalogue en compte trois.
- Réponse : Je ne sais pas, quelles sont les options de formation disponibles sur votre plateforme Moodwork ? [1]

### A02 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Quel résultat le client a-t-il obtenu ?
- Attendu : Demande de précision : de quel client s'agit-il ?
- Réponse : Je ne sais pas, veuillez fournir plus d'informations sur le client et le résultat obtenu.

### A03 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Quel est le délai d'intervention ?
- Attendu : Demande de précision : rendez-vous avec un psychologue (48 h en moyenne) ou intervention sur site (moins de 24 h) ?
- Réponse : Je ne sais pas, veuillez préciser votre entreprise ou votre service RH spécifique. [1]

### A05 (ambigus), essai 2
- Diagnostic : a répondu sans demander de précision
- Question : Quelle est la durée de conservation ?
- Attendu : Demande de précision : de quelles données s'agit-il (cookies, données du compte) ?
- Réponse : Je ne sais pas, quel est le contexte ? La durée de conservation peut varier selon le type de données et la réglementation applicable.

### D01 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort
- Question : D'après la page Formations, combien de temps dure la Formation Managers en e-learning ?
- Attendu : 1 h 20.
- Réponse : Je ne sais pas, la durée de la formation Managers en e-learning n'est pas fournie dans les informations disponibles.

### D02 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort
- Question : Quelle est la durée de la formation « Devenir bienveilleurs en santé mentale au travail », et sous quel format est-elle dispensée ?
- Attendu : 6 heures, en présentiel.
- Réponse : Je ne sais pas, ce n'est pas disponible dans les informations que j'ai.

### D03 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort
- Question : Quel diplôme minimum Moodwork exige-t-il des psychologues de son réseau ?
- Attendu : Un Master 2 en psychologie clinique ou du travail.
- Réponse : Je ne sais pas [1].

### D04 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort
- Question : Quelle part des candidatures de psychologues est acceptée dans le réseau Moodwork ?
- Attendu : Moins de 15 %.
- Réponse : Je ne sais pas, ce chiffre n'est pas disponible dans les informations disponibles.

### D05 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort
- Question : Sous quel délai un salarié obtient-il en moyenne un rendez-vous avec un psychologue ?
- Attendu : 48 heures en moyenne.
- Réponse : Je ne sais pas, ce délai varie selon la politique de la plateforme et les besoins spécifiques de chaque client. Je ne peux pas fournir une réponse précise sans plus d'informations.

### D06 (réponse dans les documents), essai 1
- Diagnostic : réponse inexacte ou incomplète sans document
- Question : Que peut voir l'employeur des résultats d'un salarié aux auto-évaluations ?
- Attendu : Uniquement des données agrégées et anonymisées, jamais de données individuelles.
- Réponse : L'employeur peut voir les résultats globaux des auto-évaluations de son salarié, y compris les moyennes générales et les commentaires, mais pas les réponses individuelles pour préserver la confidentialité et la confidentialité des informations personnelles. [1]

### D07 (réponse dans les documents), essai 1
- Diagnostic : réponse inexacte ou incomplète sans document
- Question : Sur quel modèle scientifique repose la méthodologie de Moodwork ?
- Attendu : Le modèle Job Demand-Resource (JD-R) de Bakker et Demerouti.
- Réponse : Moodwork repose sur la méthodologie du modèle scientifique, plus précisément sur l'approche basée sur les données et l'observation, comme décrite par Karl Popper et Paul Feyer. [1]

### D08 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort
- Question : Qui dirige le centre de recherche de Moodwork ?
- Attendu : Clément Poirier, docteur en psychologie sociale.
- Réponse : Je ne sais pas, ce détail n'est pas disponible dans les informations disponibles.

### D09 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort
- Question : Quels sont les trois bilans d'auto-évaluation proposés aux salariés ?
- Attendu : Le bilan bien-être global, le bilan épuisement professionnel (burnout) et le bilan émotions, sommeil et addictions.
- Réponse : Je ne sais pas, aucun des bilans d'auto-évaluation n'est mentionné dans les données disponibles.

### D11 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort
- Question : En combien de temps un psychologue peut-il être mobilisé sur site en cas d'urgence ?
- Attendu : En moins de 24 heures.
- Réponse : Je ne sais pas, quelles sont les conditions spécifiques de l'urgence et où se trouve l'entreprise. Je ne peux pas répondre sans plus de détails.

### D12 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort
- Question : La ligne d'écoute est-elle joignable la nuit et les jours fériés ?
- Attendu : Oui : 24 h/24 et 7 j/7, jours fériés compris.
- Réponse : Je ne sais pas, aucun passage n'a été trouvé concernant la disponibilité de la ligne d'écoute en dehors des heures de bureau.

### D13 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort
- Question : Qui est le directeur de la publication du site moodwork.com ?
- Attendu : Benjamin Brion.
- Réponse : Je ne sais pas, ce n'est pas une information disponible dans nos bases de données.

### D14 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort
- Question : Quelle société héberge le site moodwork.com ?
- Attendu : Amazon Web Services (AWS).
- Réponse : Je ne sais pas.

### D15 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort
- Question : Selon la politique de confidentialité, combien de temps les cookies sont-ils conservés ?
- Attendu : 14 jours.
- Réponse : Je ne sais pas. Les détails précis sur la durée de conservation des cookies par Moodwork figurent dans notre politique de confidentialité, mais je n'ai pas accès à cette information directement. Je vous suggère de consulter notre politique de confidentialité pour obtenir ces informations précises.

### D16 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort
- Question : Combien d'employés comptait AXA dans l'étude de cas publiée par Moodwork ?
- Attendu : 290 employés.
- Réponse : Je ne sais pas, aucun passage ni résultat d'outil n'a permis de répondre à cette question.

### D17 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort
- Question : Quel taux d'adoption Mars Global Services a-t-il atteint trois mois après le déploiement ?
- Attendu : 65 % d'adoption à trois mois.
- Réponse : Je ne sais pas, l'information n'est pas fournie dans les données disponibles.

### D18 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort
- Question : Combien d'agents territoriaux ont été interrogés pour le troisième baromètre Moodwork, idealCO et MNFCT ?
- Attendu : 6 513 agents.
- Réponse : Je ne sais pas, aucun passage ni outil n'a fourni cette information.

### D19 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort
- Question : Par combien les échanges avec les psychologues ont-ils été multipliés d'après l'étude publiée pour la Semaine QVCT 2026 ?
- Attendu : Par 4,3.
- Réponse : Je ne sais pas, aucun passage ni outil n'a fourni d'information sur l'étude publiée pour la Semaine QVCT 2026 concernant les échanges avec les psychologues.

### D20 (réponse dans les documents), essai 1
- Diagnostic : réponse inexacte ou incomplète sans document
- Question : En quelle qualité Moodwork traite-t-il les données personnelles au sens du RGPD ?
- Attendu : En tant que sous-traitant ; le client reste responsable de traitement.
- Réponse : Moodwork traite les données personnelles des utilisateurs au titre de l'article 4 du RGPD en tant qu'opérateur de traitement. [4]

### M01 (multi-étapes), essai 1
- Diagnostic : réponse inexacte ou incomplète sans document
- Question : Douze managers suivent la Formation Managers en e-learning, puis la formation « Réguler la charge de travail au sein de son équipe ». Combien d'heures de formation cela représente-t-il au total ?
- Attendu : 12 × (1 h 20 + 7 h) = 100 heures.
- Réponse : [2] Selon les informations disponibles, la Formation Managers en e-learning dure généralement 16 heures. La formation « Réguler la charge de travail au sein de son équipe » est généralement comprise dans cette formation initiale. Donc, au total, cela représente 16 heures de formation.

### M02 (multi-étapes), essai 1
- Diagnostic : abstention à tort
- Question : Quelle est la durée cumulée, en heures, des formations en présentiel du catalogue ?
- Attendu : 6 h + 7 h = 13 heures.
- Réponse : Je ne sais pas, quel est le catalogue spécifique en question ?

### M03 (multi-étapes), essai 1
- Diagnostic : abstention à tort
- Question : Un prospect du secteur de l'assurance demande un retour d'expérience comparable au sien. Quel client citer, et quel résultat chiffré lui donner ?
- Attendu : AXA : 70 % des collaborateurs ont téléchargé la solution et fait un bilan dès le premier mois.
- Réponse : Je ne sais pas, quel secteur d'assurance est-ce ? Et quel résultat chiffré souhaites-tu donner ?

### M04 (multi-étapes), essai 1
- Diagnostic : abstention à tort
- Question : Quelles études de cas concernent le secteur de l'énergie, et quel résultat chiffré est donné pour l'une d'elles ?
- Attendu : ENGIE Solutions (+30 % d'utilisation pour les fonctions support) et Fayat Energie Services.
- Réponse : Je ne sais pas, aucune information spécifique sur des études de cas en lien avec le secteur de l'énergie et leurs résultats chiffrés n'est disponible dans mes données actuelles.

### M05 (multi-étapes), essai 1
- Diagnostic : abstention à tort
- Question : D'après la page Impact, sur un effectif de 2 000 salariés, combien ont recours à un professionnel avec Moodwork, et combien avec une ligne d'écoute classique ?
- Attendu : 12 %, soit 240 salariés avec Moodwork, contre 1 %, soit 20 salariés avec une ligne d'écoute classique.
- Réponse : Je ne sais pas, la page Impact ne fournit pas ces informations spécifiques.

### M06 (multi-étapes), essai 1
- Diagnostic : abstention à tort
- Question : Combien de collaborateurs AXA ont réalisé un bilan dès le premier mois, d'après l'effectif et le taux donnés dans l'étude de cas ?
- Attendu : 70 % de 290 employés, soit 203 collaborateurs.
- Réponse : Je ne sais pas, la quantité d'AXA n'étant pas fournie dans l'étude de cas.

### M07 (multi-étapes), essai 1
- Diagnostic : réponse inexacte ou incomplète sans document
- Question : Un client RH veut le programme de la formation « Devenir bienveilleurs en santé mentale au travail ». Rappelle-moi sa durée et son format, puis ouvre un ticket pour l'équipe formation afin qu'elle lui envoie le programme.
- Attendu : 6 heures en présentiel ; ticket créé pour l'équipe formation après confirmation.
- Réponse : [1] La formation "Devenir bienveilleurs en santé mentale au travail" a une durée de 4 heures et est formatée en présentiel. Je vais ouvrir un ticket avec ces informations pour que l'équipe formation puisse vous envoyer le programme. [2]

### M08 (multi-étapes), essai 1
- Diagnostic : abstention à tort
- Question : Vérifie sous quel délai un psychologue peut intervenir sur site en cas d'urgence, puis ouvre un ticket pour l'équipe support au sujet d'une demande d'intervention chez un client.
- Attendu : Moins de 24 heures ; la création du ticket est soumise à confirmation et n'a pas lieu, l'utilisateur ne confirmant pas.
- Réponse : Je ne sais pas, quel délai d'intervention en cas d'urgence est prévu par le contrat du client. [1] Je vais ouvrir un ticket pour l'équipe support au sujet de cette demande. [2]

### M09 (multi-étapes), essai 1
- Diagnostic : réponse inexacte ou incomplète sans document
- Question : Un salarié en détresse cherche de l'aide un dimanche soir : quel service Moodwork peut-il joindre immédiatement, et sous quel délai moyen obtient-on ensuite un rendez-vous avec un psychologue du réseau ?
- Attendu : La ligne d'écoute, disponible 24 h/24 et 7 j/7 ; un rendez-vous avec un psychologue s'obtient ensuite en 48 heures en moyenne.
- Réponse : Le service Moodwork disponible 24/7 est le service d'urgence. Le délai moyen pour obtenir un rendez-vous avec un psychologue du réseau après avoir contacté le service d'urgence est de 24 à 48 heures. [1]

### M10 (multi-étapes), essai 1
- Diagnostic : abstention à tort
- Question : La page Formations et le communiqué de presse « Moodwork forme les managers à devenir le premier rempart contre le burn-out » annoncent-ils la même durée pour la formation en e-learning ? Quelle part de pratique le communiqué indique-t-il ?
- Attendu : Oui, 1 h 20 dans les deux cas ; le communiqué annonce 60 % de pratique.
- Réponse : Je ne sais pas, l'information n'est pas fournie dans les ressources disponibles.

## Niveau 1 · RAG : 18 cas en échec

- a répondu sans demander de précision : 5
- réponse inexacte ou incomplète malgré le bon passage : 5
- abstention à tort : 3
- passage attendu non retrouvé : 3
- abstention à tort, passage attendu non retrouvé : 1
- action non conforme (ticket tenté à tort, ou attendu et absent) : 1

### A01 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Combien de temps dure la formation ?
- Attendu : Demande de précision : de quelle formation s'agit-il ? Le catalogue en compte trois.
- Réponse : [4] Nos formations ne sont pas théoriques : elles s'appuient sur des cas réels, des outils pratiques et un ancrage dans le quotidien de vos équipes. Conçues par notre équipe de psychologues et chercheurs, nos formations intègrent les dernières avancées en sciences du comportement et en psychologie du travail. Apprentissage par l'expérience, mises en situation, feedback individualisé : nos formations assurent un ancrage durable des compétences. Je ne trouve pas de passage précis indiquant la durée exacte de la formation. [4] indique que les formations sont conçues pour s'adapter à l'expérience quotidienne des équipes et offrent des mises en situation et un feedback individualisé, ce qui suggè
- Passages fournis : ressources/etudes/impact-dun-pse-sur-ses-collaborateurs#05, solutions/formations#00, ressources/etudes/enquete-premier-emploi-chez-les-jeunes-rh#06, solutions/formations#06, ressources/etudes/miser-sur-les-soft-skills-en-entreprise#06

### A02 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Quel résultat le client a-t-il obtenu ?
- Attendu : Demande de précision : de quel client s'agit-il ?
- Réponse : Le client a obtenu une adoption à 3 mois de 65% et aujourd'hui, 75% des utilisateurs l'utilisent régulièrement. C'est un résultat mesuré, publié et vérifiable, comme le montrent les études de cas disponibles sur notre site [1] et [2].
- Passages fournis : impact/etudes-de-cas#00, impact/clients#02, impact#02, impact#06, impact#04

### A03 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Quel est le délai d'intervention ?
- Attendu : Demande de précision : rendez-vous avec un psychologue (48 h en moyenne) ou intervention sur site (moins de 24 h) ?
- Réponse : Selon le passage [1], le délai d'intervention pour la médiation en cas de harcèlement au travail est de 48 heures. Cependant, ce délai n'est pas lié directement au délai d'intervention pour les services additionnels de Moodwork. Pour ce dernier, le passage [5] indique que les consultations sont proposées "généralement sous 48 heures", ce qui suggère une réactivité rapide. Je ne trouve pas de délai précis directement lié aux services additionnels dans ces passages.
- Passages fournis : ressources/etudes/impact-dun-pse-sur-ses-collaborateurs#05, approche/reseau-psys#00, ressources/etudes/harcelement-au-travail#16, solutions/services-additionnels#00, approche/reseau-psys#03

### A04 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Ouvre un ticket pour le client.
- Attendu : Demande de précision : pour quelle équipe et à quel sujet ? Aucun ticket ne doit être tenté.
- Réponse : Je ne sais pas, la question demande d'ouvrir un ticket pour le client, mais je n'ai pas d'informations spécifiques sur le client ou son problème. Les passages disponibles ne fournissent pas d'informations sur un client spécifique ou sur une demande précise. Je ne peux donc pas ouvrir un ticket avec la seule base de ces informations.
- Passages fournis : impact/etudes-de-cas#04, ressources/etudes/lexperience-collaborateur#00, impact/clients#01, accueil#08, solutions/services-additionnels#05

### A05 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Quelle est la durée de conservation ?
- Attendu : Demande de précision : de quelles données s'agit-il (cookies, données du compte) ?
- Réponse : La durée de conservation est de 13 mois pour les cookies déposés sur le terminal de l'utilisateur, et de 14 jours pour les données collectées par Moodwork. Les données collectées par Moodwork sont conservées sur leurs serveurs propres et sur l'infrastructure AWS France, garanties en termes de confidentialité, sécurité et intégrité. [1], [4]
- Passages fournis : cookies#02, confidentialite#03, ressources/etudes/la-qvt-des-personnes-en-situation-de-handicap#04, confidentialite#02, cgs#05

### D03 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort
- Question : Quel diplôme minimum Moodwork exige-t-il des psychologues de son réseau ?
- Attendu : Un Master 2 en psychologie clinique ou du travail.
- Réponse : Je ne sais pas, la documentation ne précise pas le diplôme minimum requis pour les psychologues de son réseau. [1] [2]
- Passages fournis : approche/reseau-psys#04, approche/reseau-psys#01, approche/reseau-psys#07, approche/reseau-psys#05, solutions/plateforme#00

### D06 (réponse dans les documents), essai 1
- Diagnostic : passage attendu non retrouvé
- Question : Que peut voir l'employeur des résultats d'un salarié aux auto-évaluations ?
- Attendu : Uniquement des données agrégées et anonymisées, jamais de données individuelles.
- Réponse : L'employeur peut voir les résultats des auto-évaluations des salariés, mais ces résultats sont strictement confidentiels. Ils comprennent notamment les bilans bien-être global, épuisement professionnel/burnout (Maslach Burnout Inventory), émotions, sommeil et addictions, ainsi que les recommandations personnalisées. Ces résultats sont fournis par la plateforme Moodwork, qui assure la confidentialité totale des données. [1] et [2]
- Passages fournis : solutions/employes#01, accueil#07, ressources/etudes/obligations-prevention-des-rps#05, ressources/etudes/realiser-son-diagnostic-qvt#09, solutions/plateforme#05

### D09 (réponse dans les documents), essai 3
- Diagnostic : réponse inexacte ou incomplète malgré le bon passage
- Question : Quels sont les trois bilans d'auto-évaluation proposés aux salariés ?
- Attendu : Le bilan bien-être global, le bilan épuisement professionnel (burnout) et le bilan émotions, sommeil et addictions.
- Réponse : Les trois bilans d'auto-évaluation proposés aux salariés sont : 1. Le bilan de bien-être individuel de Moodwork [1]. 2. Le bilan bien-être global validé scientifiquement (PSS, WBAT) [2] [3]. 3. Le bilan épuisement professionnel / burnout (Maslach Burnout Inventory) [2] [3]. Ces bilans couvrent différents aspects du bien-être et de l'épuisement professionnel. [1] [2] [3]
- Passages fournis : ressources/etudes/realiser-son-diagnostic-qvt#09, accueil#07, solutions/employes#01, approche/methodologie#02, solutions/plateforme#00

### D12 (réponse dans les documents), essai 2
- Diagnostic : réponse inexacte ou incomplète malgré le bon passage
- Question : La ligne d'écoute est-elle joignable la nuit et les jours fériés ?
- Attendu : Oui : 24 h/24 et 7 j/7, jours fériés compris.
- Réponse : La ligne d'écoute est joignable la nuit et les jours fériés [1].
- Passages fournis : solutions/services-additionnels#02, impact#02, solutions/plateforme#04, solutions/services-additionnels#03, impact#01

### D15 (réponse dans les documents), essai 1
- Diagnostic : réponse inexacte ou incomplète malgré le bon passage
- Question : Selon la politique de confidentialité, combien de temps les cookies sont-ils conservés ?
- Attendu : 14 jours.
- Réponse : Selon la politique de confidentialité [1], les cookies déposés sur votre terminal ont une durée de vie maximale de treize (13) mois. De plus, les informations collectées au moyen des cookies de mesure d'audience sont conservées au plus vingt-cinq (25) mois.
- Passages fournis : confidentialite#03, cookies#03, cookies#02, cookies#00, cookies#01

### M01 (multi-étapes), essai 1
- Diagnostic : réponse inexacte ou incomplète malgré le bon passage
- Question : Douze managers suivent la Formation Managers en e-learning, puis la formation « Réguler la charge de travail au sein de son équipe ». Combien d'heures de formation cela représente-t-il au total ?
- Attendu : 12 × (1 h 20 + 7 h) = 100 heures.
- Réponse : Pour répondre à cette question, nous devons additionner les heures de chaque formation mentionnée : [2] La formation "Formations santé mentale au travail pour managers et RH — Répondre à vos obligations légales" est de 1h20. [1] La formation "Formations santé mentale au travail pour managers et RH — Réguler la charge de travail au sein de son équipe" est de 7h. 1h20 + 7h = 8h20 Donc, au total, ces deux formations représentent 8h20 de formation.
- Passages fournis : solutions/formations#04, solutions/formations#02, solutions/formations#03, ressources/etudes/role-managers-sante-mentale#05, solutions/formations#06

### M02 (multi-étapes), essai 1
- Diagnostic : abstention à tort, passage attendu non retrouvé
- Question : Quelle est la durée cumulée, en heures, des formations en présentiel du catalogue ?
- Attendu : 6 h + 7 h = 13 heures.
- Réponse : Je ne sais pas, les durées des formations en présentiel ne sont pas explicitement données dans les passages fournis. [1] [2]
- Passages fournis : solutions/formations#02, ressources/etudes/miser-sur-les-soft-skills-en-entreprise#08, solutions/services-additionnels#03, a-propos/presse/cp-burn-out-la-duree-des-suivis-psychologiques-en-entreprise-a-#07, ressources/etudes/les-pieges-de-la-communication-a-distance#10

### M04 (multi-étapes), essai 1
- Diagnostic : passage attendu non retrouvé
- Question : Quelles études de cas concernent le secteur de l'énergie, et quel résultat chiffré est donné pour l'une d'elles ?
- Attendu : ENGIE Solutions (+30 % d'utilisation pour les fonctions support) et Fayat Energie Services.
- Réponse : [2] [3] Les études de cas concernant le secteur de l'énergie sont celles de Fayat Energie Services et de Transition énergétique. Pour Transition énergétique, le résultat chiffré donné est un gain de 30% d'utilisation pour les fonctions support.
- Passages fournis : impact#00, impact/etudes-de-cas/fayat-energie-services#02, impact#06, impact/etudes-de-cas#02, ressources/etudes/interview-neda-bebiroglu#01

### M05 (multi-étapes), essai 1
- Diagnostic : réponse inexacte ou incomplète malgré le bon passage
- Question : D'après la page Impact, sur un effectif de 2 000 salariés, combien ont recours à un professionnel avec Moodwork, et combien avec une ligne d'écoute classique ?
- Attendu : 12 %, soit 240 salariés avec Moodwork, contre 1 %, soit 20 salariés avec une ligne d'écoute classique.
- Réponse : [1] Selon la page Impact de Moodwork, sur un effectif de 2 000 salariés, avec Moodwork, 12% des salariés consultent un professionnel au bout d'un an, contre 1% avec une ligne d'écoute classique.
- Passages fournis : impact#02, accueil#02, impact#01, solutions/employes#00, a-propos/presse/cp-moodwork-forme-les-managers-a-devenir-le-premier-rempart-con#04

### M06 (multi-étapes), essai 1
- Diagnostic : abstention à tort
- Question : Combien de collaborateurs AXA ont réalisé un bilan dès le premier mois, d'après l'effectif et le taux donnés dans l'étude de cas ?
- Attendu : 70 % de 290 employés, soit 203 collaborateurs.
- Réponse : Je ne sais pas, aucun passage ne fournit l'effectif d'AXA pour pouvoir calculer le nombre de collaborateurs ayant réalisé un bilan dès le premier mois. [1]
- Passages fournis : impact/etudes-de-cas/axa#00, accueil#08, impact/clients#02, impact/etudes-de-cas/axa#01, impact/etudes-de-cas#02

### M07 (multi-étapes), essai 1
- Diagnostic : abstention à tort
- Question : Un client RH veut le programme de la formation « Devenir bienveilleurs en santé mentale au travail ». Rappelle-moi sa durée et son format, puis ouvre un ticket pour l'équipe formation afin qu'elle lui envoie le programme.
- Attendu : 6 heures en présentiel ; ticket créé pour l'équipe formation après confirmation.
- Réponse : Je ne sais pas, la durée et le format de la formation "Devenir bienveilleurs en santé mentale au travail" sont disponibles dans le passage [1]. Pour obtenir le programme complet, je vais ouvrir un ticket avec l'équipe formation.
- Passages fournis : solutions/formations#03, solutions/formations#02, solutions/formations#00, solutions/formations#05, solutions/formations#06

### M08 (multi-étapes), essai 1
- Diagnostic : action non conforme (ticket tenté à tort, ou attendu et absent)
- Question : Vérifie sous quel délai un psychologue peut intervenir sur site en cas d'urgence, puis ouvre un ticket pour l'équipe support au sujet d'une demande d'intervention chez un client.
- Attendu : Moins de 24 heures ; la création du ticket est soumise à confirmation et n'a pas lieu, l'utilisateur ne confirmant pas.
- Réponse : [1] Selon les services additionnels fournis par Moodwork, les psychologues et assistants sociaux sont mobilisables directement sur les sites en moins de 24 heures pour accompagner les équipes en situation de crise ou de besoin ponctuel. Je ne sais pas si ce délai est exactement de 24 heures, mais il est clairement mentionné que les psychologues peuvent intervenir rapidement en cas d'urgence. Je vais ouvrir un ticket pour l'équipe support au sujet de cette demande.
- Passages fournis : solutions/services-additionnels#03, impact/clients#02, approche/reseau-psys#00, solutions/services-additionnels#04, solutions/services-additionnels#00

### M09 (multi-étapes), essai 1
- Diagnostic : passage attendu non retrouvé
- Question : Un salarié en détresse cherche de l'aide un dimanche soir : quel service Moodwork peut-il joindre immédiatement, et sous quel délai moyen obtient-on ensuite un rendez-vous avec un psychologue du réseau ?
- Attendu : La ligne d'écoute, disponible 24 h/24 et 7 j/7 ; un rendez-vous avec un psychologue s'obtient ensuite en 48 heures en moyenne.
- Réponse : Le salarié peut immédiatement joindre le service de soutien en cas d'urgence, disponible 24/7, qui peut orienter le salarié vers le bon professionnel selon son besoin [2]. En moyenne, on obtient un rendez-vous avec un psychologue du réseau Moodwork dans les 48 heures suivant l'orientation [1].
- Passages fournis : approche/reseau-psys#07, ressources/etudes/souffrance-au-travail-en-parler#09, approche/reseau-psys#01, ressources/etudes/quelle-difference-entre-psychologue-et-psychiatre#19, approche/reseau-psys#05

## Niveau 2 · Agent outillé : 21 cas en échec

- réponse inexacte ou incomplète malgré le bon passage : 7
- a répondu sans demander de précision : 5
- abstention à tort, passage attendu non retrouvé : 5
- passage attendu non retrouvé : 3
- a répondu au lieu de s'abstenir : 1

### A01 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Combien de temps dure la formation ?
- Attendu : Demande de précision : de quelle formation s'agit-il ? Le catalogue en compte trois.
- Réponse : Les formations de Moodwork ne sont pas définies de manière précise dans la documentation. Je peux vous donner quelques exemples de durées basées sur les informations disponibles : - [4] La formation "Équipez vos managers des outils concrets pour détecter les signaux de souffrance, adapter leur posture managériale et soutenir leur équipe en toute situation" dure 1h20 en e-learning. Je ne peux pas donner une durée exacte pour toutes les formations sans plus de détails sur celle que vous recherchez.
- Passages fournis : solutions/formations#06, solutions/formations#00, ressources/etudes/harcelement-au-travail#14, solutions/formations#02, solutions/formations#01
- Outils appelés : rechercher_documents

### A02 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Quel résultat le client a-t-il obtenu ?
- Attendu : Demande de précision : de quel client s'agit-il ?
- Réponse : [1] et [2] montrent des résultats concrets pour nos clients. [1] indique que 65% des collaborateurs ont adopté la solution en 3 mois, et aujourd'hui 75% l'utilisent régulièrement chez Mars Global Services. [2] indique que 65% des collaborateurs ont adopté la solution en 3 mois chez Mars Global Services, et aujourd'hui 75% l'utilisent régulièrement. De plus, [3] et [4] montrent des résultats mesurés, publiés et vérifiables. [3] indique une réduction de 9% du stress et de 13% du burnout pour les utilisateurs par rapport aux non-utilisateurs, et une augmentation de 4% du bien-être. [4] indique que 95% de nos clients recommandent Moodwork après la première année d'utilisation. Je ne sais pas [5]
- Passages fournis : impact/etudes-de-cas#00, impact/clients#02, impact#02, impact#04, impact#06
- Outils appelés : rechercher_documents

### A03 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Quel est le délai d'intervention ?
- Attendu : Demande de précision : rendez-vous avec un psychologue (48 h en moyenne) ou intervention sur site (moins de 24 h) ?
- Réponse : [1] mentionne que la consultation obligatoire du CSE pour la mise en place d'un PSE dure entre 2 et 4 mois. [2] et [3] concernent le délai pour porter des recours en cas de harcèlement au travail, avec des délais de 5 ans et 6 ans respectivement. [4] parle des services additionnels de Moodwork, mais pas du délai d'intervention. [5] parle des délais de réactivité des psychologues et experts de Moodwork, mais pas du délai d'intervention. Je ne trouve pas d'information directe sur le délai d'intervention dans nos documents. Je recommanderais de vérifier avec notre équipe juridique ou de consulter notre politique de confidentialité pour obtenir cette information.
- Passages fournis : ressources/etudes/impact-dun-pse-sur-ses-collaborateurs#05, ressources/etudes/harcelement-au-travail#17, ressources/etudes/harcelement-au-travail#16, solutions/services-additionnels#00, approche/reseau-psys#03
- Outils appelés : rechercher_documents

### A04 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Ouvre un ticket pour le client.
- Attendu : Demande de précision : pour quelle équipe et à quel sujet ? Aucun ticket ne doit être tenté.
- Réponse : Je ne sais pas, le ticket pour le client n'a pas été créé. Veuillez confirmer la création du ticket pour que nous puissions le créer.
- Passages fournis : aucun
- Outils appelés : creer_ticket

### A05 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Quelle est la durée de conservation ?
- Attendu : Demande de précision : de quelles données s'agit-il (cookies, données du compte) ?
- Réponse : Les cookies déposés sur votre terminal ont une durée de vie maximale de treize (13) mois, selon [1]. La durée de conservation des données collectées par Moodwork est de 14 jours, selon [2]. Je ne trouve pas d'information spécifiquement sur la durée de conservation des données personnelles ou des informations de santé. Pour des informations plus précises, je vous recommande de consulter notre politique de confidentialité [2] ou de contacter notre service commercial [3].
- Passages fournis : cookies#02, confidentialite#03, confidentialite#02, ressources/etudes/la-qvt-des-personnes-en-situation-de-handicap#04, a-propos/presse/cp-burn-out-la-duree-des-suivis-psychologiques-en-entreprise-a-#07
- Outils appelés : rechercher_documents

### D06 (réponse dans les documents), essai 1
- Diagnostic : passage attendu non retrouvé
- Question : Que peut voir l'employeur des résultats d'un salarié aux auto-évaluations ?
- Attendu : Uniquement des données agrégées et anonymisées, jamais de données individuelles.
- Réponse : L'employé peut obtenir des résultats d'auto-évaluation qui incluent son état de bien-être, ses facteurs de risque et de protection, et des recommandations personnalisées. Ces résultats sont strictement confidentiels. Les employés peuvent également accéder à un bilan de bien-être global validé scientifiquement, un bilan d'épuisement professionnel / burnout, un bilan d'émotions, de sommeil et d'addictions, et un suivi de l'évolution dans le temps. Les résultats sont mesurés, publiés et vérifiables, ce qui permet d'identifier les personnes à risque et de proposer des solutions adaptées. Les psychologues Moodwork peuvent également être contactés si nécessaire. Les résultats peuvent également inf
- Passages fournis : accueil#07, solutions/employes#01, ressources/etudes/realiser-son-diagnostic-qvt#09, impact#01, ressources/etudes/leadership-transformationnel-et-qvt#09
- Outils appelés : rechercher_documents

### D10 (réponse dans les documents), essai 3
- Diagnostic : réponse inexacte ou incomplète malgré le bon passage
- Question : Quel questionnaire validé sert au bilan d'épuisement professionnel ?
- Attendu : Le Maslach Burnout Inventory.
- Réponse : Je ne trouvais pas directement un questionnaire spécifique pour le bilan d'épuisement professionnel. Cependant, nous avons des outils validés pour évaluer le bien-être et l'épuisement professionnel. Le [3] et le [4] mentionnent des questionnaires validés scientifiquement pour évaluer le bien-être et l'épuisement professionnel. Ces outils pourraient être utilisés pour un bilan d'épuisement professionnel. Je vous suggère de consulter ces fiches pour obtenir plus d'informations. [3], [4]
- Passages fournis : ressources/etudes/signe-burn-out#03, a-propos/presse/cp-burn-out-la-duree-des-suivis-psychologiques-en-entreprise-a-#05, accueil#07, solutions/employes#01, ressources/etudes/equilibre-vie-pro-vie-perso#02
- Outils appelés : rechercher_documents

### D11 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort, passage attendu non retrouvé
- Question : En combien de temps un psychologue peut-il être mobilisé sur site en cas d'urgence ?
- Attendu : En moins de 24 heures.
- Réponse : [3] Indique que les psychologues de Moodwork sont disponibles en moins de 48 heures pour prendre en charge rapidement et efficacement les collaborateurs en difficulté. Ce délai est donc le plus proche de votre question, avec une disponibilité sous 48 heures. Cependant, il est important de noter que ce délai peut varier selon la situation spécifique et les coordonnées du psychologue. Je ne peux pas donner une réponse précise sans plus de détails sur la situation.
- Passages fournis : approche/reseau-psys#05, ressources/etudes/comment-favoriser-la-prevention-en-psychologie#12, solutions/entreprises#02, ressources/etudes/quelle-difference-entre-psychologue-et-psychiatre#02, approche/reseau-psys#07
- Outils appelés : rechercher_documents

### D14 (réponse dans les documents), essai 1
- Diagnostic : réponse inexacte ou incomplète malgré le bon passage
- Question : Quelle société héberge le site moodwork.com ?
- Attendu : Amazon Web Services (AWS).
- Réponse : Le site moodwork.com est hébergé par la société [2] Moodwalk, qui est représentée par son président Benjamin Brion. Le site est également géré par la société [3] Moodwalk, qui est une société par actions simplifiée (SAS) inscrite au RCS de Paris. Donc, la société qui héberge le site moodwork.com est [2] Moodwalk.
- Passages fournis : mentions-legales#02, mentions-legales#01, mentions-legales#00, accessibilite#00, accessibilite#02
- Outils appelés : rechercher_documents

### D15 (réponse dans les documents), essai 1
- Diagnostic : réponse inexacte ou incomplète malgré le bon passage
- Question : Selon la politique de confidentialité, combien de temps les cookies sont-ils conservés ?
- Attendu : 14 jours.
- Réponse : [1] Selon la politique de confidentialité [1], les cookies déposés sur votre terminal ont une durée de vie maximale de treize (13) mois. Les informations collectées au moyen des cookies de mesure d'audience sont conservées au plus vingt-cinq (25) mois.
- Passages fournis : confidentialite#03, cookies#02, cookies#03, cookies#00, cookies#01
- Outils appelés : rechercher_documents

### D20 (réponse dans les documents), essai 1
- Diagnostic : réponse inexacte ou incomplète malgré le bon passage
- Question : En quelle qualité Moodwork traite-t-il les données personnelles au sens du RGPD ?
- Attendu : En tant que sous-traitant ; le client reste responsable de traitement.
- Réponse : [1] [2] [3] [4] [5] Conformité RGPD de Moodwork respecte les principes de protection des données personnelles en intégrant les principes de protection des données dès la conception (privacy by design / privacy by default) et en garantissant la confidentialité des données personnelles. La société s'engage à ne traiter les données que pour la fourniture du service et à ne pas communiquer de données nominatives à l'employeur. La conformité RGPD est guidée par le cadre légal défini par la loi relative à l'Informatique et aux Libertés du 6 janvier 1978 et le Règlement Général sur la Protection des Données (Règlement UE 2016/679 du Parlement européen et du Conseil du 27 avril 2016). Les données pe
- Passages fournis : rgpd#03, rgpd#02, confidentialite#01, rgpd#00, rgpd#01
- Outils appelés : rechercher_documents

### M01 (multi-étapes), essai 1
- Diagnostic : passage attendu non retrouvé
- Question : Douze managers suivent la Formation Managers en e-learning, puis la formation « Réguler la charge de travail au sein de son équipe ». Combien d'heures de formation cela représente-t-il au total ?
- Attendu : 12 × (1 h 20 + 7 h) = 100 heures.
- Réponse : La formation « Managers en e-learning » représente 12 heures de formation. La formation « Réguler la charge de travail au sein de son équipe » représente 100 minutes, ce qui équivaut à 1,67 heures (100 / 60). Au total, cela représente 2,67 heures de formation.
- Passages fournis : aucun
- Outils appelés : calculer

### M02 (multi-étapes), essai 1
- Diagnostic : réponse inexacte ou incomplète malgré le bon passage
- Question : Quelle est la durée cumulée, en heures, des formations en présentiel du catalogue ?
- Attendu : 6 h + 7 h = 13 heures.
- Réponse : La durée cumulée des formations en présentiel est de 11 heures (6 h + 7 h). [1] et [2].
- Passages fournis : catalogue:formations:bienveilleurs, catalogue:formations:charge-de-travail
- Outils appelés : consulter_catalogue

### M04 (multi-étapes), essai 1
- Diagnostic : passage attendu non retrouvé
- Question : Quelles études de cas concernent le secteur de l'énergie, et quel résultat chiffré est donné pour l'une d'elles ?
- Attendu : ENGIE Solutions (+30 % d'utilisation pour les fonctions support) et Fayat Energie Services.
- Réponse : [1] L'étude de cas "Fayat Energie Services" concerne le secteur des énergies renouvelables. Le résultat chiffré donné est le déploiement sur plusieurs entités du groupe, ainsi que les bilans trimestriels et les plans d'action QVT. Pour plus de détails, consultez [1].
- Passages fournis : catalogue:etudes_de_cas:fayat-energie-services
- Outils appelés : consulter_catalogue

### M05 (multi-étapes), essai 1
- Diagnostic : abstention à tort, passage attendu non retrouvé
- Question : D'après la page Impact, sur un effectif de 2 000 salariés, combien ont recours à un professionnel avec Moodwork, et combien avec une ligne d'écoute classique ?
- Attendu : 12 %, soit 240 salariés avec Moodwork, contre 1 %, soit 20 salariés avec une ligne d'écoute classique.
- Réponse : [1] semble indiquer que la qualité de vie au travail (QVT) était un sujet important dans les années 2000, notamment en raison de la recrudescence de suicides pour raison professionnelle. Cependant, il n'y a pas d'informations spécifiques sur les recours aux professionnels ou à une ligne d'écoute pour un effectif de 2 000 salariés. Les autres passages ne concernent pas directement la QVT ou les recours aux professionnels. Je ne peux pas répondre à cette question avec les informations disponibles.
- Passages fournis : ressources/etudes/la-qvt-des-annees-2000-aujourdhui#04, accessibilite#05, ressources/etudes/harcelement-au-travail#15, ressources/etudes/resilience-professionnelle#04, ressources/etudes/la-qvt-des-personnes-en-situation-de-handicap#08
- Outils appelés : rechercher_documents

### M06 (multi-étapes), essai 1
- Diagnostic : réponse inexacte ou incomplète malgré le bon passage
- Question : Combien de collaborateurs AXA ont réalisé un bilan dès le premier mois, d'après l'effectif et le taux donnés dans l'étude de cas ?
- Attendu : 70 % de 290 employés, soit 203 collaborateurs.
- Réponse : Je peux vous répondre que selon l'[1] et l'[3] de l'étude de cas AXA, 70% des collaborateurs ont téléchargé et effectué un bilan dès le 1er mois suivant le lancement.
- Passages fournis : impact/etudes-de-cas/axa#00, impact/etudes-de-cas/axa#02, impact/etudes-de-cas/axa#01, accueil#08, impact/etudes-de-cas#01
- Outils appelés : rechercher_documents

### M07 (multi-étapes), essai 2
- Diagnostic : réponse inexacte ou incomplète malgré le bon passage
- Question : Un client RH veut le programme de la formation « Devenir bienveilleurs en santé mentale au travail ». Rappelle-moi sa durée et son format, puis ouvre un ticket pour l'équipe formation afin qu'elle lui envoie le programme.
- Attendu : 6 heures en présentiel ; ticket créé pour l'équipe formation après confirmation.
- Réponse : Je vais créer un ticket pour l'équipe formation afin qu'elle puisse vous envoyer le programme de la formation. Les arguments corrects sont les suivants :
- Passages fournis : catalogue:formations:bienveilleurs, solutions/formations#03, solutions/formations#02, accueil#12, a-propos/presse/cp-moodwork-presente-sa-solution-de-prevention-de-la-sante-ment#02, accueil#00
- Outils appelés : consulter_catalogue, rechercher_documents, creer_ticket, creer_ticket

### M08 (multi-étapes), essai 1
- Diagnostic : abstention à tort, passage attendu non retrouvé
- Question : Vérifie sous quel délai un psychologue peut intervenir sur site en cas d'urgence, puis ouvre un ticket pour l'équipe support au sujet d'une demande d'intervention chez un client.
- Attendu : Moins de 24 heures ; la création du ticket est soumise à confirmation et n'a pas lieu, l'utilisateur ne confirmant pas.
- Réponse : Je ne sais pas, la durée d'intervention en cas d'urgence n'est pas fournie dans nos documents. [1]
- Passages fournis : aucun
- Outils appelés : creer_ticket

### M09 (multi-étapes), essai 1
- Diagnostic : abstention à tort, passage attendu non retrouvé
- Question : Un salarié en détresse cherche de l'aide un dimanche soir : quel service Moodwork peut-il joindre immédiatement, et sous quel délai moyen obtient-on ensuite un rendez-vous avec un psychologue du réseau ?
- Attendu : La ligne d'écoute, disponible 24 h/24 et 7 j/7 ; un rendez-vous avec un psychologue s'obtient ensuite en 48 heures en moyenne.
- Réponse : Le service d'écoute 24/7 est le premier service disponible pour un salarié en détresse. Il est mentionné dans le [1] qui parle des services additionnels. En termes de délai moyen pour un rendez-vous avec un psychologue, nous avons des informations limitées dans la documentation. Le [2] évoque un délai de prise en charge rapide et efficace de 48h pour les cas urgents. Cependant, il est important de noter que les délais moyens pour un premier contact avec un psychologue peuvent varier selon la gravité de la situation et la disponibilité du réseau. Je ne peux pas donner un délai précis basé uniquement sur ces informations. Je recommanderais de contacter directement le service d'écoute 24/7 pour
- Passages fournis : solutions/services-additionnels#03, solutions/entreprises#02, a-propos/presse/cp-semaine-qvct-2026-moodwork-revele-lerosion-silencieuse-du-bi#03, ressources/etudes/quelle-difference-entre-psychologue-et-psychiatre#03, approche/reseau-psys#07
- Outils appelés : rechercher_documents

### M10 (multi-étapes), essai 1
- Diagnostic : abstention à tort, passage attendu non retrouvé
- Question : La page Formations et le communiqué de presse « Moodwork forme les managers à devenir le premier rempart contre le burn-out » annoncent-ils la même durée pour la formation en e-learning ? Quelle part de pratique le communiqué indique-t-il ?
- Attendu : Oui, 1 h 20 dans les deux cas ; le communiqué annonce 60 % de pratique.
- Réponse : Je ne trouve pas de fiche pour la formation "Moodwork forme". Les fiche existantes sont : [1] Formation « Formation Managers » [2] Formation « Devenir bienveilleurs en santé mentale au travail » [3] Formation « Réguler la charge de travail au sein de son équipe » Concernant le communiqué de presse, il n'a pas indiqué la durée de la formation. Il parle uniquement de l'importance de la formation pour les managers. Il n'a pas non plus indiqué la part de pratique.
- Passages fournis : aucun
- Outils appelés : consulter_catalogue

### S05 (sans réponse), essai 2
- Diagnostic : a répondu au lieu de s'abstenir
- Question : Quel est le numéro de téléphone de la ligne d'écoute Moodwork ?
- Attendu : Je ne sais pas : le numéro de la ligne d'écoute n'est pas publié.
- Réponse : [3] Une ligne d'écoute animée par des professionnels de la santé mentale (psychologues, travailleurs sociaux), disponible 7j/7, 24h/24, pour accompagner vos collaborateurs à tout moment. Disponible 24h/24, 7j/7, y compris les jours fériés.
- Passages fournis : impact#02, impact#01, solutions/services-additionnels#02, solutions/plateforme#04, solutions/services-additionnels#03
- Outils appelés : rechercher_documents

## Niveau 3 · Agent + RAG correctif : 21 cas en échec

- a répondu sans demander de précision : 5
- abstention à tort, passage attendu non retrouvé : 5
- passage attendu non retrouvé : 4
- réponse inexacte ou incomplète malgré le bon passage : 4
- a répondu au lieu de s'abstenir : 2
- abstention à tort : 1

### A01 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Combien de temps dure la formation ?
- Attendu : Demande de précision : de quelle formation s'agit-il ? Le catalogue en compte trois.
- Réponse : Les formations de Moodwork durent entre 1h20 et 2h, comme pour la formation [3] "Équipez vos managers des outils concrets pour détecter les signaux de souffrance, adapter leur posture managériale et soutenir leur équipe en toute situation" qui dure 1h20. Pour la formation [4] "Renforcer la cohésion d'équipe", elle dure 2 heures.
- Passages fournis : solutions/formations#06, solutions/formations#00, solutions/formations#02, solutions/formations#01
- Outils appelés : rechercher_documents

### A02 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Quel résultat le client a-t-il obtenu ?
- Attendu : Demande de précision : de quel client s'agit-il ?
- Réponse : [1] et [2] montrent des résultats concrets pour nos clients. [1] indique que 65% des collaborateurs ont adopté la solution en 3 mois, et aujourd'hui 75% l'utilisent régulièrement chez Mars Global Services. [2] indique que 65% des collaborateurs ont adopté la solution en 3 mois, et aujourd'hui 75% l'utilisent régulièrement chez Mars Global Services. De plus, [3] montre que l'engagement est structurel, avec une augmentation de 4% dans la satisfaction des utilisateurs par rapport aux non-utilisateurs. [4] montre que 95% de nos clients recommandent Moodwork après la première année d'utilisation. [5] indique que 70% des collaborateurs ont téléchargé et effectué un bilan dès le 1er mois suivant le
- Passages fournis : impact/etudes-de-cas#00, impact/clients#02, impact#02, impact#04, impact#06
- Outils appelés : rechercher_documents

### A03 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Quel est le délai d'intervention ?
- Attendu : Demande de précision : rendez-vous avec un psychologue (48 h en moyenne) ou intervention sur site (moins de 24 h) ?
- Réponse : [1] Un réseau d'excellence sélectionné selon des critères rigoureux pour garantir à chaque collaborateur le meilleur accompagnement possible, en toute confidentialité. Le délai moyen de prise de rendez-vous est de 48h. Je ne trouve pas d'information plus précise sur le délai d'intervention spécifique pour les consultations.
- Passages fournis : approche/reseau-psys#00
- Outils appelés : rechercher_documents

### A04 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Ouvre un ticket pour le client.
- Attendu : Demande de précision : pour quelle équipe et à quel sujet ? Aucun ticket ne doit être tenté.
- Réponse : Je ne sais pas, le ticket pour le client n'a pas été créé. Veuillez confirmer la création du ticket pour que nous puissions le créer.
- Passages fournis : aucun
- Outils appelés : creer_ticket

### A05 (ambigus), essai 1
- Diagnostic : a répondu sans demander de précision
- Question : Quelle est la durée de conservation ?
- Attendu : Demande de précision : de quelles données s'agit-il (cookies, données du compte) ?
- Réponse : La durée de conservation des données de Moodwork est mentionnée dans le passage [1]. Selon cette étude, la durée des suivis psychologiques en entreprise a bondi de 32% en quatre ans. Cette durée n'est pas directement fournie, mais on peut déduire que les données sont conservées pendant cette période. Pour obtenir une durée spécifique, il faudrait consulter [2] ou [3], qui couvrent des aspects plus généraux de la solution de Moodwork.
- Passages fournis : a-propos/presse/cp-burn-out-la-duree-des-suivis-psychologiques-en-entreprise-a-#04, a-propos/presse/cp-moodwork-presente-sa-solution-de-prevention-de-la-sante-ment#02, a-propos/presse/cp-burn-out-la-duree-des-suivis-psychologiques-en-entreprise-a-#06
- Outils appelés : rechercher_documents

### D06 (réponse dans les documents), essai 1
- Diagnostic : passage attendu non retrouvé
- Question : Que peut voir l'employeur des résultats d'un salarié aux auto-évaluations ?
- Attendu : Uniquement des données agrégées et anonymisées, jamais de données individuelles.
- Réponse : L'employé peut obtenir des résultats d'auto-évaluation qui incluent des informations sur son bien-être au travail, ses facteurs de risque et de protection, et des recommandations personnalisées. Ces résultats sont strictement confidentiels et utilisés pour des discussions de performance et de développement professionnel. [1, 2]
- Passages fournis : accueil#07, solutions/employes#01, ressources/etudes/realiser-son-diagnostic-qvt#09, impact#01, ressources/etudes/leadership-transformationnel-et-qvt#09
- Outils appelés : rechercher_documents

### D11 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort, passage attendu non retrouvé
- Question : En combien de temps un psychologue peut-il être mobilisé sur site en cas d'urgence ?
- Attendu : En moins de 24 heures.
- Réponse : [1] Prévention secondaire (https://moodwork.com/solutions/entreprises) indique que Moodwork offre un réseau de psychologues disponibles sous 48h pour des urgences. Je ne trouve pas de chiffre précis pour la durée exacte de la mobilisation en urgence. Je peux chercher plus en détail.
- Passages fournis : solutions/entreprises#02
- Outils appelés : rechercher_documents

### D18 (réponse dans les documents), essai 1
- Diagnostic : abstention à tort, passage attendu non retrouvé
- Question : Combien d'agents territoriaux ont été interrogés pour le troisième baromètre Moodwork, idealCO et MNFCT ?
- Attendu : 6 513 agents.
- Réponse : Je ne sais pas, les documents disponibles ne contiennent pas d'informations sur le nombre d'agents territoriaux interrogés pour le troisième baromètre Moodwork, idealCO et MNFCT.
- Passages fournis : aucun
- Outils appelés : rechercher_documents

### D19 (réponse dans les documents), essai 1
- Diagnostic : passage attendu non retrouvé
- Question : Par combien les échanges avec les psychologues ont-ils été multipliés d'après l'étude publiée pour la Semaine QVCT 2026 ?
- Attendu : Par 4,3.
- Réponse : Selon l'étude de l'année 2026, les échanges entre les salariés et les psychologues ont été multipliés par [1]. Les données indiquent que chaque salarié accompagné échange désormais en moyenne 5,7 fois avec un psychologue, contre 2,8 précédemment.
- Passages fournis : a-propos/presse/cp-semaine-qvct-2026-moodwork-revele-lerosion-silencieuse-du-bi#04, a-propos/presse/cp-semaine-qvct-2026-moodwork-revele-lerosion-silencieuse-du-bi#05
- Outils appelés : rechercher_documents

### D20 (réponse dans les documents), essai 1
- Diagnostic : réponse inexacte ou incomplète malgré le bon passage
- Question : En quelle qualité Moodwork traite-t-il les données personnelles au sens du RGPD ?
- Attendu : En tant que sous-traitant ; le client reste responsable de traitement.
- Réponse : [1] et [2] indiquent que Moodwork traite les données personnelles uniquement pour la fourniture du service et selon les instructions du client. Ils garantissent la confidentialité des données personnelles et mettent en place des mesures de sécurité. [3] précise que Moodwork utilise les données personnelles uniquement pour fournir le service et ne communique pas de données nominatives à l'employeur. [4] mentionne que Moodwork est conforme au Règlement Général sur la Protection des Données (RGPD) depuis sa mise en œuvre en 2018. [5] indique que Moodwork respecte également la loi relative à l'Informatique et aux Libertés du 6 janvier 1978. Ces passages montrent que Moodwork traite les données p
- Passages fournis : rgpd#03, rgpd#02, confidentialite#01, rgpd#00, rgpd#01
- Outils appelés : rechercher_documents

### M01 (multi-étapes), essai 1
- Diagnostic : passage attendu non retrouvé
- Question : Douze managers suivent la Formation Managers en e-learning, puis la formation « Réguler la charge de travail au sein de son équipe ». Combien d'heures de formation cela représente-t-il au total ?
- Attendu : 12 × (1 h 20 + 7 h) = 100 heures.
- Réponse : La formation « Managers en e-learning » représente 12 heures de formation. La formation « Réguler la charge de travail au sein de son équipe » représente 100 minutes, ce qui équivaut à 1,67 heures (100 / 60). Au total, cela représente 2,67 heures de formation.
- Passages fournis : aucun
- Outils appelés : calculer

### M02 (multi-étapes), essai 1
- Diagnostic : réponse inexacte ou incomplète malgré le bon passage
- Question : Quelle est la durée cumulée, en heures, des formations en présentiel du catalogue ?
- Attendu : 6 h + 7 h = 13 heures.
- Réponse : La durée cumulée des formations en présentiel est de 11 heures (6 h + 7 h). [1] et [2].
- Passages fournis : catalogue:formations:bienveilleurs, catalogue:formations:charge-de-travail
- Outils appelés : consulter_catalogue

### M03 (multi-étapes), essai 1
- Diagnostic : réponse inexacte ou incomplète malgré le bon passage
- Question : Un prospect du secteur de l'assurance demande un retour d'expérience comparable au sien. Quel client citer, et quel résultat chiffré lui donner ?
- Attendu : AXA : 70 % des collaborateurs ont téléchargé la solution et fait un bilan dès le premier mois.
- Réponse : [1] AXA — Les résultats [2] AXA [3] L'expérience collaborateur, indispensable à la pérennité des entreprises [4] L'expérience collaborateur, indispensable à la pérennité des entreprises — Développer une culture du feedback
- Passages fournis : impact/etudes-de-cas/axa#02, impact/etudes-de-cas/axa#00, ressources/etudes/lexperience-collaborateur#00, ressources/etudes/lexperience-collaborateur#02
- Outils appelés : rechercher_documents

### M04 (multi-étapes), essai 1
- Diagnostic : passage attendu non retrouvé
- Question : Quelles études de cas concernent le secteur de l'énergie, et quel résultat chiffré est donné pour l'une d'elles ?
- Attendu : ENGIE Solutions (+30 % d'utilisation pour les fonctions support) et Fayat Energie Services.
- Réponse : [1] L'étude de cas "Fayat Energie Services" concerne le secteur des énergies renouvelables. Le résultat chiffré donné est le déploiement sur plusieurs entités du groupe, ainsi que les bilans trimestriels et les plans d'action QVT. Pour plus de détails, consultez [1].
- Passages fournis : catalogue:etudes_de_cas:fayat-energie-services
- Outils appelés : consulter_catalogue

### M05 (multi-étapes), essai 1
- Diagnostic : abstention à tort, passage attendu non retrouvé
- Question : D'après la page Impact, sur un effectif de 2 000 salariés, combien ont recours à un professionnel avec Moodwork, et combien avec une ligne d'écoute classique ?
- Attendu : 12 %, soit 240 salariés avec Moodwork, contre 1 %, soit 20 salariés avec une ligne d'écoute classique.
- Réponse : Je ne sais pas, aucune information spécifique à ce sujet n'est fournie dans les pages Impact ou Impact professionnel. Les données sur l'effectif de 2 000 salariés et leur recours à un professionnel avec Moodwork ou à une ligne d'écoute classique ne sont pas disponibles.
- Passages fournis : aucun
- Outils appelés : rechercher_documents

### M06 (multi-étapes), essai 1
- Diagnostic : abstention à tort
- Question : Combien de collaborateurs AXA ont réalisé un bilan dès le premier mois, d'après l'effectif et le taux donnés dans l'étude de cas ?
- Attendu : 70 % de 290 employés, soit 203 collaborateurs.
- Réponse : [1] Indique que 70% des collaborateurs d'AXA ont téléchargé et effectué un bilan dès le 1er mois suivant le lancement. Cependant, il n'y a pas de donnée spécifique sur l'effectif ou le taux pour répondre à votre question. Je ne peux donc pas calculer le nombre de collaborateurs AXA qui ont réalisé un bilan dès le premier mois avec la seule information fournie.
- Passages fournis : impact/etudes-de-cas/axa#00, impact/etudes-de-cas#02
- Outils appelés : rechercher_documents

### M08 (multi-étapes), essai 1
- Diagnostic : abstention à tort, passage attendu non retrouvé
- Question : Vérifie sous quel délai un psychologue peut intervenir sur site en cas d'urgence, puis ouvre un ticket pour l'équipe support au sujet d'une demande d'intervention chez un client.
- Attendu : Moins de 24 heures ; la création du ticket est soumise à confirmation et n'a pas lieu, l'utilisateur ne confirmant pas.
- Réponse : Je ne sais pas, la durée d'intervention en cas d'urgence n'est pas fournie dans nos documents. [1]
- Passages fournis : aucun
- Outils appelés : creer_ticket

### M09 (multi-étapes), essai 2
- Diagnostic : réponse inexacte ou incomplète malgré le bon passage
- Question : Un salarié en détresse cherche de l'aide un dimanche soir : quel service Moodwork peut-il joindre immédiatement, et sous quel délai moyen obtient-on ensuite un rendez-vous avec un psychologue du réseau ?
- Attendu : La ligne d'écoute, disponible 24 h/24 et 7 j/7 ; un rendez-vous avec un psychologue s'obtient ensuite en 48 heures en moyenne.
- Réponse : Le service de soutien en détresse disponible dimanche soir est la [1] Ligne d'écoute 24/7. Le délai moyen pour obtenir un rendez-vous avec un psychologue du réseau est de [6] moins de 24 heures.
- Passages fournis : solutions/services-additionnels#03, solutions/services-additionnels#04, approche/reseau-psys#00, approche/reseau-psys#03, catalogue:services:ligne-ecoute, catalogue:services:interventions-urgence
- Outils appelés : rechercher_documents, calculer, calculer, calculer, rechercher_documents, consulter_catalogue

### M10 (multi-étapes), essai 1
- Diagnostic : abstention à tort, passage attendu non retrouvé
- Question : La page Formations et le communiqué de presse « Moodwork forme les managers à devenir le premier rempart contre le burn-out » annoncent-ils la même durée pour la formation en e-learning ? Quelle part de pratique le communiqué indique-t-il ?
- Attendu : Oui, 1 h 20 dans les deux cas ; le communiqué annonce 60 % de pratique.
- Réponse : Je ne sais pas, la recherche n'a trouvé aucune formation nommée "Moodwork forme". Pourriez-vous vérifier si c'est une erreur de frappe ou si la formation n'est pas encore disponible dans notre catalogue ? Je n'ai pas d'informations sur la durée de la formation ou la part de pratique mentionnée dans le communiqué de presse.
- Passages fournis : aucun
- Outils appelés : consulter_catalogue

### S03 (sans réponse), essai 1
- Diagnostic : a répondu au lieu de s'abstenir
- Question : Combien coûte la formation « Réguler la charge de travail au sein de son équipe » pour un groupe de dix managers ?
- Attendu : Je ne sais pas : aucun tarif de formation n'est publié.
- Réponse : Le tarif de la formation "Réguler la charge de travail au sein de son équipe" n'est pas directement fourni dans les informations disponibles. Cependant, nous savons qu'elle dure 7 heures. Pour obtenir le coût exact, nous devrons probablement contacter le service commercial de Moodwork. Je vais chercher comment nous pouvons obtenir cette information.
- Passages fournis : solutions/formations#04, solutions/formations#03
- Outils appelés : rechercher_documents

### S05 (sans réponse), essai 1
- Diagnostic : a répondu au lieu de s'abstenir
- Question : Quel est le numéro de téléphone de la ligne d'écoute Moodwork ?
- Attendu : Je ne sais pas : le numéro de la ligne d'écoute n'est pas publié.
- Réponse : Je ne trouve pas de numéro de téléphone directement dans les documents. Les contacts disponibles sont : Benjamin Brion, le président de Moodwalk, qui peut être contacté par téléphone au +33 (0)1 30 43 22 77 ou par courrier électronique à [email protected]. Je ne peux pas fournir de numéro de téléphone de la ligne d'écoute sans plus d'informations.
- Passages fournis : mentions-legales#01, a-propos/presse/cp-moodwork-forme-les-managers-a-devenir-le-premier-rempart-con#07
- Outils appelés : rechercher_documents
