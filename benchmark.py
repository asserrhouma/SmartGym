"""Débit de chaque méthode sur les mêmes clips, en deux passes distinctes."""
import argparse
import csv
import time
from pathlib import Path

import cv2
import mediapipe as mp

import baseline
import movement


def run(path, method):
    """Chronométrer lecture, pose et règles. Exclure affichage et CSV."""
    start = time.perf_counter()
    cap = cv2.VideoCapture(str(path))
    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not cap.isOpened() or fps <= 0:
            raise ValueError(f"Vidéo inaccessible ou fréquence invalide : {path}")
        counter = method.Counter()
        n = 0
        with mp.solutions.pose.Pose(model_complexity=1, smooth_landmarks=True) as pose:
            while True:
                ok, image = cap.read()
                if not ok:
                    break
                h, w = image.shape[:2]
                landmarks = pose.process(cv2.cvtColor(image, cv2.COLOR_BGR2RGB)).pose_landmarks
                points = [(p.x*w, p.y*h, p.visibility) for p in landmarks.landmark] if landmarks else None
                if method is baseline:
                    measurement = baseline.measure(points)
                else:
                    measurement = movement.measure(points, preferred_side=counter.side, frame_size=(w, h))
                counter.update(n/fps, measurement)
                n += 1
    finally:
        cap.release()
    if not n:
        raise ValueError("Aucune image décodée")
    elapsed = time.perf_counter() - start
    return [path.name, method.__name__, n, round(elapsed, 6), round(n/elapsed, 2),
            *counter.totals["Squat"], *counter.totals["Pompe"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("annotations", type=Path)
    parser.add_argument("--sortie", type=Path, default=Path("results/debit.csv"))
    args = parser.parse_args()
    with args.annotations.open(encoding="utf-8-sig", newline="") as f:
        clips = [args.annotations.parent / row["video"] for row in csv.DictReader(f)]
    if not clips:
        raise ValueError("Aucun clip à mesurer.")
    rows = []
    for path in clips:
        for method in (baseline, movement):
            row = run(path, method)
            print(row, flush=True)
            rows.append(row)
    args.sortie.parent.mkdir(exist_ok=True, parents=True)
    with args.sortie.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["video", "methode", "images", "secondes", "fps", "squats",
                         "squats_courts", "pompes", "pompes_courtes"])
        writer.writerows(rows)
    for method in (baseline, movement):
        selected = [row for row in rows if row[1] == method.__name__]
        fps = sum(row[2] for row in selected)/sum(row[3] for row in selected)
        print(f"{method.__name__} : {fps:.2f} images/s")


if __name__ == "__main__":
    main()
