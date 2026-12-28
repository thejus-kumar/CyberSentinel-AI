
from pathlib import Path
import json

import joblib
import pandas as pd

from src.feature_extractor import parse_url
from src.feature_extractor_v2 import extract_features
from src.validator import validate_url


BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_DIR = BASE_DIR / "models"

MODEL_PATH = MODEL_DIR / "phishing_model_v2.joblib"

METADATA_PATH = MODEL_DIR / "metadata_v2.json"


model = joblib.load(MODEL_PATH)

with open(
    METADATA_PATH,
    encoding="utf-8"
) as file:

    metadata = json.load(file)


assert len(metadata["features"]) == 25

assert "is_https" not in metadata["features"]


def predict_url(url):

    url = validate_url(url)

    normalized_url, parsed = parse_url(url)

    features = extract_features(normalized_url)

    input_data = pd.DataFrame(
        [features],
        columns=metadata["features"]
    )

    prediction = int(
        model.predict(input_data)[0]
    )

    probabilities = model.predict_proba(
        input_data
    )[0]

    phishing_index = list(
        model.classes_
    ).index(1)

    phishing_probability = float(
        probabilities[phishing_index]
    )

    risk_score = round(
        phishing_probability * 100,
        2
    )

    if risk_score >= 80:

        risk_level = "CRITICAL"

    elif risk_score >= 50:

        risk_level = "HIGH"

    elif risk_score >= 25:

        risk_level = "MEDIUM"

    else:

        risk_level = "LOW"

    return {
        "url": normalized_url,

        "domain": parsed.hostname,

        "prediction": (
            "PHISHING"
            if prediction == 1
            else "LEGITIMATE"
        ),

        "risk_score": risk_score,

        "risk_level": risk_level,

        "model": metadata["model"],

        "model_version": metadata["model_version"],

        "features": features
    }
