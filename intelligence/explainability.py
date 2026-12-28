
import json

import shap
import numpy as np
import pandas as pd

from src.predictor import model, metadata
from src.feature_extractor_v2 import extract_features


explainer = shap.TreeExplainer(model)


def explain_prediction(url, top_n=8):

    features = extract_features(url)

    input_data = pd.DataFrame(
        [features],
        columns=metadata["features"]
    )

    explanation = explainer(input_data)

    values = np.asarray(explanation.values)[0]

    contributions = []

    for name, value in zip(
        metadata["features"],
        values
    ):

        contribution = float(value)

        contributions.append({
            "feature": name,
            "feature_value": features[name],
            "shap_value": round(contribution, 4),
            "direction": (
                "TOWARDS_PHISHING"
                if contribution > 0
                else "TOWARDS_LEGITIMATE"
                if contribution < 0
                else "NEUTRAL"
            )
        })

    contributions.sort(
        key=lambda item: abs(item["shap_value"]),
        reverse=True
    )

    return {
        "url": url,
        "model": metadata["model"],
        "model_version": metadata["model_version"],
        "explanation_method": "SHAP TreeExplainer",
        "output_scale": "log_odds",
        "top_features": contributions[:top_n]
    }


if __name__ == "__main__":

    print("===== CYBERSENTINEL AI =====")
    print("Explainable AI Engine\n")

    url = input("Enter URL: ")

    result = explain_prediction(url)

    print(json.dumps(result, indent=4))
