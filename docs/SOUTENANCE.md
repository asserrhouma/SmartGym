# Préparer la soutenance

## Déroulé (environ 7 à 9 minutes)

1. 45 s — problème et objectifs. Reconnaître deux mouvements, compter les cycles et donner un retour immédiat.
2. 1 min — modèle de pose et choix. Expliquer MediaPipe, la comparaison documentaire avec MoveNet et OpenPose.
3. 1 min 30 — architecture et calcul des angles. Montrer genou et coude, produit scalaire, automate à états.
4. 1 min — différences entre la baseline et la version améliorée, y compris les pertes de suivi.
5. 1 min — résultats du 1er janvier, mesures de débit et limites de l'échantillon.
6. 2 min — démonstration de l'interface et vidéo inédite. Exporter le CSV.
7. 30 s — conclusion et perspectives.

## Questions probables et réponses

**Qu'est-ce qu'un landmark ?** Un point anatomique estimé, par exemple le genou, avec des coordonnées et une mesure de visibilité.

**Détection et tracking ?** Détecter localise une personne. Le tracking conserve la localisation des points d'une image à la suivante. MediaPipe relance la détection si le suivi échoue.

**Pourquoi MediaPipe ?** 33 points corporels, suivi vidéo déjà intégré, modèle préentraîné et installation Python accessible. Les 17 points de MoveNet suffiraient aussi pour les angles choisis. OpenPose prend en charge plusieurs personnes, ce qui dépasse le scénario mono-sportif actuel.

**Pourquoi convertir en pixels ?** Les coordonnées x et y sont normalisées par deux dimensions différentes. Les convertir évite une distorsion de l'angle due au rapport largeur/hauteur.

**Comment calculer l'angle du genou ?** Le vecteur genou→hanche et le vecteur genou→cheville forment un angle. Le cosinus est leur produit scalaire divisé par le produit des normes. On applique arccos puis on convertit en degrés. Le même calcul au coude sert aux pompes.

**Pourquoi une médiane de trois valeurs ?** Elle atténue un pic isolé. Le filtre apporte un petit retard, surtout si la fréquence vidéo est faible.

**Pourquoi plusieurs seuils ?** Une extension à 155° pour le squat ou 150° pour la pompe arme le compteur, une flexion sous 135° commence un cycle, puis un retour haut le termine. L'amplitude est complète si le minimum est ≤100° au genou ou ≤95° au coude. Les seuils ont été choisis à partir des extraits publics. Le dernier squat de la deuxième prise personnelle atteint 89,5° au genou selon l'angle filtré.

**Pourquoi le changement de côté annule le cycle ?** Le côté droit et le côté gauche peuvent avoir des angles différents. Annuler évite de compter un saut de mesure.

**Qu'est-ce que la généralisation ?** La capacité à fonctionner sur des prises qui n'ont pas servi à régler les seuils.

**Pourquoi pas de fine-tuning ?** MediaPipe fournit déjà les points utiles. Le projet exploite ces points via une logique explicable. Un entraînement nécessiterait suffisamment d'annotations et une justification.

**Pourquoi MAE et exactitude ?** L'exactitude mesure la classification des clips. La MAE mesure l'écart moyen de comptage. Une bonne classification peut coexister avec un mauvais comptage.

**Quel résultat présenter ?** Sur quatre vidéos personnelles, le comptage manuel donne 8 pompes et 11 squats. La baseline retrouve les 19 cycles. Le premier essai de la version améliorée donne 15 cycles, avec quatre pompes manquées dans une seule vidéo. Après correction, les 19 cycles sont retrouvés sur les mêmes prises. Le test du jury reste à faire sur une nouvelle vidéo.

**Pourquoi quatre pompes ont-elles été manquées ?** Dans la première prise personnelle, le poignet estimé dépassait le bord inférieur sur 114 images sur 324. La règle stricte interrompait les cycles. Une marge de 5 % de la hauteur de l'image est admise uniquement sous le poignet, avec une visibilité d'au moins 0,60. Les jambes restent contrôlées dans le cadre.

**Le test CDC est-il indépendant ?** Le fichier est distinct des sources de réglage. Les deux méthodes retrouvent les 3 pompes sur les genoux. Cette seule séquence ne suffit pas à évaluer tous les sportifs. Aucune répétition courte n'a été annotée dans les clips publics.

**Que mesure le débit ?** Le nombre d'images traitées divisé par la durée de traitement. Sur 1 860 images personnelles, la baseline atteint 12,80 FPS et la version corrigée 13,04 FPS. Les deux passages utilisent le même modèle sans interface ni écriture CSV. Les vidéos ont été enregistrées à environ 30 FPS.

**Pourquoi le système peut-il afficher Pompe pendant une planche ?** Il affiche la posture instantanée. Une planche statique ne déclenche ni flexion ni fin de cycle. Le vote vidéo reste donc à Aucun.

**Que faire si une jambe sort de l'image ?** Reculer pour cadrer le corps entier. Les points utiles hors de l'image sont rejetés. Une interruption supérieure à 0,35 s annule le cycle commencé.

**Limites ?** Les quatre prises personnelles montrent une seule personne. Les angles sont des projections 2D sensibles au cadrage et aux occultations. Aucun cycle court n'a été annoté sur ces prises. Le résultat après correction mesure l'effet du réglage sur les mêmes vidéos.

## Démonstration devant le jury

- Ouvrir Smart Gym et présenter le choix Webcam ou Ouvrir vidéo.
- Charger un clip de squat annoté et montrer les points, l'angle du genou et les compteurs.
- Charger un clip de pompe et montrer l'angle du coude et un retour du coach.
- Exporter un CSV et montrer plusieurs lignes. Terminer par les résultats réellement mesurés.
- Garder la vidéo inédite hors du montage : elle est réservée au jury.

Pour générer une vidéo annotée d'un clip réel :

```powershell
python app.py data/videos/clip.mp4 --sans-ecran --video-annotee livrables/demo_clip.mp4 --csv results/demo_clip.csv
```

Pour enregistrer automatiquement l'interface Windows pendant deux analyses réelles, utiliser les chemins des clips annotés :

```powershell
python record_demo.py data/videos/squat.mp4 data/videos/pompe.mp4 --sortie livrables/Demonstration_SmartGym.mp4
```

Le script capture uniquement la fenêtre Smart Gym, en montrant les compteurs de chaque session. On peut également utiliser la capture d'écran Windows ou OBS pour ajouter une introduction orale et l'export CSV. La vidéo finale doit montrer réellement l'application et un sportif. L'aperçu sur le contrôle artificiel sert uniquement à vérifier l'enregistrement.

