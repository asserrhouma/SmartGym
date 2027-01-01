"""Pipeline vidéo partagé par le terminal, l'interface et l'évaluation."""
import argparse
import csv
import math
import time
from collections import Counter as Votes
from dataclasses import dataclass
from pathlib import Path

import baseline
from movement import Counter, measure

FIELDS = ["seconde", "exercice", "angle", "angle_filtre", "visibilite", "cote",
          "etat", "conseil", "squats", "squats_courts", "pompes", "pompes_courtes"]


@dataclass
class Result:
    totals: dict
    valid: int
    frames: int
    votes: dict
    seconds: float
    baseline_totals: dict
    baseline_valid: int
    baseline_votes: dict
    stopped: bool = False
    rule_seconds: float = 0.0
    baseline_rule_seconds: float = 0.0


def analyse(source, headless=False, output="suivi.csv", mode="Auto",
            complexity=1, callback=None, stop=None, annotated_video=None,
            compare=False, realtime=False):
    import cv2
    import mediapipe as mp

    camera = isinstance(source, int)
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        cap.release()
        raise ValueError("Source vidéo inaccessible")
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not math.isfinite(fps) or fps <= 0:
        fps = 30.0
    counter, base = Counter(), baseline.Counter()
    votes, base_votes = Votes(), Votes()
    start = time.monotonic()
    n = seen = base_seen = 0
    rule_time = base_time = 0.0
    alert, until = "", -1
    video_writer = None
    stopped = False
    output = Path(output)
    try:
        if not camera and Path(source).resolve() == output.resolve():
            raise ValueError("Choisir un fichier CSV différent de la vidéo source.")
        if annotated_video and Path(annotated_video).resolve() in (output.resolve(), Path(source).resolve() if not camera else None):
            raise ValueError("La vidéo annotée doit avoir un chemin distinct.")
        output.parent.mkdir(parents=True, exist_ok=True)
        with mp.solutions.pose.Pose(model_complexity=complexity, smooth_landmarks=True,
                                    min_detection_confidence=.5, min_tracking_confidence=.5) as pose, \
                output.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(FIELDS)
            base_file = output.with_name(output.stem + "_baseline.csv")
            import contextlib
            with (base_file.open("w", newline="", encoding="utf-8") if compare else contextlib.nullcontext()) as bf:
                bw = csv.writer(bf) if bf else None
                if bw:
                    bw.writerow(["seconde", "exercice", "angle", "etat", "squats", "squats_courts", "pompes", "pompes_courtes"])
                while True:
                    if stop and stop():
                        stopped = True
                        break
                    ok, img = cap.read()
                    if not ok:
                        break
                    t = time.monotonic() - start if camera else n / fps
                    n += 1
                    h, w = img.shape[:2]
                    result = pose.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
                    lm = result.pose_landmarks
                    points = [(p.x*w, p.y*h, p.visibility) for p in lm.landmark] if lm else None
                    before = time.perf_counter()
                    m = measure(points, mode, counter.side, (w, h))
                    msg = counter.update(t, m)
                    rule_time += time.perf_counter() - before
                    if m:
                        seen += 1
                        if counter.kind == m.kind and (counter.state == "En mouvement" or
                                                       msg in ("Complète", "Amplitude courte")):
                            votes[m.kind] += 1
                    if bw:
                        before = time.perf_counter()
                        bm = baseline.measure(points)
                        bmsg = base.update(t, bm)
                        base_time += time.perf_counter() - before
                        if bm:
                            base_seen += 1
                            if base.state == "En mouvement" or bmsg in ("Complete", "Amplitude courte"):
                                base_votes[bm[0]] += 1
                        bw.writerow([round(t, 3), bm[0] if bm else "", round(bm[1], 1) if bm else "",
                                     bmsg, *base.totals["Squat"], *base.totals["Pompe"]])
                    if not m or counter.kind != m.kind or counter.state == "En mouvement":
                        until = -1
                    if msg in ("Complète", "Amplitude courte"):
                        alert, until = msg, t + 1.2
                    presentation = alert if m and t < until else msg
                    filtered = counter.filtered_angle if m and counter.kind == m.kind else None
                    writer.writerow([round(t, 3), m.kind if m else "", round(m.value, 1) if m else "",
                                     round(filtered, 1) if filtered is not None else "",
                                     round(m.confidence, 3) if m else "", m.side if m else "", msg,
                                     m.feedback if m else "", *counter.totals["Squat"], *counter.totals["Pompe"]])
                    if not headless or callback or annotated_video:
                        if lm:
                            mp.solutions.drawing_utils.draw_landmarks(
                                img, lm, mp.solutions.pose.POSE_CONNECTIONS,
                                mp.solutions.drawing_utils.DrawingSpec(color=(153, 211, 52), thickness=2, circle_radius=2),
                                mp.solutions.drawing_utils.DrawingSpec(color=(190, 220, 200), thickness=2))
                        if m:
                            for x, y, _ in m.joint:
                                cv2.circle(img, (int(x), int(y)), 6, (65, 220, 255), -1)
                        if annotated_video or not headless and callback is None:
                            lines = [f"{m.kind} | {m.value:.0f} deg" if m else "Corps a recentrer",
                                     presentation.replace("è", "e").replace("é", "e"),
                                     *[f"{k}: {a} completes / {b} courtes" for k, (a, b) in counter.totals.items()]]
                            for i, line in enumerate(lines):
                                cv2.putText(img, line, (12, 30 + i*29), cv2.FONT_HERSHEY_SIMPLEX,
                                            .65, (125, 255, 185), 2, cv2.LINE_AA)
                        if annotated_video:
                            if video_writer is None:
                                target = Path(annotated_video)
                                target.parent.mkdir(parents=True, exist_ok=True)
                                video_writer = cv2.VideoWriter(str(target), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
                                if not video_writer.isOpened():
                                    raise RuntimeError("Écriture vidéo impossible")
                            video_writer.write(img)
                        if callback:
                            confirmed = m if m and counter.kind == m.kind else None
                            callback(img, confirmed, filtered, presentation, counter.totals, seen, n, t,
                                     counter.phase if confirmed else "En attente")
                        elif not headless:
                            cv2.imshow("Smart Gym | Q pour quitter", img)
                            if cv2.waitKey(1) & 255 in (27, 113):
                                stopped = True
                                break
                    if realtime and not camera:
                        delay = start + (n / fps) - time.monotonic()
                        if delay > 0:
                            time.sleep(min(delay, 0.1))
    finally:
        cap.release()
        if video_writer is not None:
            video_writer.release()
        if not headless and callback is None:
            cv2.destroyAllWindows()
    if not n and not stopped:
        raise ValueError("Aucune image décodée")
    return Result(counter.totals, seen, n, dict(votes), time.monotonic()-start,
                  base.totals, base_seen, dict(base_votes), stopped, rule_time, base_time)


def main():
    p = argparse.ArgumentParser(description="Smart Gym Assistant")
    p.add_argument("video", nargs="?", default=None)
    p.add_argument("--camera", type=int, default=0)
    p.add_argument("--sans-ecran", action="store_true")
    p.add_argument("--interface", action="store_true")
    p.add_argument("--mode", choices=["Auto", "Squat", "Pompe"], default="Auto")
    p.add_argument("--complexite", type=int, choices=[0, 1, 2], default=1)
    p.add_argument("--csv", default="suivi.csv")
    p.add_argument("--video-annotee")
    args = p.parse_args()
    if args.interface:
        from ui import main as launch
        launch()
    else:
        result = analyse(args.video if args.video is not None else args.camera,
                         args.sans_ecran, args.csv, args.mode, args.complexite,
                         annotated_video=args.video_annotee)
        print(result.totals, f"{result.valid}/{result.frames} images exploitables")


if __name__ == "__main__":
    main()

