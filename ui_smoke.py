"""Vérification visuelle et fonctionnelle sur Windows avec accès au bureau."""
import time
from pathlib import Path
from PIL import ImageGrab
from ui import SmartGym


def main():
    source = Path("results/control/sans_personne.mp4")
    if not source.exists():
        raise FileNotFoundError("Exécuter python control_video.py d'abord.")
    root = SmartGym()
    root.geometry("1100x720+10+10")
    root.update()
    root.start(str(source), "Contrôle négatif (artificiel)")
    try:
        deadline = time.monotonic() + 40
        while time.monotonic() < deadline:
            root.update()
            if root.status.get() == "Analyse terminée":
                break
            time.sleep(.03)
        assert root.status.get() == "Analyse terminée", root.status.get()
        assert all(var.get() == "0" for pair in root.counts.values() for var in pair)
        assert root.trace.exists() and root.trace.stat().st_size > 0
        assert root.export_btn["state"] == "normal"
        root.update()
        ImageGrab.grab(window=int(root.wm_frame(), 16)).save("livrables/interface_controle.png")
        print("UI OK", root.status.get(), root.coverage.get())
        trace = root.trace
        root.reset_btn.invoke()
        assert root.status.get() == "Prêt" and root.trace is None and trace.exists()
        assert root.export_btn["state"] == "disabled"
        assert root.phase.get() == "En attente" and root.summary.get() == "Séance : 0 répétition"
        print("Réinitialisation OK, trace conservée.")
    finally:
        root.stop_event.set()
        if root.worker:
            root.worker.join(timeout=5)
        root.destroy()


if __name__ == "__main__":
    main()

