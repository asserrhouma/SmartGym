# Vidéos et annotations

Les extraits sont découpés sans audio. Les répétitions ont été comptées à la main sur des images horodatées avant l’analyse automatique.

| Vidéo originale | Auteur et licence | Extrait en secondes | Comptage |
|---|---|---|---|
| [Kettlebell racked squat](https://commons.wikimedia.org/wiki/File:Kettlebell_racked_squat.webm) | Taco Fleur, Cavemantraining, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | 2,00 à 14,50 | 5 squats |
| [Interval Push-ups](https://commons.wikimedia.org/wiki/File:Interval_Push-ups.webm) | Taco Fleur, Cavemantraining, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | 4,50 à 48,65 | 6 pompes |
| Interval Push-ups, même source | Taco Fleur, Cavemantraining, CC BY-SA 4.0 | 9,00 à 12,00 | Planche statique, 0 cycle |
| [Muscle Strengthening at Home, Push-ups](https://commons.wikimedia.org/wiki/File:Muscle_Strengthening_at_Home_-_Push-ups.webm) | Centers for Disease Control and Prevention, domaine public | 49,50 à 64,50 | 3 pompes sur les genoux |

Les trois premiers extraits servent au réglage des seuils. Le dernier provient d’une autre vidéo et montre une autre personne. Le contrôle de cadrage conserve uniquement la moitié supérieure de l’extrait de squats.

Le script `public_samples.py` prépare les trois premiers extraits. Le script `robustesse.py` prépare la séquence de pompes sur les genoux et le contrôle de cadrage. Les annotations correspondantes sont dans `annotations.csv`, `inedit_public.csv` et `cadrage.csv`.

La démonstration publique associe le squat avec kettlebell et les pompes sur les genoux. Smart Gym ajoute les articulations, les angles et les compteurs. Le montage est diffusé sous [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

