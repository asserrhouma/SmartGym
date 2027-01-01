"""Interface de bureau Smart Gym (Tkinter, traitement vidéo en arrière-plan)."""
import queue
import shutil
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from app import analyse

BG, PANEL, BORDER = "#0c1524", "#192638", "#334155"
TEXT, MUTED, GREEN = "#ffffff", "#b5c5d7", "#34d399"
FONT = "Segoe UI"


class SmartGym(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Smart Gym Assistant")
        width = min(1200, self.winfo_screenwidth() - 40)
        height = min(780, self.winfo_screenheight() - 90)
        self.geometry(f"{width}x{height}+15+15")
        self.minsize(940, 680)
        self.configure(bg=BG)
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Gym.Horizontal.TProgressbar", troughcolor=BORDER,
                        background=GREEN, bordercolor=BORDER, lightcolor=GREEN, darkcolor=GREEN)
        self.frames = queue.Queue(maxsize=1)
        self.events = queue.Queue()
        self.stop_event = threading.Event()
        self.worker = None
        self.trace = None
        self.photo = None
        self.source = tk.StringVar(value="Aucune source sélectionnée")
        self.mode = tk.StringVar(value="Auto")
        self.camera_index = tk.StringVar(value="0")
        self.status = tk.StringVar(value="Prêt")
        self.angle = tk.StringVar(value="—°")
        self.joint = tk.StringVar(value="Angle articulaire")
        self.phase = tk.StringVar(value="En attente")
        self.summary = tk.StringVar(value="Séance : 0 répétition")
        self.selected = None
        self.exercise = tk.StringVar(value="En attente")
        self.feedback = tk.StringVar(value="Choisir une source, puis démarrer.")
        self.coverage = tk.StringVar(value="0 image")
        self.counts = {k: [tk.StringVar(value="0"), tk.StringVar(value="0")]
                       for k in ("Squat", "Pompe")}
        self.build()
        self.after(30, self.poll)
        self.protocol("WM_DELETE_WINDOW", self.close)

    def label(self, parent, text=None, variable=None, size=12, color=TEXT, bold=False):
        return tk.Label(parent, text=text, textvariable=variable, bg=parent["bg"],
                        fg=color, font=(FONT, size, "bold" if bold else "normal"), anchor="w")

    def button(self, parent, text, command, primary=False):
        return tk.Button(parent, text=text, command=command, relief="flat", bd=0,
                         bg=GREEN if primary else BORDER, fg=BG if primary else TEXT,
                         activebackground="#6ee7b7" if primary else "#475569",
                         activeforeground=BG if primary else TEXT,
                         font=(FONT, 10, "bold"), padx=8, pady=8, cursor="hand2")

    def build(self):
        header = tk.Frame(self, bg=BG, padx=26, pady=12)
        header.pack(fill="x")
        self.label(header, "SMART GYM", size=23, bold=True, color=GREEN).pack(side="left")
        self.label(header, "Assistant d'entraînement", size=14, color=MUTED).pack(side="left", padx=16)
        self.label(header, variable=self.status, color=GREEN, bold=True).pack(side="right")
        controls = tk.Frame(self, bg=PANEL, padx=12, pady=9)
        controls.pack(fill="x", padx=26, pady=(0, 12))
        self.file_btn = self.button(controls, "Ouvrir vidéo", self.open_video)
        self.file_btn.pack(side="left")
        self.cam_btn = self.button(controls, "Webcam", self.open_camera)
        self.cam_btn.pack(side="left", padx=(10, 4))
        self.cam_box = tk.Spinbox(controls, from_=0, to=9, width=3, textvariable=self.camera_index,
                                 bg=BG, fg=TEXT, buttonbackground=BORDER, font=(FONT, 11))
        self.cam_box.pack(side="left")
        self.label(controls, "Exercice", color=MUTED, size=10).pack(side="left", padx=(12, 6))
        self.mode_box = ttk.Combobox(controls, textvariable=self.mode, values=["Auto", "Squat", "Pompe"],
                                     state="readonly", width=7, font=(FONT, 10))
        self.mode_box.pack(side="left")
        self.start_btn = self.button(controls, "Démarrer", self.start_selected, True)
        self.start_btn.pack(side="left", padx=10)
        self.reset_btn = self.button(controls, "Réinitialiser", self.reset_session)
        self.reset_btn.pack(side="right", padx=(8, 0))
        self.stop_btn = self.button(controls, "Arrêter", self.stop)
        self.stop_btn.pack(side="right")
        self.export_btn = self.button(controls, "Exporter CSV", self.export)
        self.export_btn.pack(side="right", padx=10)
        self.stop_btn.config(state="disabled")
        self.export_btn.config(state="disabled")

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=26, pady=(0, 24))
        body.grid_columnconfigure(0, weight=3)
        body.grid_columnconfigure(1, weight=1, minsize=290)
        body.grid_rowconfigure(0, weight=1)
        left = tk.Frame(body, bg=PANEL, padx=16, pady=14)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        self.label(left, "Analyse vidéo", size=15, bold=True).pack(fill="x")
        self.label(left, variable=self.source, color=MUTED, size=10).pack(fill="x", pady=(3, 9))
        self.preview = tk.Label(left, text="Prêt à analyser\n\nCaméra de profil · Corps entier",
                                bg="#0b1220", fg=MUTED, font=(FONT, 17), anchor="center")
        self.preview.pack(fill="both", expand=True)
        self.label(left, variable=self.summary, size=12, bold=True).pack(fill="x", pady=(8, 0))
        self.label(left, variable=self.coverage, color=MUTED, size=10).pack(fill="x", pady=(3, 0))
        right = tk.Frame(body, bg=BG)
        right.grid(row=0, column=1, sticky="nsew")
        card = tk.Frame(right, bg=PANEL, padx=16, pady=7)
        card.pack(fill="x", pady=(0, 8))
        self.label(card, "POSTURE DÉTECTÉE", size=10, color=MUTED, bold=True).pack(fill="x")
        self.label(card, variable=self.exercise, size=20, color=GREEN, bold=True).pack(fill="x")
        self.label(card, variable=self.phase, size=12, bold=True).pack(fill="x")
        self.label(card, variable=self.joint, size=10, color=MUTED).pack(fill="x", pady=(5, 0))
        self.label(card, variable=self.angle, size=22, bold=True).pack(fill="x")
        self.bar = ttk.Progressbar(card, maximum=180, value=0, style="Gym.Horizontal.TProgressbar")
        self.bar.pack(fill="x", pady=(4, 4))
        for name, values in self.counts.items():
            card = tk.Frame(right, bg=PANEL, padx=16, pady=4)
            card.pack(fill="x", pady=(0, 8))
            self.label(card, name, size=13, bold=True).pack(fill="x")
            row = tk.Frame(card, bg=PANEL)
            row.pack(fill="x")
            for i, (label, color) in enumerate((("Complètes", GREEN), ("Courtes", "#fbbf24"))):
                col = tk.Frame(row, bg=PANEL)
                col.pack(side="left", fill="x", expand=True)
                self.label(col, variable=values[i], color=color, size=18, bold=True).pack(fill="x")
                self.label(col, label, color=MUTED, size=10).pack(fill="x")
        card = tk.Frame(right, bg=PANEL, padx=16, pady=8)
        card.pack(fill="both", expand=True)
        self.label(card, "COACH", size=10, color=MUTED, bold=True).pack(fill="x")
        msg = self.label(card, variable=self.feedback, size=11)
        msg.config(wraplength=250, justify="left")
        msg.pack(fill="x", pady=(3, 0))

    def open_video(self):
        path = filedialog.askopenfilename(filetypes=[("Vidéos", "*.mp4 *.avi *.mov *.mkv *.webm"), ("Tous", "*.*")])
        if path:
            self.selected = path
            self.start(path, Path(path).name)

    def start_selected(self):
        if self.selected:
            self.start(self.selected, Path(self.selected).name)
        else:
            self.open_camera()

    def open_camera(self):
        try:
            index = int(self.camera_index.get())
            if index < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Caméra", "Saisir un indice entier positif.")
            return
        self.selected = None
        self.start(index, f"Webcam {index}")

    def reset_session(self):
        if self.worker and self.worker.is_alive():
            return
        self.trace = None
        self.photo = None
        self.preview.config(image="", text="Prêt à analyser\n\nCaméra de profil · Corps entier")
        self.status.set("Prêt")
        self.exercise.set("En attente")
        self.phase.set("En attente")
        self.joint.set("Angle articulaire")
        self.angle.set("—°")
        self.feedback.set("Corps entier de profil. Départ en haut.")
        self.coverage.set("0 image")
        self.summary.set("Séance : 0 répétition")
        self.bar["value"] = 0
        self.export_btn.config(state="disabled")
        for values in self.counts.values():
            for var in values:
                var.set("0")

    def start(self, source, title):
        if self.worker and self.worker.is_alive():
            return
        self.reset_session()
        self.stop_event.clear()
        self.trace = Path("results") / "sessions" / (datetime.now().strftime("%Y%m%d_%H%M%S_%f") + ".csv")
        self.source.set(title)
        self.status.set("Analyse en cours")
        for button in (self.file_btn, self.cam_btn, self.start_btn, self.reset_btn, self.export_btn, self.cam_box, self.mode_box):
            button.config(state="disabled")
        self.stop_btn.config(state="normal")
        mode = self.mode.get()
        self.worker = threading.Thread(target=self.run, args=(source, mode), daemon=True)
        self.worker.start()

    def run(self, source, mode):
        try:
            def on_frame(image, measurement, filtered, status, totals, seen, frames, t, phase):
                snapshot = (image, measurement, filtered, status, {k: list(v) for k, v in totals.items()}, seen, frames, t, phase)
                try:
                    self.frames.put_nowait(snapshot)
                except queue.Full:
                    try:
                        self.frames.get_nowait()
                    except queue.Empty:
                        pass
                    self.frames.put_nowait(snapshot)
            result = analyse(source, headless=True, output=self.trace, mode=mode,
                             callback=on_frame, stop=self.stop_event.is_set, realtime=True)
            self.events.put(("done", result))
        except Exception as error:
            self.events.put(("error", str(error)))

    def poll(self):
        try:
            frame = self.frames.get_nowait()
            self.render(*frame)
        except queue.Empty:
            pass
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == "done":
                    self.status.set("Session arrêtée" if value.stopped else "Analyse terminée")
                    for name, counts in value.totals.items():
                        for variable, count in zip(self.counts[name], counts):
                            variable.set(str(count))
                else:
                    self.status.set("Erreur")
                    self.feedback.set(value)
                    messagebox.showerror("Analyse impossible", value)
                for button in (self.file_btn, self.cam_btn, self.start_btn, self.reset_btn, self.cam_box):
                    button.config(state="normal")
                self.mode_box.config(state="readonly")
                self.stop_btn.config(state="disabled")
                if kind == "done" and value.frames and self.trace and self.trace.exists():
                    self.export_btn.config(state="normal")
        except queue.Empty:
            pass
        self.after(30, self.poll)

    def render(self, image, m, filtered, status, totals, seen, frames, t, phase):
        from PIL import Image, ImageOps, ImageTk
        rgb = Image.fromarray(image[:, :, ::-1])
        rgb = ImageOps.contain(rgb, (max(100, self.preview.winfo_width()-12),
                                     max(100, self.preview.winfo_height()-12)))
        self.photo = ImageTk.PhotoImage(rgb)
        self.preview.config(image=self.photo, text="")
        self.exercise.set(m.kind if m else "Indécis")
        self.phase.set(phase)
        self.joint.set(("Genou" if m.kind == "Squat" else "Coude") if m else "Angle articulaire")
        value = filtered if filtered is not None else (m.value if m else None)
        self.angle.set(f"{value:.0f}°" if value is not None else "—°")
        self.bar["value"] = value if value is not None else 0
        feedback = {"Amplitude courte": "Amplitude courte : approfondir la flexion.",
                    "Corps hors champ ou posture indécise": "Reculer et se placer de profil, corps entier.",
                    "En mouvement": "Contrôler le mouvement."}.get(status, status)
        self.feedback.set(m.feedback if m and m.feedback else feedback)
        complete, short = map(sum, zip(*totals.values()))
        self.summary.set(f"Séance : {complete + short} répétitions   •   {complete} complètes   •   {short} courtes")
        self.coverage.set(f"{t:.1f} s   •   {frames} images   •   {seen/frames:.0%} exploitables")
        for name, counts in totals.items():
            for variable, count in zip(self.counts[name], counts):
                variable.set(str(count))

    def stop(self):
        self.stop_event.set()
        self.status.set("Arrêt demandé")
        self.stop_btn.config(state="disabled")

    def export(self):
        if not self.trace or not self.trace.exists():
            return
        dest = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if dest:
            try:
                if Path(dest).resolve() != self.trace.resolve():
                    shutil.copy2(self.trace, dest)
                self.status.set("CSV exporté")
            except OSError as error:
                messagebox.showerror("Export impossible", str(error))

    def close(self):
        self.stop_event.set()
        if self.worker and self.worker.is_alive():
            self.after(100, self.close)
        else:
            self.destroy()


def main():
    SmartGym().mainloop()


if __name__ == "__main__":
    main()

