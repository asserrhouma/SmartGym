"""Géométrie 2D et automate de répétitions indépendants de MediaPipe."""
from collections import deque
from dataclasses import dataclass
from math import acos, degrees, hypot, isfinite
from statistics import median

EXERCISES = ("Squat", "Pompe")


@dataclass(frozen=True)
class Measurement:
    kind: str
    value: float
    joint: tuple
    confidence: float
    side: str
    feedback: str = ""


def distance(a, b):
    return hypot(a[0] - b[0], a[1] - b[1])


def angle(a, b, c):
    """Angle ABC en degrés (None si un segment est dégénéré)."""
    ab, cb = distance(a, b), distance(c, b)
    if min(ab, cb) < 1e-6:
        return None
    cosine = ((a[0] - b[0]) * (c[0] - b[0]) +
              (a[1] - b[1]) * (c[1] - b[1])) / (ab * cb)
    return degrees(acos(max(-1.0, min(1.0, cosine))))


def measure(points, mode="Auto", preferred_side=None, frame_size=None):
    """Coordonnées en pixels, visibilité MediaPipe et vue de profil."""
    if points is None or len(points) < 33:
        return None
    candidates = []
    for side, name in enumerate(("Gauche", "Droite")):
        shoulder, elbow, wrist, hip, knee, ankle = (
            points[i + side] for i in (11, 13, 15, 23, 25, 27)
        )
        body = (shoulder, hip, knee, ankle)
        if not all(isfinite(v) for p in body for v in p):
            continue
        torso = distance(shoulder, hip)
        if torso < 8 or min(distance(hip, knee), distance(knee, ankle)) < torso * .20:
            continue
        dx, dy = abs(shoulder[0] - ankle[0]), ankle[1] - shoulder[1]
        torso_dx = abs(shoulder[0] - hip[0])
        torso_dy = hip[1] - shoulder[1]
        if (mode in ("Auto", "Squat") and dy > 1.05 * dx and dy > torso * .8
                and torso_dy > .65 * torso_dx):
            kind, joint, required = "Squat", (hip, knee, ankle), body
            feedback = ""
        elif mode in ("Auto", "Pompe") and dx > 1.25 * abs(dy) and dx > torso * 1.5:
            kind, joint, required = "Pompe", (shoulder, elbow, wrist), (*body, elbow, wrist)
            if not all(isfinite(v) for p in (elbow, wrist) for v in p):
                continue
            if (wrist[1] < shoulder[1] - torso * .12 or
                    abs(wrist[0] - shoulder[0]) > torso * 1.15 or
                    min(distance(shoulder, elbow), distance(elbow, wrist)) < torso * .15):
                continue
            hip_angle = angle(shoulder, hip, ankle)
            feedback = "Aligner les hanches" if hip_angle is not None and hip_angle < 155 else ""
        else:
            continue
        if frame_size:
            width, height = frame_size
            # Le poignet proche du sol peut dépasser légèrement le bord inférieur
            # dans la projection MediaPipe. Les autres points restent strictement cadrés.
            if any(not (0 <= p[0] < width and 0 <= p[1] < height *
                        (1.05 if kind == "Pompe" and p is wrist else 1.0)) for p in required):
                continue
            if kind == "Pompe" and wrist[1] >= height:
                feedback = "Poignet au bord : reculer la caméra"
        confidence = min(p[2] for p in required)
        value = angle(*joint)
        if confidence >= .60 and value is not None:
            candidates.append(Measurement(kind, value, joint, confidence, name, feedback))
    if not candidates:
        return None
    return max(candidates, key=lambda m: m.confidence + (.08 if m.side == preferred_side else 0))


@dataclass(frozen=True)
class Thresholds:
    top: float
    start: float
    bottom: float


THRESHOLDS = {"Squat": Thresholds(155, 135, 100), "Pompe": Thresholds(150, 135, 95)}


class Counter:
    """Une répétition est un cycle haut, flexion significative, retour haut."""

    def __init__(self):
        self.totals = {kind: [0, 0] for kind in EXERCISES}
        self.reset()

    def reset(self):
        self.kind = None
        self.pending_kind = None
        self.pending_frames = 0
        self.side = None
        self.window = deque(maxlen=3)
        self.last = None
        self.state = "Position haute requise"
        self.start = None
        self.low = 180.0
        self.filtered_angle = None
        self.phase = "En attente"

    def update(self, t, measurement):
        if self.last is not None and (t < self.last or t - self.last > .35):
            self.reset()
        if measurement is None:
            self.phase = "En attente"
            self.pending_kind = None
            self.pending_frames = 0
            self.window.clear()
            self.filtered_angle = None
            return "Corps hors champ ou posture indécise"
        kind, value = measurement.kind, measurement.value
        if kind not in THRESHOLDS or not isfinite(value) or not 0 <= value <= 180:
            return self.update(t, None)
        if kind != self.kind:
            if kind != self.pending_kind:
                self.pending_kind, self.pending_frames = kind, 0
            self.pending_frames += 1
            if self.pending_frames < 3:
                return "Reconnaissance en cours"
            self.reset()
            self.kind = kind
        if self.side is not None and measurement.side != self.side:
            self.window.clear()
            self.start = None
            self.low = 180.0
            self.state = "Position haute requise"
            self.phase = "En attente"
        self.last, self.side = t, measurement.side
        self.pending_kind, self.pending_frames = None, 0
        self.window.append(value)
        previous = self.filtered_angle
        self.filtered_angle = median(self.window)
        if len(self.window) < 3:
            return "Stabilisation de l'angle"
        v = self.filtered_angle
        thresholds = THRESHOLDS[kind]
        if v >= thresholds.top:
            self.phase = "En haut"
            if self.start is not None:
                elapsed = t - self.start
                complete = self.low <= thresholds.bottom
                self.start, self.low = None, 180.0
                self.state = "En haut"
                if .25 <= elapsed <= 15:
                    self.totals[kind][int(not complete)] += 1
                    return "Complète" if complete else "Amplitude courte"
                return "Cycle ignoré (durée)"
            self.state = "En haut"
        elif self.state == "En haut" and v < thresholds.start:
            self.start, self.low = t, v
            self.state = "En mouvement"
        if self.start is not None:
            self.low = min(self.low, v)
            if previous is not None and v > previous + 1:
                self.phase = "Remontée"
            elif previous is not None and v < previous - 1:
                self.phase = "Descente"
            elif v <= thresholds.bottom:
                self.phase = "En bas"
            if t - self.start > 15:
                self.start, self.low = None, 180.0
                self.state = "Position haute requise"
                self.phase = "En attente"
        return self.state

