"""Scam precision/recall. Use --data with your own unseen, labelled messages."""
import argparse
import csv

from sahaya import scam

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="data/scam_eval.csv")
rows = list(csv.DictReader(open(ap.parse_args().data, encoding="utf-8")))
pairs = [(int(r["label"]), int(bool(scam.detect(r["text"])))) for r in rows]
tp, fp, fn = (pairs.count(x) for x in [(1, 1), (0, 1), (1, 0)])
print(f"n={len(rows)} precision={tp / max(tp + fp, 1):.2f} recall={tp / max(tp + fn, 1):.2f}")
