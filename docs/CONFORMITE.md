# Audit du 1er janvier 2027

Référence : cahier des charges du projet semestriel 4, Dr Ing. Rihab Laajili, sujet 5, pages 1 à 5. Les preuves sont consultables dans ce dépôt.

| Section | Exigence | Vérification |
|---|---|---|
| 1 et 2.2 | Besoin concret, plusieurs exercices, comptage, retour | Squat et pompe, feedback d'amplitude et d'alignement. Démonstration et traces. |
| 3.1 | Sujet validé, binôme, contributions | Sujet validé selon Asser. Auteur unique déclaré. Le texte prévoit deux étudiants. Accord sur le monôme à confirmer. |
| 3.2 et 5.1 | Objectifs, faisabilité, modèles, scénarios | Rapport, sections 1 à 5. Comparaison documentaire de MediaPipe, MoveNet et OpenPose. |
| 4.1 | Vidéo ou caméra, suivi, annotations, interface | Lecture de fichiers testée, webcam disponible mais non essayée sur cette machine. Tkinter, squelette, angles, compteurs, phases, export. |
| 4.2 | Modèle préentraîné, code Python organisé et reproductible | MediaPipe Pose, complexité 1, sans entraînement. Python 3.12, dépendances verrouillées et pip check réussi. |
| 4.3 et 5.2 | Sources, annotations, droits, séparation des données | Sources et licences dans data/public/SOURCES.md. Décompte manuel avant l'inférence. Extraits de réglage et extrait CDC distinct. |
| 4.3 et 5.2 | Baseline, performances, analyse des erreurs | Comparaison à landmarks identiques. Traces, MAE, exactitude, couverture, matrice de confusion et FPS séparés. |
| 4.4 et 6.4 | Vidéos personnelles et essai inédit sans modification | Quatre prises personnelles analysées. **À réserver pour le jury** une autre prise jamais utilisée. |
| 4.5 | Exploitation du tracking | Automate de répétitions, retour d'amplitude, contrôle de visibilité et conseil de posture. |
| 5.3 | Interface et robustesse | 17 tests unitaires, test de l'interface, contrôle noir et cadrage tronqué. Vérification d'une variante sur les genoux et du poignet en bord d'image. |
| 6.1 | GitHub, README, dépendances, résultats | Dépôt privé. Contrôler l'accès de l'enseignante. |
| 6.2 | Vidéo démonstrative | Enregistrement local de l'application sur deux prises personnelles. Démonstration publique avec crédits sur GitHub. |
| 6.3 | Documentation et slides | Rapport PDF, Word et présentation avec notes. |
| 7 | Rendu et liens | **À déposer par Asser** sur Classroom le 1er janvier 2027. Voir DEPOT.md. |
| 8 | Soutenance, questions individuelles, présence | Fiche SOUTENANCE.md, essai vidéo inédit à préparer. Présence obligatoire selon le cahier. |

La première analyse des vidéos personnelles est conservée. Le réglage du poignet vient du premier clip de pompes. Les résultats après correction décrivent les mêmes prises. Les cycles courts et interrompus ont été testés sur des suites d'angles. Les quatre clips montrent une seule personne dans un même décor.
