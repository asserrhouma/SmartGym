# Protocole d'expérimentation

## 1. Préparer les données

- Filmer avec accord explicite, une personne entière, vue de profil, caméra fixe, 10–30 secondes.
- Pour le premier test personnel, préparer un clip de chaque exercice de 15 à 20 s. Faire quatre répétitions complètes et une courte. Ajouter des prises variées si possible.
- Varier les personnes si possible, la lumière, la distance et les vêtements. Noter ces conditions.
- Réserver au moins un autre clip, filmé par Asser, pour l'essai inédit devant le jury. Garder ce fichier dans `data/inedit/` et ne pas le traiter avant la soutenance.
- Placer les clips de validation et test dans `data/videos/`. Privilégier une séparation par personne si plusieurs volontaires participent. Avec une seule personne, séparer par prise et mentionner cette limite.

## 2. Annoter avant de lancer le logiciel

Dans `data/validation.csv` et `data/test.csv`, compléter une ligne par clip. Les chemins sont relatifs au fichier CSV. Utiliser exactement les étiquettes Squat, Pompe et Aucun.

Exemple de syntaxe fictif, à ne pas conserver dans les annotations :

```csv
video,exercice,completes,courtes,personne,conditions
videos/nom_du_clip.mp4,Squat,3,1,P01,profil lumière jour
```

Regarder la vidéo deux fois. Compter chaque départ en extension, flexion, retour en extension. Une répétition complète satisfait l'amplitude attendue à l'œil, une répétition courte se termine après une flexion insuffisante. Une répétition interrompue avant retour haut n'est pas comptée. Vérifier manuellement les cas ambigus et les noter avec leur temps. Éviter de juger uniquement à partir du résultat de l'algorithme.

## 3. Expérimentation

Le modèle MediaPipe Pose est préentraîné. Il n'y a pas d'entraînement local. Utiliser la validation pour une éventuelle adaptation des seuils et garder les clips de test intacts jusqu'au gel du code.

```powershell
python evaluation.py data/validation.csv --sortie results/validation
python evaluation.py data/test.csv --sortie results/test
```

La baseline est la logique du 22 décembre. La seconde approche conserve la même détection MediaPipe, avec une sélection de côté, des contraintes géométriques et un automate améliorés. Les deux reçoivent exactement les mêmes landmarks, ce qui isole l'effet de la logique métier. Pour comparer aussi les variantes de pose, exécuter avec les mêmes annotations :

```powershell
python evaluation.py data/test.csv --complexite 0 --sortie results/test_lite
python evaluation.py data/test.csv --complexite 1 --sortie results/test_full
```

Le modèle Lite peut demander un téléchargement au premier lancement. Conserver les versions, les fichiers de trace et la configuration. Les temps du pipeline comparé incluent les deux logiques, les écritures CSV et l'initialisation du modèle. Ils donnent un débit global approximatif (images / secondes).

## 4. Métriques

- Exactitude = nombre de vidéos correctement classées / nombre total.
- Précision = VP / (VP + FP), rappel = VP / (VP + FN), F1 = moyenne harmonique. Le script calcule les scores par classe avec support. Un rappel ou F1 sans vidéo de référence apparaît comme null.
- MAE complètes et MAE courtes = moyenne de |nombre prédit − nombre annoté| par vidéo.
- Faux comptages = répétitions attribuées à une classe inattendue.
- Couverture = nombre d'images où une posture est exploitable / nombre total d'images.
- Matrice de confusion = effectif attendu par classe prédite. Aucun signifie absence de vote, Indecis correspond à une égalité.
- Débit en FPS = images décodées / durée mesurée. benchmark.py exécute chaque méthode séparément sans affichage ni CSV pendant le chronométrage. Le débit dans evaluation.csv est commun aux deux méthodes.
- Stabilité : stabilite.py compte les changements de classe entre observations valides et les images sans mesure. La variation médiane des angles est calculée entre images consécutives de même classe.

La classe vidéo est le vote majoritaire des images exploitables pendant une flexion déclenchée ou une fin de cycle. Une simple posture statique ne reçoit donc pas de vote. La couverture indique la disponibilité des mesures. Pour analyser précisément la localisation des landmarks, il faudrait des annotations articulaires image par image.

## 5. Analyse après exécution

Lire `evaluation.csv`, `metriques.json` et les traces temporelles. Pour chaque écart, identifier l'instant, la cause potentielle (occlusion, caméra oblique, retour trop rapide, profondeur insuffisante), et comparer les deux méthodes. Signaler les limites du petit échantillon. Reporter les valeurs réelles et l'effectif dans le rapport et la présentation.

## État des données

Les quatre prises personnelles ont été annotées avant la première analyse. Les [annotations anonymisées](../results/essais_personnels/annotations.csv) se copient dans `data/annotations_personnelles.csv`. Les chemins sont relatifs à ce fichier. Les prises sont de profil, en intérieur, à environ 30 images/s. Les positions basses des pompes apparaissent vers 3, 4,6, 6,2 et 8 s dans la première prise et vers 1,7, 4,6, 6,6 et 9 s dans la seconde. Les squats de la première prise sont visibles vers 2, 5, 8, 10,7 et 15 s. La seconde prise comprend cinq cycles puis une pause et un sixième squat vers 20,6 s.

Les [résultats des deux passages](../results/essais_personnels/comparaison.csv) concernent les mêmes clips. Le premier passage a servi à identifier une erreur de cadrage du poignet. Le second vérifie le correctif. La vidéo réservée au jury doit rester inédite. Les [sources publiques](../data/public/SOURCES.md) documentent le réglage initial.

