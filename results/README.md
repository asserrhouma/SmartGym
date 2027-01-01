# Résultats authentiques

- tests.log : exécution de seize tests unitaires.
- verification/ : nouvelle exécution du 1er janvier sur les trois extraits de réglage. stabilite.csv indique les changements de classe et les variations des angles.
- inedit_public/ : extrait CDC distinct, trois pompes sur les genoux.
- cadrage/ : contrôle de rejet des images tronquées.
- debit.csv : deux passages indépendants sans interface. La colonne fps vaut images / secondes.
- control/evaluation.csv et control/metriques.json : contrôle négatif généré par control_video.py. La vidéo seule est reconstruite par le script et ignorée par Git.
- control/trace_001.csv et control/trace_001_baseline.csv : 30 lignes d'observation par méthode.
- control_log.txt : sortie de l'exécution du contrôle.
- ui_test.log : contrôle de l'interface sur la vidéo générée.
- public/ : comparaison initiale sur trois extraits publics (deux exercices et une planche statique).
- public_final/ : résultats sur les mêmes extraits après adaptation du seuil haut des pompes et des contraintes d'orientation.
- public_log.txt et public_final_log.txt : sorties des évaluations exploratoires.
- sessions/ : traces locales des sessions, exclues de Git.

Les résultats exploratoires ne constituent pas un test indépendant, car ils ont guidé les adaptations. Les résultats sur des vidéos filmées par Asser seront produits par evaluation.py après réception et annotation des clips. Le contrôle noir concerne uniquement l'absence de personne.

