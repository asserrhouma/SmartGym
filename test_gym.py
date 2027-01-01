"""Tests reproductibles de géométrie, reconnaissance et cycles."""
import unittest
from movement import Counter, Measurement, angle, measure
from evaluation import metrics, winner


def play(seq, kind="Squat"):
    counter = Counter()
    for i, value in enumerate(seq):
        m = Measurement(kind, value, (), .9, "Gauche") if value is not None else None
        counter.update(i*.1, m)
    return counter.totals[kind]


def pose(kind):
    p = [(0, 0, 0)]*33
    if kind == "Squat":
        p[11], p[23], p[25], p[27] = (50, 20, 1), (55, 60, 1), (55, 100, 1), (55, 140, 1)
    else:
        p[11], p[13], p[15] = (20, 50, 1), (20, 70, 1), (20, 90, 1)
        p[23], p[25], p[27] = (60, 55, 1), (100, 60, 1), (140, 65, 1)
    return p


class GymTests(unittest.TestCase):
    def test_series(self):
        self.assertEqual(play([170]*8 + sum(([v]*5+[170]*5 for v in [88,120,98,83]), [])), [3,1])
        self.assertEqual(play([170]*8+[98]*5+[170]*5, "Pompe"), [0,1])
        self.assertEqual(play([170]*8+[92]*5+[170]*5, "Pompe"), [1,0])

    def test_long_loss(self):
        self.assertEqual(play([170]*8+[80]*5+[None]*6+[170]*6), [0,0])

    def test_unfinished(self):
        self.assertEqual(play([90]*8+[170]*5+[85]*5), [0,0])

    def test_geometry(self):
        self.assertAlmostEqual(angle((1,0),(0,0),(0,1)), 90)
        self.assertIsNone(angle((0,0),(0,0),(1,0)))
        for kind in ("Squat", "Pompe"):
            m = measure(pose(kind))
            self.assertEqual(m.kind, kind)
            self.assertAlmostEqual(m.value, 180)

    def test_low_visibility_and_other_mode(self):
        p = pose("Pompe")
        p[15] = (20,90,.2)
        self.assertIsNone(measure(p))
        self.assertIsNone(measure(pose("Squat"), "Pompe"))

    def test_inclined_plank_is_not_a_squat(self):
        p = pose("Pompe")
        p[11], p[13], p[15] = (20, 40, 1), (20, 60, 1), (20, 80, 1)
        p[23], p[25], p[27] = (60, 65, 1), (100, 92, 1), (140, 130, 1)
        self.assertEqual(measure(p).kind, "Pompe")

    def test_pushup_extension_threshold(self):
        self.assertEqual(play([152]*8+[70]*5+[152]*5, "Pompe"), [1,0])

    def test_clipped_ankle_rejected(self):
        self.assertIsNone(measure(pose("Squat"), frame_size=(100, 125)))
        self.assertEqual(measure(pose("Squat"), frame_size=(100, 150)).kind, "Squat")

    def test_wrist_near_bottom_edge(self):
        p = pose("Pompe")
        p[15] = (20, 102, .9)
        m = measure(p, frame_size=(160, 100))
        self.assertEqual(m.kind, "Pompe")
        self.assertIn("Poignet", m.feedback)
        p[15] = (20, 106, .9)
        self.assertIsNone(measure(p, frame_size=(160, 100)))
        p[15] = (20, 102, .2)
        self.assertIsNone(measure(p, frame_size=(160, 100)))

    def test_phase_and_interrupted_cycle(self):
        c = Counter()
        phases = []
        for i, v in enumerate([170]*6 + [130, 120, 110, 90, 90, 90, 110, 130, 140]):
            c.update(i*.1, Measurement("Squat", v, (), 1, "Gauche"))
            phases.append(c.phase)
        for phase in ("En haut", "Descente", "En bas", "Remontée"):
            self.assertIn(phase, phases)
        self.assertEqual(c.totals["Squat"], [0, 0])
        c.update(2.0, None)
        self.assertEqual(c.phase, "En attente")

    def test_unstable_class_does_not_switch(self):
        c = Counter()
        for i, kind in enumerate(["Squat"]*6+["Pompe"]*2+["Squat"]):
            c.update(i*.03, Measurement(kind, 170, (), .95, "Gauche"))
        self.assertEqual(c.kind, "Squat")

    def test_hip_advice(self):
        p = pose("Pompe")
        p[23] = (60, 85, 1)
        self.assertEqual(measure(p).feedback, "Aligner les hanches")

    def test_side_switch_discards_cycle(self):
        c = Counter()
        for i, v in enumerate([170]*8+[80]*5+[170]*5):
            side = "Gauche" if i<13 else "Droite"
            c.update(i*.1, Measurement("Squat",v,(),1,side))
        self.assertEqual(c.totals["Squat"], [0,0])

    def test_short_noise(self):
        self.assertEqual(play([170]*8+[85]+[170]*8), [0,0])

    def test_exercise_switch(self):
        c = Counter()
        sequence = [("Squat",170)]*8+[("Squat",80)]*5+[("Pompe",170)]*8+[("Pompe",85)]*5+[("Pompe",170)]*5
        for i, (kind, v) in enumerate(sequence):
            c.update(i*.1, Measurement(kind,v,(),1,"Gauche"))
        self.assertEqual(c.totals, {"Squat":[0,0], "Pompe":[1,0]})

    def test_no_person(self):
        self.assertIsNone(measure(None))
        self.assertEqual(play([None]*30), [0,0])

    def test_metrics(self):
        self.assertEqual(winner({"Squat":3,"Pompe":3}), "Indecis")
        self.assertEqual(winner({}), "Aucun")
        row = dict(attendu="Squat", reconnu="Squat", erreur_completes=2,
                   erreur_courtes=1, couverture=.8, faux_comptages=0)
        result = metrics([row])
        self.assertEqual(result["exactitude"], 1)
        self.assertEqual(result["mae_completes"], 2)
        self.assertEqual(result["scores"]["Squat"]["f1"], 1)


if __name__ == "__main__":
    unittest.main()

