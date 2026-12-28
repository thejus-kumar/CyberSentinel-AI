
from pathlib import Path
import time
import json

import pandas as pd
import joblib

from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

from xgboost import XGBClassifier

# V2 feature extractor
from src.feature_extractor_v2 import extract_features
from src.feature_extractor import get_domain_group


BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"
REPORT_DIR = BASE_DIR / "reports"

MODEL_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)


print("===== CYBERSENTINEL AI =====")
print("Machine Learning Training Engine V2")
print("Bias-Reduced Feature Engineering\n")


# 0. Verify V2 feature extractor

sample_features = extract_features(
    "https://google.com"
)

assert len(sample_features) == 25, (
    "Incorrect feature count."
)

assert "is_https" not in sample_features, (
    "Original biased feature detected."
)

print("V2 feature extractor verified successfully.")


# 1. Load dataset

dataset_path = next(
    DATA_DIR.rglob(
        "PhiUSIIL_Phishing_URL_Dataset.csv"
    )
)

df = pd.read_csv(
    dataset_path,
    usecols=["URL", "label"]
)

df = df.dropna()
df = df.drop_duplicates(subset=["URL"])

# Original: 0 = phishing, 1 = legitimate
# Our model: 1 = phishing, 0 = legitimate

y = (df["label"] == 0).astype(int)

print("\nRecords:", len(df))


# 2. Extract normalized numerical features

print("\nExtracting V2 URL features...")

X = pd.DataFrame(
    [extract_features(url) for url in df["URL"]]
)

groups = df["URL"].apply(get_domain_group)

print("Feature count:", X.shape[1])

assert X.shape[1] == 25, (
    "V2 must contain exactly 25 features."
)

assert "is_https" not in X.columns


# 3. Domain-separated train, validation and test sets

splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=42
)

train_val_idx, test_idx = next(
    splitter.split(X, y, groups)
)

X_train_val = X.iloc[train_val_idx]
y_train_val = y.iloc[train_val_idx]

X_test = X.iloc[test_idx]
y_test = y.iloc[test_idx]

val_splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.25,
    random_state=42
)

train_idx, val_idx = next(
    val_splitter.split(
        X_train_val,
        y_train_val,
        groups.iloc[train_val_idx]
    )
)

X_train = X_train_val.iloc[train_idx]
y_train = y_train_val.iloc[train_idx]

X_val = X_train_val.iloc[val_idx]
y_val = y_train_val.iloc[val_idx]


# Verify domain separation

train_groups = set(
    groups.iloc[train_val_idx].iloc[train_idx]
)

val_groups = set(
    groups.iloc[train_val_idx].iloc[val_idx]
)

test_groups = set(
    groups.iloc[test_idx]
)

assert train_groups.isdisjoint(val_groups)
assert train_groups.isdisjoint(test_groups)
assert val_groups.isdisjoint(test_groups)

print("\nDomain separation verified.")

print("Training samples:", len(X_train))
print("Validation samples:", len(X_val))
print("Testing samples:", len(X_test))


# 4. Configure candidate models

models = {
    "Logistic Regression": Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(
            max_iter=1000,
            random_state=42
        ))
    ]),

    "Random Forest": RandomForestClassifier(
        n_estimators=100,
        max_depth=18,
        n_jobs=4,
        random_state=42
    ),

    "XGBoost": XGBClassifier(
        n_estimators=150,
        max_depth=6,
        learning_rate=0.1,
        tree_method="hist",
        eval_metric="logloss",
        n_jobs=4,
        random_state=42
    )
}


def evaluate(actual, predicted):

    tn, fp, fn, tp = confusion_matrix(
        actual, predicted, labels=[0, 1]
    ).ravel()

    return {
        "accuracy": float(
            accuracy_score(actual, predicted)
        ),

        "precision": float(
            precision_score(
                actual, predicted, zero_division=0
            )
        ),

        "recall": float(
            recall_score(
                actual, predicted, zero_division=0
            )
        ),

        "f1_score": float(
            f1_score(
                actual, predicted, zero_division=0
            )
        ),

        "false_positive_rate": float(
            fp / max(fp + tn, 1)
        )
    }


# 5. Train and compare models

results = []

best_model = None
best_name = None
best_f1 = -1

for name, model in models.items():

    print(f"\nTraining {name}...")

    start = time.time()

    model.fit(X_train, y_train)

    predictions = model.predict(X_val)

    metrics = evaluate(y_val, predictions)

    metrics["model"] = name

    metrics["training_seconds"] = round(
        time.time() - start, 2
    )

    results.append(metrics)

    for key, value in metrics.items():
        print(f"{key}: {value}")

    if metrics["f1_score"] > best_f1:

        best_f1 = metrics["f1_score"]
        best_model = model
        best_name = name


# 6. Save V2 validation results

results_df = pd.DataFrame(results)

results_df.to_csv(
    REPORT_DIR / "model_comparison_v2.csv",
    index=False
)


# 7. Evaluate selected model on held-out test data

test_predictions = best_model.predict(X_test)

test_metrics = evaluate(
    y_test,
    test_predictions
)

test_metrics["model"] = best_name

print("\n===== V2 FINAL TEST RESULTS =====")

for key, value in test_metrics.items():
    print(f"{key}: {value}")


# 8. Save V2 model

joblib.dump(
    best_model,
    MODEL_DIR / "phishing_model_v2.joblib"
)

metadata = {
    "model_version": "2.0",
    "model": best_name,

    "feature_extractor": "feature_extractor_v2",

    "features": X.columns.tolist(),

    "labels": {
        "0": "Legitimate",
        "1": "Phishing"
    },

    "normalization": {
        "protocol_excluded": True,
        "leading_www_removed": True,
        "root_path_normalized": True
    },

    "test_metrics": test_metrics
}

with open(
    MODEL_DIR / "metadata_v2.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(metadata, file, indent=4)


print("\nBest V2 model:", best_name)

print("\nSaved files:")

print("models/phishing_model_v2.joblib")
print("models/metadata_v2.json")
print("reports/model_comparison_v2.csv")

print("\nV2 training completed successfully.")
