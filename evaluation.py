"""Comparer deux règles de mouvement sur des annotations vidéo vérifiées."""
import argparse
import csv
import json
import platform
from pathlib import Path
from statistics import mean
from app import analyse

LABELS = ("Squat", "Pompe", "Aucun", "Indecis")


def winner(votes):
    ordered = sorted(votes.items(), key=lambda v: v[1], reverse=True)
    if not ordered:
        return "Aucun"
    if len(ordered) > 1 and ordered[0][1] == ordered[1][1]:
        return "Indecis"
    return ordered[0][0]


def metrics(rows):
    confusion = {label: {pred: 0 for pred in LABELS} for label in LABELS}
    for row in rows:
        confusion[row["attendu"]][row["reconnu"]] += 1
    scores = {}
    for label in LABELS[:3]:
        tp = confusion[label][label]
        actual = sum(confusion[label].values())
        predicted = sum(r[label] for r in confusion.values())
        precision = tp / predicted if predicted else 0
        recall = tp / actual if actual else None
        f1 = (2*precision*recall/(precision+recall) if precision+recall else 0) if recall is not None else None
        scores[label] = {"support": actual, "precision": precision, "rappel": recall, "f1": f1}
    summary = {
        "videos": len(rows),
        "exactitude": mean(r["attendu"] == r["reconnu"] for r in rows),
        "mae_completes": mean(r["erreur_completes"] for r in rows),
        "mae_courtes": mean(r["erreur_courtes"] for r in rows),
        "couverture_moyenne": mean(r["couverture"] for r in rows),
        "faux_comptages": sum(r["faux_comptages"] for r in rows),
        "confusion": confusion,
        "scores": scores,
    }
    if "temps_pipeline_compare_s" in rows[0]:
        frames = sum(r["images"] for r in rows)
        seconds = sum(r["temps_pipeline_compare_s"] for r in rows)
        summary.update(images=frames, fps_pipeline_compare=round(frames/seconds, 2),
                       cout_regles_us_par_image=round(sum(r["temps_regles_us"] for r in rows)/frames, 2))
    return summary


def evaluate(filename, outdir, complexity=1):
    path = Path(filename)
    with path.open(encoding="utf-8-sig", newline="") as f:
        cases = list(csv.DictReader(f))
    if not cases:
        raise ValueError("Compléter les annotations avant le lancement.")
    checked = []
    for row in cases:
        target = row["exercice"]
        if target not in LABELS[:3]:
            raise ValueError(f"Exercice invalide : {target}")
        video = Path(row["video"])
        if not video.is_absolute():
            video = path.parent / video
        if not video.is_file():
            raise FileNotFoundError(video)
        full, short = int(row["completes"]), int(row["courtes"])
        if min(full, short) < 0 or target == "Aucun" and (full or short):
            raise ValueError(f"Annotation invalide : {video}")
        checked.append((row, video, full, short))
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    rows = []
    for i, (case, video, full, short) in enumerate(checked, 1):
        result = analyse(str(video), True, outdir / f"trace_{i:03d}.csv", complexity=complexity, compare=True)
        target = case["exercice"]
        for method, totals, valid, votes in (
            ("baseline", result.baseline_totals, result.baseline_valid, result.baseline_votes),
            ("amelioree", result.totals, result.valid, result.votes),
        ):
            a, b = totals.get(target, [0, 0])
            false = sum(sum(counts) for k, counts in totals.items() if k != target)
            cost = result.baseline_rule_seconds if method == "baseline" else result.rule_seconds
            rows.append(dict(video=case["video"], personne=case.get("personne", ""),
                             conditions=case.get("conditions", ""), methode=method, attendu=target,
                             reconnu=winner(votes), vraies_completes=full, vraies_courtes=short,
                             completes=a, courtes=b, erreur_completes=abs(a-full), erreur_courtes=abs(b-short),
                             faux_comptages=false, couverture=valid/result.frames,
                             images=result.frames, temps_pipeline_compare_s=round(result.seconds, 6),
                             fps_pipeline_compare=round(result.frames/result.seconds, 2),
                             temps_regles_us=round(cost*1e6, 2)))
    with (outdir / "evaluation.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = {method: metrics([r for r in rows if r["methode"] == method])
               for method in ("baseline", "amelioree")}
    summary["configuration"] = {"complexite_pose": complexity, "python": platform.python_version(),
                                "plateforme": platform.platform(), "annotations": str(path)}
    import mediapipe as mp
    import cv2
    summary["configuration"].update(mediapipe=mp.__version__, opencv=cv2.__version__)
    (outdir / "metriques.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("annotations")
    parser.add_argument("--sortie", default="results/evaluation")
    parser.add_argument("--complexite", type=int, choices=[0, 1, 2], default=1)
    args = parser.parse_args()
    evaluate(args.annotations, args.sortie, args.complexite)

