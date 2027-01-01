"""Mesurer la stabilité depuis les traces d'évaluation, sans relancer le modèle."""
import argparse
import csv
from pathlib import Path
from statistics import median


def summarize(trace):
    with trace.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    labels = [r["exercice"] for r in rows if r["exercice"]]
    changes = sum(a != b for a, b in zip(labels, labels[1:]))
    missing = len(rows) - len(labels)
    delta = []
    filtered = []
    for a, b in zip(rows, rows[1:]):
        if a["exercice"] and a["exercice"] == b["exercice"]:
            delta.append(abs(float(a["angle"])-float(b["angle"])))
            if a.get("angle_filtre") and b.get("angle_filtre"):
                filtered.append(abs(float(a["angle_filtre"])-float(b["angle_filtre"])))
    return [trace.name, len(rows), missing, changes,
            round(median(delta), 2) if delta else "",
            round(median(filtered), 2) if filtered else ""]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dossier", type=Path)
    args = parser.parse_args()
    traces = sorted(args.dossier.glob("trace_*.csv"))
    if not traces:
        raise ValueError("Aucune trace à lire")
    with (args.dossier / "stabilite.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["trace", "images", "sans_mesure", "changements_classe",
                         "variation_mediane_brute_deg", "variation_mediane_filtree_deg"])
        writer.writerows(summarize(path) for path in traces)


if __name__ == "__main__":
    main()
