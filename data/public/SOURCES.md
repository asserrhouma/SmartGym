# Données publiques de faisabilité

Ces clips constituent une vérification exploratoire sur des mouvements réels. Ils proviennent de deux fichiers de la même personne, publiés sous licence CC BY-SA 4.0. Les extraits ne remplacent pas les vidéos filmées par l'étudiant demandées par le cahier des charges.

| Source | Auteur | Licence | Extrait (s) | Annotation manuelle |
|---|---|---|---|---|
| [Kettlebell racked squat](https://commons.wikimedia.org/wiki/File:Kettlebell_racked_squat.webm) | Taco fleur / Cavemantraining, 11/12/2017 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | 2,00–14,50 | 5 squats complets, 0 courts |
| [Interval Push-ups](https://commons.wikimedia.org/wiki/File:Interval_Push-ups.webm) | Taco fleur / Cavemantraining, 01/12/2017 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | 4,50–48,65 | 6 pompes complètes, 0 courtes |
| Interval Push-ups (même source) | Taco fleur / Cavemantraining | CC BY-SA 4.0 | 9,00–12,00 | planche haute statique, 0 répétition |

Les annotations ont été réalisées manuellement sur des planches d'images horodatées avant lancement de l'algorithme. Le premier extrait montre cinq minima vers 3,75 / 6 / 7,75 / 10 / 12,25 s du fichier original. Le second montre six minima vers 7,5 / 15 / 22,5 / 31,5 / 39 / 47 s. Les deux vidéos ont des variants avec kettlebells. La planche est un contrôle statique extrait de la même vidéo, donc non indépendant.

Modifications : découpage temporel des extraits en MP4 sans audio. Les extraits et les vidéos annotées dérivées conservent la licence CC BY-SA 4.0 et l'attribution. Les médias bruts restent locaux et sont ignorés par Git. Les données CSV, métriques et le script de préparation sont reproductibles avec les sources originales. Aucun réglage ne sera validé exclusivement à partir de ce petit échantillon.

## Vérifications du 1er janvier 2027

La source [Muscle Strengthening at Home - Push-ups](https://commons.wikimedia.org/wiki/File:Muscle_Strengthening_at_Home_-_Push-ups.webm) (CDC, domaine public) avait été examinée visuellement en décembre. Sa séquence de 49,5 à 64,5 s est utilisée pour la première fois par le pipeline le 1er janvier. Trois pompes sur les genoux sont annotées manuellement avant l'inférence, avec les positions basses vers 53, 58 et 62,5 s. La séquence est distincte des clips de réglage. L'annotation indique une variante de la classe Pompe. La vidéo [Squats Wikipedia](https://commons.wikimedia.org/wiki/File:Squats_Wikipedia.webm) (CRiles23, CC BY-SA 3.0) reste écartée car le cadrage change et le cycle visible commence en bas.

Le contrôle de cadrage reprend les 375 images de squat_public.mp4 en ne conservant que leur moitié supérieure. L'objectif est de refuser une mesure sans jambes visibles. Ce test artificiel dépend de la vidéo de validation. Les extraits sont produits par robustesse.py et leurs annotations sont dans inedit_public.csv et cadrage.csv.

