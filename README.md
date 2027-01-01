# Smart Gym Assistant

Projet semestriel 4 — Computer Vision, sujet 5 (Landmark Tracking), option 2.2.

**Asser Rhouma**, 5e année Data Science & IA, groupe 4 — École Polytechnique de Sousse. Année universitaire 2026–2027. Rendu prévu le 1er janvier 2027.

Smart Gym analyse les squats et les pompes de profil, affiche les articulations et l'angle utile, reconnaît le type de posture, compte les cycles complets et courts et fournit un retour visuel. Il fonctionne avec une webcam ou une vidéo locale.

## Installation (Windows, Python 3.12)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe app.py --interface
```

Depuis le dossier SmartGym, double-cliquer sur `launch.bat` après installation. Choisir Auto ou limiter la détection à un exercice. **Ouvrir vidéo** lance directement la lecture. **Webcam** utilise l'indice indiqué (0 par défaut). **Démarrer** rejoue le dernier fichier choisi ou lance la caméra si aucun fichier n'est sélectionné. **Arrêter** termine la session. **Exporter CSV** copie la trace. **Réinitialiser** remet les compteurs à zéro et conserve le fichier dans `results/sessions/`.

Le panneau affiche la phase, l'angle du genou ou du coude et le retour du coach. Le résumé sous la vidéo donne le total, les cycles complets et courts et la couverture. La version installée utilise Tkinter fourni avec Python sur Windows. Pour tester sur les exemples publics, lancer d'abord `python public_samples.py` dans l'environnement activé.

Le corps entier doit être visible. Utiliser une caméra fixe et une seule personne de profil. Commencer en haut et revenir à cette position à chaque cycle. Une répétition interrompue n'est pas comptée.

## Terminal et tests

Dans un nouveau terminal PowerShell ouvert à la racine du projet, activer l'environnement avant les commandes `python` ci-dessous.

```powershell
.\.venv\Scripts\Activate.ps1
```

Si l'activation est bloquée, utiliser directement `.\.venv\Scripts\python.exe` à la place de `python`.

```powershell
python app.py data/videos/clip.mp4
python app.py --camera 0
python app.py data/videos/clip.mp4 --sans-ecran --csv results/trace.csv
python app.py data/videos/clip.mp4 --sans-ecran --video-annotee livrables/clip_annote.mp4
python -m unittest -v
python control_video.py
```

Q et Échap quittent l'affichage OpenCV. Les commandes ci-dessus utilisent l'environnement virtuel activé. Les traces indiquent le temps, le type de posture, les angles brut et filtré, la visibilité, le côté, la phase, le retour et les compteurs cumulés.

## Architecture

| Fichier | Rôle |
|---|---|
| `app.py` | Acquisition OpenCV, MediaPipe Pose, orchestration, export |
| `movement.py` | Géométrie, sélection du côté, reconnaissance, automate |
| `ui.py` | Interface Tkinter, traitement vidéo en arrière-plan |
| `baseline.py` | Règles initiales du 22 décembre conservées pour comparaison |
| `evaluation.py` | Comparaison à partir d'annotations, métriques JSON, CSV |
| `test_gym.py` | Tests unitaires synthétiques |
| `control_video.py` | Contrôle vidéo négatif reproductible |
| `ui_smoke.py` | Contrôle fonctionnel de l'interface sur Windows |
| `public_samples.py` | Préparation des extraits publics annotés |
| `robustesse.py` | Extrait public inédit et contrôle de cadrage |
| `benchmark.py` | Débit indépendant de chaque méthode |
| `stabilite.py` | Changements de classe et variations des angles |
| `record_demo.py` | Enregistre la fenêtre Smart Gym pendant la lecture de clips |
| `data/` | Annotations, séparation validation/test/vidéo inédite |
| `docs/` | Protocole, préparation de soutenance, conformité |

## Méthode

MediaPipe Pose estime et suit 33 points corporels en vidéo. Les points utiles du côté le plus visible sont convertis en pixels. Un corps principalement vertical suggère un squat, horizontal une pompe. Des contraintes de visibilité et de géométrie écartent certaines mesures incertaines. Le type retenu est stabilisé sur trois images. L'angle du genou ou du coude est lissé par médiane. L'automate exige une position haute (≥155° pour le squat, ≥150° pour la pompe), une flexion (<135°) et le retour haut. Un minimum ≤100° au genou ou ≤95° au coude indique une amplitude complète. Une perte >0,35 s ou un changement de côté réinitialise le cycle. La classification vidéo vote lors des phases de flexion ou des fins de cycle.

La logique est une heuristique de posture et d'angle 2D. Les seuils doivent être validés sur les prises réelles. Les retours techniques concernent l'amplitude et l'alignement indicatif des hanches pour les pompes.

## Évaluation

Remplir les deux CSV d'annotations à partir de vidéos réelles, puis suivre le [protocole](docs/PROTOCOLE.md).

```powershell
python evaluation.py data/validation.csv --sortie results/validation
python evaluation.py data/test.csv --sortie results/test
```

Le script compare baseline et version améliorée sur les mêmes points. Il fournit exactitude, MAE complètes/courtes, couverture, faux comptages et matrice de confusion, avec précision/rappel/F1 par classe.

**Résultats exécutés le 23 décembre 2026.** Les 12 tests unitaires réussissent. Le contrôle noir traite 30 images sans faux comptage. Une validation exploratoire sur deux vidéos publiques CC BY-SA 4.0 a permis de régler les seuils. Sur les trois extraits (dont une planche statique), la baseline compte 5 squats et 4 pompes sur 5 et 6 attendus. La version ajustée compte 5 squats et 6 pompes. La MAE des répétitions complètes passe de 0,67 à 0 sur ces extraits. Les deux méthodes classent correctement les trois extraits. Ce jeu concerne une seule personne et a participé au réglage.

Reproduction de la validation exploratoire :

```powershell
python public_samples.py
python evaluation.py data/public/annotations.csv --sortie results/public_final
```

Les [sources et licences](data/public/SOURCES.md), [résultats avant réglage](results/public/evaluation.csv) et [résultats après réglage](results/public_final/evaluation.csv) documentent la comparaison.

## Vérification du 1er janvier 2027

Les 17 tests passent. La [mesure publique](results/verification/evaluation.csv) reproduit 5 squats et 6 pompes après réglage. Sur l'extrait de pompes, la baseline perd 39 mesures sur 1 325 images, contre 11 pour la version améliorée. Sur les 450 images d'une [vidéo CDC de pompes sur les genoux](results/inedit_public/evaluation.csv) encore inutilisée pour le réglage, les deux approches comptent 3 cycles complets sur 3. La [séquence recadrée](results/cadrage/evaluation.csv) ne donne aucun cycle sur 375 images.

### Quatre prises personnelles

Les [annotations et résultats](results/essais_personnels/comparaison.csv) portent sur 1 860 images en 1080p. Le comptage manuel donne 8 pompes et 11 squats. La baseline retrouve 19 cycles. Au premier passage, la version améliorée en compte 15. Après correction du bord inférieur, elle retrouve 19 cycles sur les mêmes clips. La MAE des cycles complets passe de 1 à 0 et l'exactitude vidéo de 3/4 à 4/4. La couverture moyenne par clip passe de 90,3 % à 100 %. Ces résultats concernent un seul sportif et aucun cycle court annoté.

Sur la première prise de pompes, le poignet a été estimé sous le bord inférieur sur 114 images sur 324. Le correctif accepte une marge de 5 % de la hauteur uniquement pour le poignet, avec le seuil de visibilité de 0,60. Un message conseille de reculer la caméra. La version initiale des essais personnels correspond au commit `2f6c685`, le correctif à `70c8ecb`.

Les vidéos personnelles restent locales. Pour reproduire les mesures avec ces fichiers dans `data/videos/`, copier les annotations avant de lancer les commandes suivantes.

```powershell
Copy-Item results/essais_personnels/annotations.csv data/annotations_personnelles.csv
python evaluation.py data/annotations_personnelles.csv --sortie results/personnel/reproduction
python stabilite.py results/personnel/reproduction
python benchmark.py data/annotations_personnelles.csv --sortie results/personnel/debit.csv
```

Les [mesures de débit personnelles](results/essais_personnels/debit.csv) donnent 12,80 FPS pour la baseline et 13,04 FPS après correction. Chaque méthode a traité les quatre clips séparément sans affichage. Les extraits publics ci-dessous permettent aussi de tester le projet sans accès aux prises personnelles.

```powershell
python public_samples.py
python robustesse.py
python evaluation.py data/public/annotations.csv --sortie results/verification
python evaluation.py data/public/inedit_public.csv --sortie results/inedit_public
python evaluation.py data/public/cadrage.csv --sortie results/cadrage
python stabilite.py results/verification
python benchmark.py data/public/annotations.csv
```

Le [débit](results/debit.csv) sur 1 790 images est de 16,63 FPS pour la baseline et 16,89 FPS pour la version améliorée. Les deux passages distincts incluent l'initialisation, la lecture, MediaPipe et les règles. Les FPS du pipeline comparé dans evaluation.csv incluent les deux méthodes et les exports. L'affichage est exclu. Le matériel et la charge de la machine influencent ces mesures.

## Références

- [MediaPipe Pose (documentation de l'API utilisée)](https://chuoling.github.io/mediapipe/solutions/pose.html)
- [MoveNet, TensorFlow Hub](https://www.tensorflow.org/hub/tutorials/movenet)
- [OpenPose, CMU](https://github.com/CMU-Perceptual-Computing-Lab/openpose)

## Remise

Le [guide de soutenance](docs/SOUTENANCE.md) contient le plan oral et les questions techniques. La [matrice de conformité](docs/CONFORMITE.md) précise les vérifications et ce qui dépend encore des vidéos. Le [dépôt GitHub](https://github.com/asserrhouma/SmartGym) est privé en préparation de la remise. Les personnes filmées doivent avoir donné leur accord. Les vidéos brutes sont ignorées par Git.

La [vidéo de démonstration publique](livrables/Demonstration_Publique_CC_BY_SA.mp4) montre le fonctionnement réel de l'interface sur les deux exercices. Elle contient les crédits des sources. Pour reproduire le contrôle de l'interface, exécuter `python control_video.py` puis `python ui_smoke.py` dans une session bureau Windows.

[Rapport technique](livrables/Rapport_SmartGym_Asser_Rhouma.pdf) · [Présentation](livrables/Soutenance_SmartGym_Asser_Rhouma.pptx) · [Fiche de révision](livrables/Fiche_revision_SmartGym.pdf) · [Liste de remise](docs/DEPOT.md)

