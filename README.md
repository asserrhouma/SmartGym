# Smart Gym Assistant

Smart Gym suit les squats et les pompes à partir d’une vidéo ou d’une webcam. Il affiche les articulations, mesure la flexion du genou ou du coude et compte les répétitions. Chaque séance peut être exportée en CSV.

![Analyse de trois pompes sur les genoux dans Smart Gym](assets/interface.png)

*Extrait de Muscle Strengthening at Home, Push-ups, CDC. Suivi et compteurs ajoutés.*

[Voir la démonstration](livrables/Demonstration_Publique_CC_BY_SA.mp4) · [Rapport technique](livrables/Rapport_SmartGym_Asser_Rhouma.pdf) · [Présentation](livrables/Soutenance_SmartGym_Final.pptx)

## Installation

Python 3.12 avec Tkinter est nécessaire. Sous Windows, depuis le dossier du projet :

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\launch.bat
```

Le mode **Auto** reconnaît les deux exercices. La vue de profil avec le corps entier dans le cadre facilite le suivi. **Ouvrir vidéo** lance la lecture d’un fichier. **Webcam** utilise la caméra sélectionnée. Les traces de séance sont enregistrées dans `results/sessions/`.

## Fonctionnement

OpenCV lit la vidéo et MediaPipe Pose suit 33 points du corps. Smart Gym utilise trois articulations pour calculer chaque angle en 2D.

| Exercice | Articulations | Position haute | Amplitude complète |
|---|---|---:|---:|
| Squat | Hanche, genou, cheville | ≥ 155° | ≤ 100° |
| Pompe | Épaule, coude, poignet | ≥ 150° | ≤ 95° |

Une flexion sous 135° lance le cycle. Le retour en position haute valide la répétition. Si l’angle minimal reste au-dessus du seuil d’amplitude complète, le cycle est classé comme court. Une médiane sur trois images réduit les variations isolées.

## Résultats

Sur quatre vidéos filmées de profil, le comptage manuel donne **11 squats et 8 pompes**. La méthode initiale compte 19 répétitions. La première version améliorée en compte 15, puis 19 après correction du suivi du poignet au bord de l’image.

| Mesure | Méthode initiale | Avant correction | Après correction |
|---|---:|---:|---:|
| Vidéos correctement classées | 4/4 | 3/4 | 4/4 |
| Erreur moyenne par vidéo | 0 | 1 | 0 |
| Débit sans affichage | 12,80 FPS | Non mesuré | 13,04 FPS |

La correction a été vérifiée sur les mêmes prises. Les quatre vidéos montrent une seule personne et ne contiennent aucune répétition courte annotée.

[Comparaison par vidéo](results/essais_personnels/comparaison.csv) · [Mesures de débit](results/essais_personnels/debit.csv) · [Résultats sur les extraits publics](results/verification/evaluation.csv)

## Reproduire les essais publics

Les scripts préparent les extraits à partir des [sources publiques](data/public/SOURCES.md). Les annotations indiquent l’exercice et le nombre de cycles comptés à la main.

```powershell
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe public_samples.py
.\.venv\Scripts\python.exe evaluation.py data/public/annotations.csv --sortie results/reproduction
.\.venv\Scripts\python.exe benchmark.py data/public/annotations.csv --sortie results/reproduction/debit.csv
```

