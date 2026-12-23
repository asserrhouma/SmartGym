"""Reproduire la préparation des deux extraits publics de faisabilité."""
from pathlib import Path
import csv
import urllib.request
import cv2

DIRECTORY = Path("data/public")
SOURCES = {
    "squat_kettlebell.webm": "https://upload.wikimedia.org/wikipedia/commons/2/29/Kettlebell_racked_squat.webm",
    "pompe_interval.webm": "https://upload.wikimedia.org/wikipedia/commons/9/98/Interval_Push-ups.webm",
}
# Annotations manuelles réalisées sur les images avant l'analyse Smart Gym.
CLIPS = [
    ("squat_kettlebell.webm", 2.0, 14.5, "squat_public.mp4", "Squat", 5, 0, "profil oblique extérieur kettlebell"),
    ("pompe_interval.webm", 4.5, 48.65, "pompe_public.mp4", "Pompe", 6, 0, "profil extérieur lent, mains sur kettlebells"),
    ("pompe_interval.webm", 9.0, 12.0, "planche_public.mp4", "Aucun", 0, 0, "planche statique, extrait de la même source"),
]


def prepare():
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    for filename, url in SOURCES.items():
        target = DIRECTORY / filename
        if not target.exists():
            req = urllib.request.Request(url, headers={"User-Agent": "SmartGymAcademic/1.0"})
            with urllib.request.urlopen(req, timeout=60) as response:
                target.write_bytes(response.read())
    rows = [["video", "exercice", "completes", "courtes", "personne", "conditions"]]
    for filename, start, end, output, label, full, short, condition in CLIPS:
        cap = cv2.VideoCapture(str(DIRECTORY / filename))
        if not cap.isOpened():
            raise ValueError(filename)
        fps = cap.get(cv2.CAP_PROP_FPS)
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        writer = cv2.VideoWriter(str(DIRECTORY / output), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
        if not writer.isOpened():
            cap.release()
            raise RuntimeError("Écriture impossible")
        try:
            for index in range(round(end * fps)):
                ok, frame = cap.read()
                if not ok:
                    raise ValueError("Vidéo source trop courte")
                if index >= round(start * fps):
                    writer.write(frame)
        finally:
            cap.release()
            writer.release()
        rows.append([output, label, full, short, "P-public-01", condition])
    with (DIRECTORY / "annotations.csv").open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    print("Extraits et annotations préparés. Voir data/public/SOURCES.md.")


if __name__ == "__main__":
    prepare()

