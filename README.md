# laya-demo: customizing an open-source LLM decision model

A working demo of how to **download, classify, and customize** the open-source
**laya** model (ConvAI Innovations, Apache-2.0). The task is a realistic support
triage classification over real support messages:

- `reporting` — the user is asking a **reporting question** (about a report:
  status, contents, numbers, where to find it).
- `ticket` — the user wants to **create a ticket** / case / change request.
- `edge` — the user states a **problem or complaint but asks for nothing to be
  logged** (no tracking language). This is the genuine gray zone that separates
  "reporting" from "ticket" and is where the raw engine is weakest.

laya is built on a ModernBERT-family reader and does **typed** predictions: you
define a question with criteria, and it returns a calibrated probability per
answer in one forward pass.

Everything runs **locally** on Apple Silicon (MPS). No cloud, no API keys.

## The model and how customization works

laya's core idea: a reader (an encoder) produces a state vector, and a small
**decision head** answers one or more **typed questions** over that state.
Customization never requires retraining the big reader — you fit small heads and
calibrate them. That is the part this demo drives.

There are two engines:

| engine | reader | device | notes |
|---|---|---|---|
| English checkpoint | `convaiinnovations/laya` (ModernBERT-base) | MPS | the default `Agent()`; strong out-of-box on English |
| Vega | `nandhakishorm/vega-U` | MPS | richer reader; `Agent(vegaml=True)`; the head-fitting path |

Both share the same typed-question interface, so the classification pipeline is
identical and only the engine changes.

## What "fitting" does here (the customization API)

```
agent.fit(rows, questions)        # fit a per-question head on your labels
agent.calibrate(...)              # refit temperatures + review bands on held-out rows
agent.save_calibration(dir)       # persist heads + calibration
agent.load_calibration(dir)       # reload at serving time
```

Fitting is a small, fast step (seconds, not epochs):

1. **Head fitting** — for each question, laya takes the reader's state for every
   labeled row and fits a small logistic head mapping state → answer. This is
   where the model learns *your* definition of reporting vs. ticket.
2. **Calibration** — a held-out split of your rows is used to refit
   **temperatures** (so probabilities are well-scaled → low ECE) and
   **review/abstain bands** (so the model can say "unsure").
3. **Serving decision** — laya keeps the fitted head *only if it beats the raw
   engine* on the same rows; otherwise it serves the engine's own answer. This
   protects you from fitting on noise.

## Layout

```
laya-demo/
  .venv/               # Python env (laya + torch, MPS)
  repo/                # cloned laya source (NandhaKishorM/laya)
  data/intents.csv     # labeled demo data (138 rows: reporting/ticket/edge)
  scripts/make_dataset.py  # regenerates the dataset (deterministic)
  evalkit.py           # shared dataset split + accuracy/ECE/confusion metrics
  questions.py         # the typed question (criteria = the label contract)
  baseline.py          # run the raw English engine (zero-shot) on the eval set
  train.py             # fit head + calibrate (Vega) and measure before/after
  demo.py              # load the saved head + calibration and classify new text
  fit/intent/          # saved fitted head (heads.npz) + calibration + manifest
  results/*.json       # measured before/after results (accuracy, ECE, confusion)
```

## Run it

```bash
source .venv/bin/activate
python scripts/make_dataset.py   # 1) build data/intents.csv
python baseline.py               # 2) zero-shot baseline on the held-out set
python train.py                  # 3) fit + calibrate, before/after, saves fit/intent
python demo.py                   # 4) serving-time classification with the saved head
python demo.py --question "We need a ticket for the broken export."
```

## Measured results (Apple Silicon, MPS)

The split: `data/intents.csv` (138 rows) → **102 fit rows** + **36 held-out eval
rows** (12 per class). The eval set is never used for fitting or calibration.

| engine | metric | before (cold) | after (fit + calibrate) |
|---|---|---|---|
| Vega reader | accuracy | **0.528** | **1.000** |
| Vega reader | ECE | **0.145** | **0.012** |
| Vega reader | mean confidence | 0.587 | 0.988 |

Head-fit report (from `fit/intent/manifest.json`, n_rows=102, n_fit=76,
n_calibrate=26):

- `intent` head **fitted=true, used_by_auto=true**
- `cv_accuracy` (fitted head) = **1.00** vs `engine_accuracy` = **0.645**
  → the head clearly beats the cold engine, so it is served.
- Calibration: `temperature=0.4397`, `ece_before=0.0925 → ece_after=0.0333`
  on the calibration split. Review band unreachable with only 26 rows (needs
  more data), so `abstain=0` in this demo.

Read-out: the small head turns a 53%-accurate, poorly-calibrated reader into a
100%-accurate, well-calibrated classifier on a 138-row domain set, in seconds
and without touching the reader weights. That is the laya customization story in
one table.

## What this demonstrates about customizing laya

1. **Typed questions are the customization surface.** The `criteria` map in
   `questions.py` is the label contract — change the keys/values and you change
   what the model may answer. The dataset is just rows aligned to those keys.
2. **Fitting is cheap and safe.** No full fine-tune, no GPU cluster: heads fit in
   seconds on MPS and are only served when they beat the engine.
3. **Calibration is explicit.** Temperature + review bands fit from your own rows,
   which is why the "after" ECE drops from 0.145 to 0.012.
4. **It's portable.** `save_calibration`/`load_calibration` round-trip the head
   plus calibration to disk; `demo.py` shows a serving-time load with no training
   code present.

## Caveats / honest limits

- `n_calibrate=26` is small, so the abstain/review band is "unreachable" in this
  demo (`abstain=0`). A production set with hundreds-thousands of rows would give
  laya enough to fit meaningful review bands.
- All four demo predictions come out at ~1.0 confidence — correct, but
  over-confident on this toy set. With a larger, noisier dataset the
  temperature + band machinery would spread confidence across the range.
- The English and Vega checkpoints are different models with different readers;
  the typed-question pipeline is identical but per-engine numbers differ.
- laya warns that shipped temperatures for some entries are clamped; `fit`/
  `calibrate` on your own data is precisely the mechanism that resolves it.

## Citation

M, N.; M, A. "From Laya to Vega: Open Non-Autoregressive Decision Models with
Calibrated Probabilities." *Preprints* 2026. DOI: 10.20944/preprints202611.0781.v1

## Links

- Repo: https://github.com/NandhaKishorM/laya
- Models (HuggingFace): https://huggingface.co/convaiinnovations/laya ,
  https://huggingface.co/nandhakishorm/vega-U
- PyPI: https://pypi.org/project/laya/
- Docs: https://nandhakishorm.github.io/laya/
