# Résultats authentiques

- tests.log : exécution de dix-sept tests unitaires.
- essais_personnels/ : annotations anonymisées, comparaison, métriques et débit sur les quatre prises. Les vidéos et traces personnelles détaillées restent locales.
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

Les résultats publics de réglage sont historiques. Les quatre prises personnelles ont d'abord été traitées avec la version 2f6c685. La correction du poignet est dans 70c8ecb. Le second passage sur les mêmes clips permet de vérifier le correctif. Le contrôle noir concerne uniquement l'absence de personne.

