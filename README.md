# AQ-10 Autism Spectrum Screening App

A Streamlit web app that predicts the likelihood of an ASD-consistent AQ-10
screening result from the 10 AQ-10 questionnaire items (Allison, Auyeung &
Baron-Cohen, 2012) plus background information, using a model trained on
`train.csv`.

## What's included
- `train_model.py` — trains and evaluates a Logistic Regression and a Random
  Forest (5-fold CV + a held-out 20% split), picks the better one by ROC-AUC,
  refits it on all labeled data, and saves `asd_screening_model.joblib` +
  `model_metadata.json`.
- `app.py` — the Streamlit UI: shows the 10 AQ-10 statements with the
  official 4-point Likert scale, collects background fields (age, gender,
  ethnicity, jaundice history, family history, country, prior app use,
  relation to the person being screened), then shows a probability, the raw
  AQ-10 total (with the official ≥6 referral cutoff), and a short model
  explainer.
- `train.csv`, `test.csv` — the dataset used to train the model.
- `.streamlit/config.toml` — theme colors (muted teal/slate, "clinical
  instrument" look).

## Run it

```bash
pip install streamlit scikit-learn pandas joblib

# 1. Train the model (only needed once, or after changing train.csv)
python train_model.py

# 2. Launch the app
streamlit run app.py
```

Then open the local URL Streamlit prints (usually http://localhost:8501).

## Notes on the model
- Current held-out performance: **ROC-AUC ≈ 0.93, accuracy ≈ 88%, recall ≈ 84%**
  on a 20% split of `train.csv` — see `model_metadata.json` after training for
  exact numbers (they vary slightly by run/random seed).
- `result` and `ID` from the original dataset are intentionally dropped: `ID`
  carries no signal, and `result` is a derived score from the original data
  collection that a new app user can't meaningfully supply — the app instead
  computes its own `aq10_total` (sum of the 10 scored answers) as a feature.
- `test.csv` has no label column (`Class/ASD`), so it isn't used for training
  or evaluation — it's left as-is in case you want to generate predictions
  for it later (e.g. for a Kaggle-style submission).

## Important
This is a **screening tool for educational purposes**, not a diagnostic
instrument. The app displays this disclaimer prominently. A high score means
"consider a professional assessment," not "has autism."
