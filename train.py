#!/usr/bin/env python3
"""Customize laya on our intent labels: fit a decision head per question on the
frozen reader features, calibrate (temperature, conformal threshold, review band),
then measure before/after on the same held-out eval set.

    python train.py

This is laya's official customization path (laya/vega.py Agent.fit):
  - `fit` never touches the reader; it fits a small logistic head per question
    over frozen features -- a convex problem, solved in seconds.
  - `calibrate` refits a temperature, a conformal threshold (90% coverage), and
    the review band (95% precision) on a held-out quarter of the fit rows.
  - heads are only served where they beat the engine on the same rows.
The fitted heads + calibration are saved under fit/intent/ and can be reloaded
with load_calibration (see demo.py).
"""
import json
import os
import time

import laya

import evalkit

HERE = os.path.dirname(os.path.abspath(__file__))
FIT_DIR = os.path.join(HERE, "fit", "intent")


def main():
    fits, evals = evalkit.load_rows()
    print("data: %d fit rows, %d held-out eval rows" % (len(fits), len(evals)))
    print("minimum rows fit() accepts for these questions: %d" % laya.VegaAgent.min_rows(evalkit.QUESTIONS))

    t0 = time.time()
    agent = laya.Agent(vegaml=True)
    print("loaded %s in %.0fs" % (agent, time.time() - t0))

    before = evalkit.evaluate(agent, evals)
    evalkit.save("fitted_before.json", before)
    print("\n== before fit (cold engine), %d held-out rows" % before["n"])
    print("   accuracy %.3f   ECE %.3f   mean confidence %.3f" % (before["accuracy"], before["ece"], before["mean_confidence"]))
    print("   confusion %s" % before["confusion"])

    t0 = time.time()
    report = agent.fit([{"state": r["state"], "gold": {"intent": r["intent"]}} for r in fits],
                       questions=evalkit.QUESTIONS)
    print("\n== fit + calibrate on %s rows in %.0fs" % (report.get("n_rows"), time.time() - t0))
    print(json.dumps({k: v for k, v in report.items() if k != "detail"}, indent=2, default=str)[:3000])

    os.makedirs(FIT_DIR, exist_ok=True)
    calibration = agent.save_calibration(FIT_DIR)
    print("saved heads + calibration to %s\n  %s" % (FIT_DIR, calibration))

    after = evalkit.evaluate(agent, evals)
    evalkit.save("fitted_after.json", after)
    print("\n== after fit + calibrate, %d held-out rows" % after["n"])
    print("   accuracy %.3f   ECE %.3f   mean confidence %.3f   abstain %d" %
          (after["accuracy"], after["ece"], after["mean_confidence"], after["abstain"]))
    print("   confusion %s" % after["confusion"])

    delta = after["accuracy"] - before["accuracy"]
    print("\nRESULT: accuracy %.3f -> %.3f (%+.3f) on held-out rows; ECE %.3f -> %.3f"
          % (before["accuracy"], after["accuracy"], delta, before["ece"], after["ece"]))


if __name__ == "__main__":
    main()
