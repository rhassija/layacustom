#!/usr/bin/env python3
"""Baseline: laya's English checkpoint (convaiinnovations/laya, ModernBERT-large)
answered with the intent question zero-shot -- no fit, no calibration.

    python baseline.py

Prints per-row predictions on the 40-row held-out eval set and saves
results/baseline.json (accuracy, ECE, confusion, detail).
"""
import json
import time

import laya

import evalkit


def main():
    fits, evals = evalkit.load_rows()
    print("data: %d fit rows, %d held-out eval rows" % (len(fits), len(evals)))

    t0 = time.time()
    agent = laya.Agent()  # English checkpoint; device auto -> MPS on Apple Silicon
    print("loaded %s in %.0fs" % (agent, time.time() - t0))

    res = evalkit.evaluate(agent, evals)
    path = evalkit.save("baseline.json", res)

    print("\n== baseline (English checkpoint, zero-shot), %d held-out rows" % res["n"])
    print("   accuracy           %.3f   ECE %.3f   mean confidence %.3f"
          % (res["accuracy"], res["ece"], res["mean_confidence"]))
    print("   confusion          %s" % res["confusion"])
    for d in res["detail"]:
        mark = "ok " if d["correct"] else "MISS"
        print("  [%s] %-9s <- %-9s (%.2f)  %s"
              % (mark, d["pred"], d["gold"], d["probabilities"].get(d["pred"], 0),
                 d["state"][:72]))
    print("saved %s" % path)


if __name__ == "__main__":
    main()
