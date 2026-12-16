#!/usr/bin/env python3
"""End-to-end demo of the customized model: load the reader + the saved fitted
head and calibration from disk (fit/intent/), then classify.

    python demo.py                    # runs a built-in example set
    python demo.py --question "The report is missing the payments tab."
    echo "The nightly sync failed three nights in a row." | python demo.py --stdin

This is what a production integration would do at serving time: model + heads +
calibration come from the saved directory, no training code needed.
"""
import sys

import laya

import evalkit
from questions import QUESTIONS


def main():
    agent = laya.Agent(vegaml=True)  # same reader as training
    cal = agent.load_calibration("fit/intent")
    print("loaded %s" % agent)
    print("calibration: %s" % cal)

    if len(sys.argv) > 2 and sys.argv[1] == "--question":
        texts = [sys.argv[2]]
    elif sys.argv[1:2] == ["--stdin"]:
        texts = [line.strip() for line in sys.stdin if line.strip()]
    else:
        texts = [
            "How is the data in the SLA report computed -- is it measured or estimated?",
            "The CSV download returns an empty file for March. Please file a ticket with the request ID from the logs.",
            "The report totals don't add up -- the sum of the regions is higher than the company row.",
            "Our account got locked out after a password reset. Can you open a support ticket?",
        ]

    for t in texts:
        a = agent.predict(t, QUESTIONS)["answers"]["intent"]
        probs = "  ".join("%s=%.2f" % (k, v)
                          for k, v in sorted(a["probabilities"].items(), key=lambda kv: -kv[1]))
        flag = "ABSTAIN (review band)" if a.get("abstain") else "confidence %.2f" % a["answer_confidence"]
        print("\n> %s\n  intent = %-9s   [%s]   %s" % (a["choice"], probs, flag, t))


if __name__ == "__main__":
    main()
