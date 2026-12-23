# Préparer la soutenance

## Déroulé (environ 7 à 9 minutes)

1. 45 s — problème et objectifs. Reconnaître deux mouvements, compter les cycles et donner un retour immédiat.
2. 1 min — modèle de pose et choix. Expliquer MediaPipe, la comparaison documentaire avec MoveNet et OpenPose.
3. 1 min 30 — architecture et calcul des angles. Montrer genou et coude, produit scalaire, automate à états.
4. 1 min — différences entre la baseline et la version améliorée, y compris les pertes de suivi.
5. 1 min — expérience, métriques, résultats réels et limitations. Actualiser après les essais.
6. 2 min — démonstration de l'interface et vidéo inédite. Exporter le CSV.
7. 30 s — conclusion et perspectives.

## Questions probables et réponses

**Qu'est-ce qu'un landmark ?** Un point anatomique estimé, par exemple le genou, avec des coordonnées et une mesure de visibilité.

**Détection et tracking ?** Détecter localise une personne. Le tracking conserve la localisation des points d'une image à la suivante. MediaPipe relance la détection si le suivi échoue.

**Pourquoi MediaPipe ?** 33 points corporels, suivi vidéo déjà intégré, modèle préentraîné et installation Python accessible. Les 17 points de MoveNet suffiraient aussi pour les angles choisis. OpenPose prend en charge plusieurs personnes, ce qui dépasse le scénario mono-sportif actuel.

**Pourquoi convertir en pixels ?** Les coordonnées x et y sont normalisées par deux dimensions différentes. Les convertir évite une distorsion de l'angle due au rapport largeur/hauteur.

**Comment calculer l'angle du genou ?** Le vecteur genou→hanche et le vecteur genou→cheville forment un angle. Le cosinus est leur produit scalaire divisé par le produit des normes. On applique arccos puis on convertit en degrés. Le même calcul au coude sert aux pompes.

**Pourquoi une médiane de trois valeurs ?** Elle atténue un pic isolé. Le filtre apporte un petit retard, surtout si la fréquence vidéo est faible.

**Pourquoi plusieurs seuils ?** Une extension à 155° pour le squat ou 150° pour la pompe arme le compteur, une flexion sous 135° commence un cycle, puis un retour haut le termine. L'amplitude est complète si le minimum est ≤100° au genou ou ≤95° au coude. Sur les extraits publics, quelques angles en extension des pompes étaient proches de 150–155° et des confusions de posture apparaissaient. Le réglage et les règles géométriques ont corrigé ces cas. Il reste à vérifier ces paramètres sur des vidéos propres inédites.

**Pourquoi le changement de côté annule le cycle ?** Le côté droit et le côté gauche peuvent avoir des angles différents. Annuler évite de compter un saut de mesure.

**Qu'est-ce que la généralisation ?** La capacité à fonctionner sur des prises qui n'ont pas servi à régler les seuils.

**Pourquoi pas de fine-tuning ?** MediaPipe fournit déjà les points utiles. Le projet exploite ces points via une logique explicable. Un entraînement nécessiterait suffisamment d'annotations et une justification.

**Pourquoi MAE et exactitude ?** L'exactitude mesure la classification des clips. La MAE mesure l'écart moyen de comptage. Une bonne classification peut coexister avec un mauvais comptage.

**Limites ?** Une personne, vue de profil, pas d'angles 3D validés, seuils non cliniques, occlusions, vêtements et lumière, posture statique ressemblant à un exercice. La classification posture n'est pas une preuve de mouvement. Les vraies performances dépendent des essais réels.

## Vidéo de démonstration (60–90 s)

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

