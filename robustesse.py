"""Prépare le test public indépendant et le contrôle de cadrage."""
from pathlib import Path
import csv
from urllib.request import Request, urlopen
import cv2

DATA = Path("data/public")
URL = "https://upload.wikimedia.org/wikipedia/commons/1/18/Muscle_Strengthening_at_Home_-_Push-ups.webm"


def extract(source, output, start, end, crop=False):
    capture = cv2.VideoCapture(str(source))
    if not capture.isOpened():
        raise ValueError(f"Source inaccessible : {source}")
    fps = capture.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        capture.release()
        raise ValueError("Fréquence vidéo invalide")
    width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if crop:
        height = height // 4 * 2
    writer = cv2.VideoWriter(str(output), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
    try:
        if not writer.isOpened():
            raise RuntimeError("Impossible de créer l'extrait")
        for i in range(round(end*fps)):
            ok, frame = capture.read()
            if not ok:
                raise ValueError("Vidéo source trop courte")
            if i >= round(start*fps):
                writer.write(frame[:height])
    finally:
        capture.release()
        writer.release()


def prepare():
    DATA.mkdir(parents=True, exist_ok=True)
    source = DATA / "pompe_source.webm"
    if not source.exists():
        request = Request(URL, headers={"User-Agent": "SmartGymAcademic/1.0"})
        with urlopen(request, timeout=60) as response:
            source.write_bytes(response.read())
    extract(source, DATA / "pompes_genoux.mp4", 49.5, 64.5)
    extract(DATA / "squat_public.mp4", DATA / "cadrage.mp4", 0, 12.5, crop=True)
    header = ["video", "exercice", "completes", "courtes", "personne", "conditions"]
    cases = [
        ("inedit_public.csv", ["pompes_genoux.mp4", "Pompe", 3, 0, "P-public-02", "CDC, profil, appui sur les genoux"]),
        ("cadrage.csv", ["cadrage.mp4", "Aucun", 0, 0, "P-public-01", "moitié haute uniquement, contrôle de rejet"]),
    ]
    for filename, row in cases:
        with (DATA / filename).open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([header, row])


if __name__ == "__main__":
    prepare()
