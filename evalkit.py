"""Shared dataset split + metrics helpers for the laya intent demo.

Split rule (deterministic, reviewable): a seeded shuffle of the full set, then
the first EVAL_PER_CLASS rows of each class form the held-out eval set; the rest
are fit rows. laya's fit() additionally holds out a quarter of the fit rows
internally for calibration, so the eval set is never used for fitting or
calibration.
"""
import csv
import json
import os
import random

from questions import QUESTIONS

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "intents.csv")
RESULTS = os.path.join(HERE, "results")
EVAL_PER_CLASS = 12          # 12 per class = 36 held-out rows; rest is fit rows


def load_rows():
    from questions import CLASSES
    with open(DATA, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    random.Random(20261215).shuffle(rows)
    evals, fits, seen = [], [], {c: 0 for c in CLASSES}
    for r in rows:
        (evals if seen[r["intent"]] < EVAL_PER_CLASS else fits).append(r)
        seen[r["intent"]] += 1
    assert len(evals) == EVAL_PER_CLASS * len(CLASSES), len(evals)
    return fits, evals


def answer_of(out, question_id="intent"):
    return out["answers"][question_id]


def ece(pairs, bins=10):
    """Equal-width ECE over (confidence, correct) pairs."""
    if not pairs:
        return float("nan")
    total = 0.0
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        inside = [(c, ok) for c, ok in pairs if lo <= c < hi or (b == bins - 1 and c == 1.0)]
        if inside:
            conf = sum(c for c, _ in inside) / len(inside)
            acc = sum(ok for _, ok in inside) / len(inside)
            total += len(inside) / len(pairs) * abs(acc - conf)
    return total


def evaluate(agent, rows, question_id="intent"):
    """Predict every row; return accuracy, ECE, confusion counts and per-row detail."""
    correct, pairs, detail = 0, [], []
    for r in rows:
        a = answer_of(agent.predict(r["state"], QUESTIONS), question_id)
        ok = a["choice"] == r["intent"]
        correct += ok
        pairs.append((a["answer_confidence"], ok))
        detail.append({
            "state": r["state"], "gold": r["intent"], "pred": a["choice"],
            "probabilities": a["probabilities"],
            "answer_confidence": a["answer_confidence"],
            "abstain": bool(a.get("abstain")), "unbound": bool(a.get("unbound")),
            "route": a.get("route"), "correct": bool(ok),
        })
    n = len(rows)
    from collections import Counter
    confusion_grid = Counter((d["gold"], d["pred"]) for d in detail)
    return {
        "n": n,
        "accuracy": correct / n,
        "ece": ece(pairs),
        "mean_confidence": sum(c for c, _ in pairs) / n,
        "confusion": {"%s->%s" % (g, p): c for (g, p), c in sorted(confusion_grid.items())},
        "abstain": sum(1 for d in detail if d["abstain"]),
        "detail": detail,
    }


def save(name, payload):
    os.makedirs(RESULTS, exist_ok=True)
    path = os.path.join(RESULTS, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    return path
