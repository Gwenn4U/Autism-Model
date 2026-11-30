"""
Train an autism-spectrum screening classifier from the AQ-10 based dataset.

Input features (all things a user of the app can realistically provide):
  - A1_Score .. A10_Score : answers to the 10 AQ-10 questions (0/1)
  - aq10_total            : engineered sum of the 10 answers (0-10), mirrors the
                             official AQ-10 scoring rule (>=6 => refer for assessment)
  - age                   : age in years
  - gender                : m / f
  - ethnicity
  - jaundice              : born with jaundice (yes/no)
  - austim                : immediate family member on the autism spectrum (yes/no)
  - contry_of_res         : country of residence
  - used_app_before       : used a screening app before (yes/no)
  - relation              : who is completing the test (Self/Parent/Relative/...)

Target: Class/ASD (0/1)

'result' and 'ID' are dropped: 'result' is not something a new user can supply
directly (it's a derived score from the original clinical data collection, not
a plain sum of the ten answers), and 'ID' carries no signal.
"""

import json
import warnings

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

warnings.filterwarnings("ignore")

A_COLS = [f"A{i}_Score" for i in range(1, 11)]
CAT_COLS = ["gender", "ethnicity", "jaundice", "austim", "contry_of_res",
            "used_app_before", "relation"]
NUM_COLS = ["age", "aq10_total"] + A_COLS
TARGET = "Class/ASD"


def load_and_engineer(path):
    df = pd.read_csv(path)
    df = df.replace("?", "Unknown")
    for c in CAT_COLS:
        if c in df.columns:
            df[c] = df[c].fillna("Unknown").astype(str).str.strip()
            df[c] = df[c].replace({"": "Unknown"})
    df["aq10_total"] = df[A_COLS].sum(axis=1)
    return df


def build_pipeline(model):
    pre = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUM_COLS),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_COLS),
        ]
    )
    return Pipeline([("pre", pre), ("model", model)])


def main():
    df = load_and_engineer("train.csv")
    X = df[NUM_COLS + CAT_COLS]
    y = df[TARGET]

    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )

    candidates = {
        "logistic_regression": LogisticRegression(max_iter=2000, class_weight="balanced"),
        "random_forest": RandomForestClassifier(
            n_estimators=400, max_depth=8, min_samples_leaf=3,
            class_weight="balanced", random_state=42
        ),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    results = {}
    for name, model in candidates.items():
        pipe = build_pipeline(model)
        scores = cross_validate(
            pipe, X_train, y_train, cv=cv,
            scoring=["accuracy", "f1", "roc_auc", "precision", "recall"],
        )
        results[name] = {k.replace("test_", ""): float(np.mean(v)) for k, v in scores.items() if k.startswith("test_")}
        print(f"\n{name} (5-fold CV on training split):")
        for k, v in results[name].items():
            print(f"  {k:10s}: {v:.3f}")

    best_name = max(results, key=lambda n: results[n]["roc_auc"])
    print(f"\nSelected model: {best_name}")

    best_pipe = build_pipeline(candidates[best_name])
    best_pipe.fit(X_train, y_train)

    val_pred = best_pipe.predict(X_val)
    val_proba = best_pipe.predict_proba(X_val)[:, 1]
    holdout_metrics = {
        "accuracy": accuracy_score(y_val, val_pred),
        "precision": precision_score(y_val, val_pred),
        "recall": recall_score(y_val, val_pred),
        "f1": f1_score(y_val, val_pred),
        "roc_auc": roc_auc_score(y_val, val_proba),
    }
    print("\nHeld-out 20% test split:")
    for k, v in holdout_metrics.items():
        print(f"  {k:10s}: {v:.3f}")

    # Refit on all available labeled data for the deployed model
    final_pipe = build_pipeline(candidates[best_name])
    final_pipe.fit(X, y)

    joblib.dump(final_pipe, "asd_screening_model.joblib")

    metadata = {
        "model_name": best_name,
        "cv_metrics": results[best_name],
        "holdout_metrics": holdout_metrics,
        "feature_columns": {"numeric": NUM_COLS, "categorical": CAT_COLS},
        "categorical_options": {c: sorted(df[c].unique().tolist()) for c in CAT_COLS},
        "n_train_rows": int(len(df)),
    }
    with open("model_metadata.json", "w") as f:
        json.dump(metadata, f, indent=2)

    print("\nSaved asd_screening_model.joblib and model_metadata.json")


if __name__ == "__main__":
    main()
