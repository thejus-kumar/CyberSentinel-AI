
from pathlib import Path
import json

import joblib
import pandas as pd

from src.feature_extractor import (
    extract_features,
    parse_url
)

BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_DIR = BASE_DIR / "models"

# Load the trained model
model = joblib.load(
    MODEL_DIR / "phishing_model.joblib"
)

# Load model metadata
with open(
    MODEL_DIR / "metadata.json",
    encoding="utf-8"
) as file:
    metadata = json.load(file)


def predict_url(url):

    url = url.strip()

    if not url:
        raise ValueError("URL cannot be empty.")

    normalized_url, parsed = parse_url(url)

    if (
        parsed.scheme not in ("http", "https")
        or not parsed.hostname
        or any(c.isspace() for c in url)
    ):
        raise ValueError("Invalid HTTP or HTTPS URL.")

    # Extract numerical features
    features = extract_features(normalized_url)

    # Maintain the original training feature order
    input_data = pd.DataFrame(
        [features],
        columns=metadata["features"]
    )

    # Generate prediction
    prediction = int(model.predict(input_data)[0])

    probabilities = model.predict_proba(
        input_data
    )[0]

    phishing_index = list(model.classes_).index(1)

    phishing_probability = float(
        probabilities[phishing_index]
    )

    risk_score = round(
        phishing_probability * 100, 2
    )

    # Assign provisional risk categories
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
            "PHISHING" if prediction == 1
            else "LEGITIMATE"
        ),
        "risk_score": risk_score,
        "risk_level": risk_level,
        "model": metadata["model"],
        "features": features
    }
