"""Contrôle négatif reproductible : vidéo noire sans aucun sportif."""
import csv
from pathlib import Path
from app import analyse
from evaluation import evaluate


def main():
    import cv2
    import numpy as np
    directory = Path("results/control")
    directory.mkdir(parents=True, exist_ok=True)
    video = directory / "sans_personne.mp4"
    writer = cv2.VideoWriter(str(video), cv2.VideoWriter_fourcc(*"mp4v"), 10, (320, 240))
    if not writer.isOpened():
        raise RuntimeError("Impossible de créer le contrôle vidéo")
    for _ in range(30):
        writer.write(np.zeros((240, 320, 3), dtype=np.uint8))
    writer.release()
    annotations = directory / "annotations.csv"
    with annotations.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["video", "exercice", "completes", "courtes", "personne", "conditions"],
                                [video.name, "Aucun", 0, 0, "aucune", "controle noir synthetique"]])
    summary = evaluate(annotations, directory)
    for method in ("baseline", "amelioree"):
        result = summary[method]
        assert result["exactitude"] == 1 and result["faux_comptages"] == 0
        assert result["couverture_moyenne"] == 0
    print("Contrôle vidéo réussi : aucune détection exploitable ou répétition parasite.")


if __name__ == "__main__":
    main()

