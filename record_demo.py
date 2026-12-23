"""Enregistrer l'interface réelle pendant la lecture d'un ou plusieurs clips."""
import argparse
from pathlib import Path
import time

def record(clips, destination, screenshot=None, credits=None):
    import cv2
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont, ImageGrab
    from ui import SmartGym

    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    root = SmartGym()
    root.geometry("1100x720+10+10")
    root.update()
    fps = 12
    writer = cv2.VideoWriter(str(destination), cv2.VideoWriter_fourcc(*"mp4v"), fps, (1100, 720))
    if not writer.isOpened():
        root.destroy()
        raise RuntimeError("Impossible de créer la vidéo de démonstration.")

    def capture():
        root.update()
        img = ImageGrab.grab(window=int(root.wm_frame(), 16)).convert("RGB")
        frame = cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR)
        writer.write(cv2.resize(frame, (1100, 720)))

    def wait_seconds(seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            started = time.monotonic()
            capture()
            time.sleep(max(0, 1/fps-(time.monotonic()-started)))

    try:
        wait_seconds(1.5)
        for clip in clips:
            root.start(str(clip), clip.name)
            while root.worker.is_alive():
                started = time.monotonic()
                capture()
                time.sleep(max(0, 1/fps-(time.monotonic()-started)))
            wait_seconds(2)
            if root.status.get() != "Analyse terminée":
                raise RuntimeError(f"Analyse interrompue : {clip}")
        if screenshot:
            ImageGrab.grab(window=int(root.wm_frame(), 16)).save(screenshot)
        if credits:
            card = Image.new("RGB", (1100, 720), "#111827")
            painter = ImageDraw.Draw(card)
            title_font = ImageFont.truetype("arialbd.ttf", 36)
            body_font = ImageFont.truetype("arial.ttf", 23)
            painter.text((65, 70), "Sources des images analysées", font=title_font, fill="#a3e635")
            painter.multiline_text((65, 160), Path(credits).read_text(encoding="utf-8-sig"),
                                   font=body_font, fill="#f8fafc", spacing=15)
            credit_frame = cv2.cvtColor(np.asarray(card), cv2.COLOR_RGB2BGR)
            for _ in range(fps*7):
                writer.write(credit_frame)
    finally:
        root.stop_event.set()
        if root.worker:
            root.worker.join(timeout=5)
        writer.release()
        root.destroy()
    check = cv2.VideoCapture(str(destination))
    n = int(check.get(cv2.CAP_PROP_FRAME_COUNT))
    check.release()
    if not n:
        raise RuntimeError("Vidéo de démonstration vide.")
    print(f"Vidéo de démonstration : {destination} ({n/fps:.1f} s)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Enregistre Smart Gym sur Windows.")
    parser.add_argument("videos", nargs="+", type=Path)
    parser.add_argument("--sortie", default="livrables/Demonstration_SmartGym.mp4")
    parser.add_argument("--capture", type=Path, help="Enregistrer aussi la dernière image de l'interface")
    parser.add_argument("--credits", type=Path, help="Fichier de crédits affiché à la fin")
    args = parser.parse_args()
    for path in args.videos:
        if not path.is_file():
            parser.error(f"Vidéo introuvable : {path}")
    record(args.videos, args.sortie, args.capture, args.credits)

